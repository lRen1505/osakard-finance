import os
import sys
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import dotenv
import psycopg
import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.pool import StaticPool

from backend.app.db.database import SessionLocal, engine, get_db
from backend.app.main import app
from backend.app.models import Bank, CreditCard

pytestmark = pytest.mark.integration


def test_application_uses_isolated_configuration(test_engine):
    assert engine is test_engine
    assert engine.url.get_backend_name() == "sqlite"
    assert engine.url.database in (None, ":memory:")
    assert isinstance(engine.pool, StaticPool)
    with SessionLocal() as session:
        assert session.get_bind() is engine
    assert os.environ["DB_NAME"] == "fixture"


def test_dotenv_loading_is_disabled(monkeypatch):
    monkeypatch.setenv("ISOLATION_PROBE", "original")
    stream = StringIO("ISOLATION_PROBE=changed")

    loaded = dotenv.load_dotenv(stream=stream, override=True)

    assert loaded is False
    assert os.environ["ISOLATION_PROBE"] == "original"


@pytest.mark.parametrize(
    "connect",
    [psycopg.connect, psycopg.Connection.connect, psycopg.AsyncConnection.connect],
    ids=["module", "sync", "async"],
)
def test_postgres_is_blocked(connect):
    # Invalid syntax prevents a network attempt even if a guard regresses.
    with pytest.raises(RuntimeError, match="PostgreSQL connections are disabled"):
        connect("invalid-probe")


def test_connection_diagnostic_is_excluded(request, pytestconfig):
    diagnostic = pytestconfig.rootpath / "backend" / "test_connection.py"
    excluded = pytestconfig.getoption("ignore") or []

    assert diagnostic in {Path(path).resolve() for path in excluded}
    assert all(item.path != diagnostic for item in request.session.items)
    assert "backend.test_connection" not in sys.modules
    assert "test_connection" not in sys.modules


@pytest.mark.parametrize("commit", [False, True], ids=["flush", "commit"])
def test_session_rolls_back_fixtures(request, test_engine, commit):
    def assert_empty():
        with test_engine.connect() as connection:
            assert connection.scalar(select(Bank.bank_id).limit(1)) is None

    # Register first so this runs after the real db_session teardown.
    assert_empty()
    request.addfinalizer(assert_empty)
    session = request.getfixturevalue("db_session")
    session.add(Bank(bank_id=81, name="Fixture", slug="fixture"))
    session.flush()
    if commit:
        session.commit()

    assert session.scalar(select(Bank.bank_id)) == 81


@pytest.fixture
def previous_override():
    def sentinel():
        raise AssertionError("TestClient did not replace the previous override")

    with patch.dict(app.dependency_overrides, {get_db: sentinel}):
        previous = app.dependency_overrides.copy()
        yield
        assert app.dependency_overrides == previous


def test_client_restores_existing_overrides(previous_override, request):
    client = request.getfixturevalue("client")

    response = client.get("/api/v1/banks/")

    assert response.status_code == 200
    assert response.json() == []


def test_sqlite_rejects_card_without_bank(db_session):
    card = CreditCard(card_id=51, bank_id=99, name="Orphan", slug="orphan")

    with pytest.raises(IntegrityError, match="FOREIGN KEY constraint failed"):
        db_session.add(card)
        db_session.flush()
