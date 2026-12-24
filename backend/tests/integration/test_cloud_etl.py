import json
from hashlib import sha256
from pathlib import Path
from unittest.mock import Mock

import pytest
from sqlalchemy import event, func, select
from sqlalchemy.orm import sessionmaker

from backend.app.models import Bank, CardVersion, CreditCard, EtlRun
from pipelines.catalog import extract
from pipelines.cloud import worker
from pipelines.cloud.events import BUCKET, QUEUE, ObjectRef

pytestmark = pytest.mark.integration
DATA = Path("pipelines/cloud/fixture.json").read_bytes()
REF = ObjectRef("incoming/fixtures/sample.json", "a" * 32, len(DATA))


@pytest.fixture
def sessions(db_session):
    connection = db_session.connection()
    db_session.add(Bank(bank_id=1, name="Fixture Bank", slug="fixture-bank"))
    db_session.flush()

    def assign_id(mapper, conn, target):
        target.card_id = 1

    if connection.dialect.name == "sqlite":
        event.listen(CreditCard, "before_insert", assign_id)
    try:
        yield sessionmaker(bind=connection, join_transaction_mode="create_savepoint", autoflush=False)
    finally:
        if event.contains(CreditCard, "before_insert", assign_id):
            event.remove(CreditCard, "before_insert", assign_id)


def test_replay_and_trace(sessions):
    fetch = Mock(return_value=DATA)
    first = worker.consume(REF, sessions, fetch)
    repeat = worker.consume(REF, sessions, fetch)
    assert repeat == first | {"replayed": True}
    fetch.assert_called_once()
    with sessions() as db:
        run = db.scalar(select(EtlRun))
        assert json.loads(run.execution_notes)["sha256"] == sha256(DATA).hexdigest()
        assert json.loads(run.execution_notes)["key"] == REF.key
        version = db.scalars(select(CardVersion)).one()
        assert version.validation_status == "pending" and not version.card.is_active
        assert version.source.source_url == "https://example.invalid/catalog"
        assert not version.fees_verified and not version.cashback_verified
        assert version.etl_run_id == first["run_id"]
    assert not extract(DATA).rows


def test_another_key_reuses_business_deduplication(sessions):
    worker.consume(REF, sessions, lambda _: DATA)
    other = ObjectRef("incoming/fixtures/another.json", REF.etag, REF.size)
    worker.consume(other, sessions, lambda _: DATA)
    with sessions() as db:
        assert db.scalar(select(func.count()).select_from(EtlRun)) == 2
        assert db.scalar(select(func.count()).select_from(CardVersion)) == 1


def test_data_errors_are_not_transport_errors(sessions):
    invalid = json.loads(DATA)[0] | {"bank": "other"}
    result = worker.consume(REF, sessions, lambda _: json.dumps([invalid]).encode())
    assert result["status"] == "failed"
    with sessions() as db:
        run = db.get(EtlRun, result["run_id"])
        assert run.records_rejected == 1 and len(run.issues) == 1
        assert not db.scalar(select(CreditCard))


def test_technical_error_rolls_back_then_retries(monkeypatch, sessions):
    original = worker.load_batch

    def fail(db, batch):
        original(db, batch)
        raise RuntimeError("fixture")

    with monkeypatch.context() as patch:
        patch.setattr(worker, "load_batch", fail)
        with pytest.raises(RuntimeError):
            worker.consume(REF, sessions, lambda _: DATA)
    with sessions() as db:
        assert not db.scalar(select(EtlRun)) and not db.scalar(select(CreditCard))
    assert worker.consume(REF, sessions, lambda _: DATA)["status"] == "success"


def test_nested_notification(monkeypatch, sessions):
    body = {"Records": [{
        "eventSource": "aws:s3", "eventName": "ObjectCreated:Put",
        "s3": {"bucket": {"name": BUCKET}, "object": {
            "key": REF.key, "eTag": REF.etag, "size": len(DATA),
        }},
    }]}
    message = {"eventSource": "aws:sqs", "eventSourceARN": QUEUE, "body": json.dumps(body)}
    engine = Mock()
    monkeypatch.setattr(worker, "local_engine", lambda: engine)
    monkeypatch.setattr(worker, "sessionmaker", lambda *a, **kw: sessions)
    fetch = Mock(return_value=DATA)
    monkeypatch.setattr(worker, "read_object", fetch)
    assert worker.lambda_handler({"Records": [message, message]}, None) == {"processed": 2}
    fetch.assert_called_once_with(REF)
    engine.dispose.assert_called_once()
