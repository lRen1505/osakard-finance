"""Run from the repository root: python -m scripts.verify_database_roles."""
import argparse
import json
import os
import secrets
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from io import StringIO
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import dotenv
import psycopg
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from psycopg import sql
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import sessionmaker

ROOT = Path(__file__).resolve().parents[1]
DATABASE = "role_verification"
API = "osakard_api"
ETL = "osakard_etl"


def docker(*args, env=None):
    return subprocess.check_output(["docker", *args], text=True, env=env).strip()


@contextmanager
def disposable_postgres(password, major=16):
    endpoint = docker("context", "inspect", "--format", "{{.Endpoints.docker.Host}}")
    if os.getenv("DOCKER_HOST") or not endpoint.startswith(("npipe://", "unix://")):
        raise RuntimeError("A local Docker socket is required")
    container = docker("run", "-d", "--name", "osakard-roles-" + uuid4().hex,
                       "--tmpfs", "/var/lib/postgresql/data", "-p", "127.0.0.1::5432",
                       "-e", "POSTGRES_PASSWORD", "-e", "POSTGRES_DB=" + DATABASE,
                       "-e", "POSTGRES_INITDB_ARGS=--auth-host=scram-sha-256",
                       f"postgres:{major}", env={**os.environ, "POSTGRES_PASSWORD": password})
    try:
        binding = docker("port", container, "5432/tcp")
        host, port = binding.split(":")
        if host != "127.0.0.1" or port == "55432":
            raise RuntimeError("Unexpected port binding")
        options = dict(host=host, port=int(port), dbname=DATABASE, connect_timeout=2,
                       sslmode="disable", passfile=os.devnull)
        for _ in range(100):
            try:
                with psycopg.connect(**options, user="postgres", password=password) as admin:
                    version = admin.execute("SHOW server_version_num").fetchone()[0]
                break
            except psycopg.OperationalError:
                time.sleep(0.3)
        else:
            raise RuntimeError("Disposable database did not become ready")
        assert int(version) // 10000 == major
        print("PostgreSQL", version, "on disposable loopback binding")
        yield options
    finally:
        docker("rm", "-f", "-v", container)


def migrate_hosted_fixture(admin):
    """Replay only the known public-schema baseline and application migration chain."""
    admin.execute("CREATE ROLE service_role NOLOGIN BYPASSRLS; CREATE ROLE supabase_admin NOLOGIN")
    for owner in ("postgres", "supabase_admin"):
        for objects in ("TABLES", "SEQUENCES", "FUNCTIONS"):
            admin.execute(sql.SQL("ALTER DEFAULT PRIVILEGES FOR ROLE {} IN SCHEMA public "
                                  "GRANT ALL ON {} TO anon,authenticated,service_role").format(
                                      sql.Identifier(owner), sql.SQL(objects)))
    revisions = ("4cc94c6387c0", "b9e240cde817", "c8a4913fe620", "f832ad1c2470", "78a24bc35ef1")
    previous = None
    for revision in revisions:
        output = StringIO()
        config = Config(str(ROOT / "alembic.ini"), output_buffer=output)
        command.upgrade(config, f"{previous}:{revision}" if previous else revision, sql=True)
        admin.execute(output.getvalue())
        assert admin.execute("SELECT version_num FROM alembic_version").fetchall() == [(revision,)]
        if previous is None:
            assert admin.execute("SELECT count(*) FROM pg_tables WHERE schemaname='public'").fetchone() == (3,)
            admin.execute("INSERT INTO banks(bank_id,name,slug) VALUES(999,'Legacy fixture','legacy')")
            admin.execute("INSERT INTO credit_cards(card_id,bank_id,name,slug) VALUES(999,999,'Legacy','legacy')")
        previous = revision
    assert admin.execute("SELECT bank_id FROM credit_cards WHERE card_id=999").fetchone() == (999,)
    admin.execute("SET osakard.preserve_public_temp='on'")


