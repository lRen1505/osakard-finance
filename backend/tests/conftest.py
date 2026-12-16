"""Isolate application imports before pytest collects test modules."""

import socket
import sys
from collections.abc import Iterator
from functools import wraps
from unittest.mock import patch

import dotenv
import psycopg
import pytest
import sqlalchemy
from fastapi.testclient import TestClient
from sqlalchemy import Engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool


def block_postgres(*args, **kwargs):
    raise RuntimeError("PostgreSQL connections are disabled in isolated tests")


def local_only(connect):
    @wraps(connect)
    def checked_connect(sock, address):
        # Windows event loops may use loopback sockets for internal signaling.
        if not isinstance(address, tuple) or address[0] not in ("127.0.0.1", "::1"):
            raise RuntimeError("External connections are disabled in isolated tests")
        return connect(sock, address)

    return checked_connect


def pytest_configure(config: pytest.Config) -> None:
    if "backend.app.db.database" in sys.modules:
        raise pytest.UsageError("Database imported before test isolation")

    guard = pytest.MonkeyPatch()
    config.add_cleanup(guard.undo)
    for key, value in {
        "DB_USER": "fixture",
        "DB_PASSWORD": "fixture",
        "DB_HOST": "localhost",
        "DB_PORT": "5432",
        "DB_NAME": "fixture",
        "DB_SSLMODE": "disable",
    }.items():
        guard.setenv(key, value)
    guard.setattr(dotenv, "load_dotenv", lambda *args, **kwargs: False)
    guard.setattr(psycopg, "connect", block_postgres)
    guard.setattr(psycopg.Connection, "connect", staticmethod(block_postgres))
    guard.setattr(psycopg.AsyncConnection, "connect", staticmethod(block_postgres))
    for method in ("connect", "connect_ex"):
        guard.setattr(socket.socket, method, local_only(getattr(socket.socket, method)))

    engine = sqlalchemy.create_engine(
        "sqlite://",
        poolclass=StaticPool,
        connect_args={"check_same_thread": False},
    )
    config.add_cleanup(engine.dispose)

    @event.listens_for(engine, "connect")
    def configure_sqlite(connection, _):
        connection.isolation_level = None
        connection.execute("PRAGMA foreign_keys=ON")

    @event.listens_for(engine, "begin")
    def begin_transaction(connection):
        # Start a real outer transaction before SQLite creates any savepoint.
        connection.exec_driver_sql("BEGIN")

    with patch.object(sqlalchemy, "create_engine", return_value=engine):
        from backend.app.db import database

    if database.engine is not engine:
        raise pytest.UsageError("Application database was not isolated")


@pytest.fixture(scope="session")
def test_engine() -> Engine:
    from backend.app.db.database import Base, engine
    from backend.app.models import Bank, CardVersion, CreditCard, DataSource, EtlRun

    models = (Bank, CreditCard, DataSource, EtlRun, CardVersion)
    Base.metadata.create_all(engine, tables=[model.__table__ for model in models])
    return engine


@pytest.fixture
def db_session(test_engine: Engine) -> Iterator[Session]:
    with test_engine.connect() as connection:
        transaction = connection.begin()
        try:
            with Session(connection, join_transaction_mode="create_savepoint") as db:
                yield db
        finally:
            transaction.rollback()


@pytest.fixture
def client(db_session: Session) -> Iterator[TestClient]:
    from backend.app.db.database import get_db
    from backend.app.main import app

    with patch.dict(app.dependency_overrides, {get_db: lambda: db_session}):
        with TestClient(app) as test_client:
            yield test_client