def provision(admin, passwords, hosted=False):
    from backend.app.db.database import engine
    assert engine.url.username == API
    output = StringIO()
    config = Config(str(ROOT / "alembic.ini"), output_buffer=output)
    admin.execute("CREATE ROLE anon; CREATE ROLE authenticated")
    if hosted:
        migrate_hosted_fixture(admin)
    else:
        command.upgrade(config, "head", sql=True)
        admin.execute(output.getvalue())
    admin.execute((ROOT / "infrastructure/postgresql/runtime_roles.sql").read_text("utf8"))
    for role in (API, ETL):
        admin.execute(sql.SQL("ALTER ROLE {} PASSWORD {}").format(
            sql.Identifier(role), sql.Literal(passwords[role])))
    # Historical states are fixtures installed by the owner before either runtime login.
    admin.execute("""
        INSERT INTO banks(name,slug) VALUES ('Fixture bank','fixture-bank');
        INSERT INTO credit_cards(card_id,bank_id,name,slug)
            SELECT n,1,'Sample '||n,'sample-'||n FROM generate_series(101,103) n;
        INSERT INTO data_sources(source_id,source_type,publisher,source_url,retrieved_at)
            SELECT n,'product_document','Fixture','https://example.invalid',now()
            FROM generate_series(101,103) n;
        INSERT INTO card_versions(version_id,card_id,source_id,version_number,observed_at,
                                  validation_status,published_at,effective_to)
            SELECT n,n,n,1,now(),CASE WHEN n=102 THEN 'pending' ELSE 'published' END,
                   CASE WHEN n<>102 THEN now() END, CASE WHEN n=103 THEN current_date-2 END
            FROM generate_series(101,103) n;
        INSERT INTO card_fees(version_id,source_id,fee_type,amount,currency,frequency,charge_method)
            SELECT n,n,'annual_membership',0,'PEN','annual','fixed'
            FROM generate_series(101,103) n
    """)


def denied(conn, statement):
    try:
        with conn.transaction():
            conn.execute(statement)
    except psycopg.errors.InsufficientPrivilege:
        return
    raise AssertionError("Expected insufficient privilege: " + statement)


def verify_identity(conn, role, preserve_temp=False):
    assert conn.execute("SELECT session_user,current_user").fetchone() == (role, role)
    assert conn.execute("""SELECT NOT(rolsuper OR rolbypassrls OR rolcreaterole OR rolcreatedb OR rolreplication)
        AND NOT EXISTS (SELECT FROM pg_auth_members WHERE member=r.oid)
        FROM pg_roles r WHERE rolname=current_user""").fetchone() == (True,)
    assert conn.execute("""SELECT bool_and(row_security_active(c.oid) AND
        NOT pg_has_role(current_user, c.relowner, 'MEMBER'))
        FROM pg_class c WHERE c.relnamespace='public'::regnamespace AND c.relkind='r'""").fetchone() == (True,)
    assert conn.execute("""SELECT count(*) FROM pg_class WHERE relkind='S'
        AND relnamespace='public'::regnamespace
        AND has_sequence_privilege(current_user,oid,'USAGE,SELECT,UPDATE')""").fetchone() == (0,)
    if preserve_temp:
        with conn.transaction():
            conn.execute("CREATE TEMP TABLE permitted(id int) ON COMMIT DROP")
    else:
        denied(conn, "CREATE TEMP TABLE forbidden(id int)")
    for statement in ("CREATE SCHEMA forbidden", "CREATE TABLE public.forbidden(id int)",
                      "ALTER TABLE banks DISABLE ROW LEVEL SECURITY",
                      "ALTER ROLE CURRENT_USER BYPASSRLS", "SET ROLE postgres",
                      "GRANT osakard_api TO osakard_etl",
                      "SELECT nextval('card_versions_version_id_seq')",
                      "SELECT setval('etl_runs_run_id_seq', 999)"):
        denied(conn, statement)
    with conn.transaction():
        conn.execute("SET LOCAL row_security=off")
        denied(conn, "SELECT version_id FROM card_versions")
    print(role, "authenticated, non-owner, RLS active; privilege and DDL denials passed")


def verify_api(conn):
    from backend.app.main import app
    for query in ("SELECT version_id FROM card_versions", "SELECT source_id FROM data_sources",
                  "SELECT version_id FROM card_fees"):
        assert conn.execute(query).fetchall() == [(101,)]
    for query in ("SELECT notes FROM data_sources", "SELECT * FROM etl_runs",
                  "SELECT * FROM data_quality_issues", "DELETE FROM card_versions",
                  "UPDATE credit_cards SET is_active=true", "INSERT INTO banks DEFAULT VALUES",
                  "TRUNCATE card_fees"):
        denied(conn, query)
    with TestClient(app) as client:
        catalog = client.get("/api/v1/catalog/cards")
        assert catalog.status_code == 200 and [i["card"]["card_id"] for i in catalog.json()["items"]] == [101]
        for endpoint in ("/catalog/cards/{}", "/data-sources/{}", "/credit-cards/{}/versions/current"):
            for key in (101, 102, 103):
                assert client.get("/api/v1"+endpoint.format(key)).status_code == (200 if key==101 else 404)
    print("API: catalog and evidence visible, pending/expired and private fields protected")


def verify_etl(conn, engine):
    from pipelines.cloud.events import ObjectRef
    from pipelines.cloud.worker import consume

    payload = json.loads((ROOT / "pipelines/cloud/fixture.json").read_bytes())
    payload[0]["monthly_spend"] = "5.00"
    payload.append({})  # Exercise incident creation in the same real batch.
    fetch = lambda _: json.dumps(payload).encode()
    sessions = sessionmaker(engine, autoflush=False)
    ref = ObjectRef("incoming/fixtures/roles.json", "0"*32, None)
    result = consume(ref, sessions, fetch)
    assert result["status"] == "partial_success" and not result["replayed"]
    assert consume(ref, sessions, fetch)["replayed"]
    assert conn.execute("SELECT records_inserted, records_rejected FROM etl_runs").fetchall() == [(1, 1)]
    assert conn.execute("SELECT status FROM data_quality_issues").fetchall() == [("open",)]
    assert conn.execute("""SELECT c.is_active,v.validation_status,w.minimum_amount
        FROM credit_cards c JOIN card_versions v USING(card_id) JOIN card_fees f USING(version_id)
        JOIN waiver_rules w USING(fee_id) WHERE c.slug='fixture-sample'""").fetchone() == (False,"pending",5)
    second_ref = ObjectRef("incoming/fixtures/another.json", "1"*32, None)
    repeated = consume(second_ref, sessions, lambda _: json.dumps(payload[:1]).encode())
    assert repeated["status"] == "success" and not repeated["replayed"]
    assert conn.execute("SELECT records_inserted,records_updated FROM etl_runs WHERE run_id=%s",
                        (repeated["run_id"],)).fetchone() == (0, 0)
    for statement in (
        "UPDATE card_versions SET validation_status='validated' WHERE version_id=102",
        "UPDATE card_versions SET validation_status='published', published_at=now() WHERE version_id=102",
        "UPDATE card_versions SET fees_verified=true WHERE version_id=102",
        "UPDATE card_versions SET version_id=version_id WHERE version_id=102",
        "UPDATE banks SET bank_id=bank_id WHERE bank_id=1",
        "UPDATE credit_cards SET is_active=true WHERE slug='fixture-sample'",
        "INSERT INTO card_versions(card_id,source_id,version_number,observed_at,validation_status,published_at)"
        " VALUES(101,101,2,now(),'published',now())",
        "INSERT INTO card_fees(version_id,source_id,fee_type,currency,frequency,charge_method)"
        " VALUES(101,101,'insurance','PEN','annual','fixed')",
        "UPDATE card_fees SET amount=0", "DELETE FROM card_versions", "SELECT * FROM alembic_version",
    ):
        denied(conn, statement)
    # PostgreSQL may only warn on GRANT when the grantor lacks a grant option.
    # Verify the recipient's effective privilege regardless of the response.
    try:
        conn.execute("GRANT UPDATE(status) ON etl_runs TO osakard_api")
    except psycopg.errors.InsufficientPrivilege:
        pass
    assert conn.execute("SELECT has_column_privilege('osakard_api','etl_runs','status','UPDATE')").fetchone() == (False,)
    print("ETL: staging, incident, run completion, replay, identity allocation and review denials passed")


def verify_fee_races(admin, options, password):
    """The second writer must actually wait for the first before the FK rejects it."""
    confirm = "UPDATE card_fees SET no_waiver_verified=true WHERE fee_id=%s"
    insert = """INSERT INTO waiver_rules(fee_id,source_id,rule_type,description,is_machine_evaluable)
        VALUES (%s,101,'other','Fixture',false)"""
    for version, first, second, expected in (
        (101, confirm, insert, (True, 0)),
        (103, insert, confirm, (False, 1)),
    ):
        fee, = admin.execute("""UPDATE card_fees SET source_locator='Fixture p.2'
            WHERE version_id=%s RETURNING fee_id""", (version,)).fetchone()
        with psycopg.connect(**options, user="postgres", password=password) as a, \
             psycopg.connect(**options, user="postgres", password=password) as b:
            for conn in (a, b):
                conn.execute("SET LOCAL statement_timeout='8s'")
                conn.execute("SET LOCAL lock_timeout='6s'")
            a.execute(first, (fee,))
            with ThreadPoolExecutor(max_workers=1) as executor:
                future = executor.submit(b.execute, second, (fee,))
                try:
                    deadline = time.monotonic() + 4
                    while not admin.execute("SELECT %s = ANY(pg_blocking_pids(%s))",
                                            (a.info.backend_pid, b.info.backend_pid)).fetchone()[0]:
                        if future.done() or time.monotonic() >= deadline:
                            raise AssertionError("Second transaction did not wait for the first")
                        time.sleep(0.025)
                finally:
                    a.commit()
                try:
                    future.result(timeout=8)
                except psycopg.errors.ForeignKeyViolation as exc:
                    assert exc.diag.constraint_name == "fk_rule_fee_allows_waivers"
                    b.rollback()
                else:
                    raise AssertionError("Conflicting write succeeded")
        state = admin.execute("""SELECT no_waiver_verified,
            (SELECT count(*) FROM waiver_rules WHERE fee_id=f.fee_id)
            FROM card_fees f WHERE fee_id=%s""", (fee,)).fetchone()
        assert state == expected
        print("Concurrent transactions: blocked writer rejected (23503); persisted", state)


def verify_fee_permissions(conn, role):
    assert conn.execute("""SELECT has_column_privilege(current_user,'card_fees','no_waiver_verified','SELECT'),
        has_column_privilege(current_user,'card_fees','no_waiver_verified','INSERT'),
        has_column_privilege(current_user,'card_fees','no_waiver_verified','UPDATE')""").fetchone() == (True, False, False)
    denied(conn, """INSERT INTO card_fees(version_id,source_id,fee_type,amount,currency,frequency,
        charge_method,source_locator,no_waiver_verified)
        VALUES(102,102,'annual_membership',75,'PEN','annual','fixed','Fixture p.2',true)""")
    denied(conn, "UPDATE card_fees SET no_waiver_verified=true WHERE version_id=102")
    if role == API:
        assert conn.execute("SELECT version_id,no_waiver_verified FROM card_fees").fetchall() == [(101, True)]
    else:
        assert conn.execute("""SELECT f.no_waiver_verified FROM card_fees f
            JOIN card_versions v USING(version_id) JOIN credit_cards c USING(card_id)
            WHERE c.slug='fixture-sample'""").fetchall() == [(False,)]
    print(role, "fee evidence: SELECT allowed, INSERT and UPDATE rejected (42501)")


def verify_service_boundary(admin):
    # Sentinels model unrelated objects, including one in the shared public schema.
    admin.execute("""CREATE SCHEMA managed_fixture;
        CREATE TABLE managed_fixture.sample(id integer);
        GRANT USAGE ON SCHEMA managed_fixture TO service_role;
        GRANT SELECT ON managed_fixture.sample TO service_role;
        CREATE TABLE public.unrelated_fixture(id integer);
        ALTER TABLE public.unrelated_fixture ENABLE ROW LEVEL SECURITY""")
    script = (ROOT / "infrastructure/postgresql/restrict_service_role.sql").read_text("utf8")
    admin.execute(script)
    admin.execute(script)
    with admin.transaction():
        admin.execute("SET LOCAL ROLE service_role")
        for query in ("SELECT version_id FROM public.card_versions",
                      "UPDATE public.card_fees SET no_waiver_verified=true",
                      "SELECT last_value FROM public.banks_bank_id_seq"):
            denied(admin, query)
        admin.execute("SELECT id FROM managed_fixture.sample")
        admin.execute("SELECT id FROM public.unrelated_fixture")
        assert admin.execute("SELECT rolbypassrls FROM pg_roles WHERE rolname=current_user").fetchone() == (True,)
    admin.execute("DROP TABLE public.unrelated_fixture")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--hosted-baseline", action="store_true", help="Exercise hosted ACLs on disposable PostgreSQL 17")
    hosted = parser.parse_args().hosted_baseline
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    passwords = {key: secrets.token_urlsafe(32) for key in ("postgres", API, ETL)}
    with disposable_postgres(passwords["postgres"], 17 if hosted else 16) as options:
        with patch.object(dotenv, "load_dotenv", return_value=False), patch.dict(os.environ, {
            "DB_USER": API, "DB_PASSWORD": passwords[API], "DB_NAME": DATABASE,
            "DB_HOST": options["host"], "DB_PORT": str(options["port"]), "DB_SSLMODE":"disable",
        }):
            with psycopg.connect(**options, user="postgres", password=passwords["postgres"], autocommit=True) as admin:
                provision(admin, passwords, hosted)
                if hosted:
                    assert admin.execute("""SELECT EXISTS(SELECT FROM pg_database d,
                        LATERAL aclexplode(coalesce(d.datacl,acldefault('d',d.datdba))) a
                        WHERE d.datname=current_database() AND a.grantee=0
                        AND a.privilege_type='TEMPORARY')""").fetchone() == (True,)
                    with admin.transaction():
                        admin.execute("SET LOCAL ROLE service_role")
                        assert admin.execute("SELECT count(*) FROM card_versions").fetchone() == (3,)
                        assert admin.execute("""SELECT has_column_privilege(current_user,'card_fees',
                            'no_waiver_verified','UPDATE')""").fetchone() == (True,)
                    verify_service_boundary(admin)
                    print("Hosted baseline: broad service access reproduced, then restricted on application objects")
                verify_fee_races(admin, options, passwords["postgres"])
            from backend.app.db.database import engine as api_engine
            etl_engine = create_engine(URL.create("postgresql+psycopg", ETL, passwords[ETL],
                                       options["host"], options["port"], DATABASE), hide_parameters=True)
            try:
                for role in (ETL, API):
                    try:
                        with psycopg.connect(**options, user=role, password=secrets.token_urlsafe(32)):
                            raise AssertionError("Endpoint accepted incorrect password")
                    except psycopg.OperationalError as exc:
                        if "password authentication failed" not in str(exc):
                            raise
                    with psycopg.connect(**options, user=role, password=passwords[role], autocommit=True) as conn:
                        verify_identity(conn, role, hosted)
                        if role == ETL:
                            verify_etl(conn, etl_engine)
                        else:
                            verify_api(conn)
                        verify_fee_permissions(conn, role)
                        runtime_engine = etl_engine if role == ETL else api_engine
                        with runtime_engine.connect() as session:
                            assert session.exec_driver_sql("SELECT session_user,current_user").one() == (role, role)
            finally:
                api_engine.dispose()
                etl_engine.dispose()


if __name__ == "__main__":
    main()
