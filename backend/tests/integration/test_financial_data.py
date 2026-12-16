from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import event
from sqlalchemy.exc import IntegrityError

from backend.app.models import Bank, CardVersion, CreditCard
from backend.app.schemas.card_version import CardVersionCreate
from backend.app.schemas.data_source import DataSourceCreate
from backend.app.schemas.etl_run import EtlRunFinish, EtlRunStart
from backend.app.services.card_version_service import CardVersionService
from backend.app.services.data_source_service import DataSourceService
from backend.app.services.etl_run_service import EtlRunService

pytestmark = pytest.mark.integration
OBSERVED = datetime(2025, 1, 1, tzinfo=UTC)
CURRENT = "/api/v1/credit-cards/1/versions/current"
SOURCES = "/api/v1/data-sources/"


@pytest.fixture
def source(db_session):
    bank = Bank(bank_id=1, name="Example", slug="example")
    db_session.add(CreditCard(card_id=1, bank=bank, name="Example", slug="example"))
    return DataSourceService(db_session).record(DataSourceCreate(
        source_type="product_document",
        publisher="Example",
        source_url="https://example.invalid/catalog",
        retrieved_at=OBSERVED,
        notes="internal",
        content_hash="a" * 64,
    ))


@pytest.fixture
def versions(db_session):
    return CardVersionService(db_session)


@pytest.fixture
def pending(source, versions):
    return versions.create_pending(CardVersionCreate(
        card_id=1, source_id=source.source_id, version_number=1, observed_at=OBSERVED,
    ))


@pytest.fixture
def published(versions, pending):
    versions.review(pending.version_id, approved=True)
    return versions.publish(pending.version_id)


def successor(versions, source, number=2):
    version = versions.create_pending(CardVersionCreate(
        card_id=1, source_id=source.source_id, version_number=number, observed_at=OBSERVED,
    ))
    return versions.review(version.version_id, approved=True)


def test_public_contract(client, published, source):
    assert published.etl_run_id is None
    assert published in source.versions and published in published.card.versions
    response = client.get(CURRENT)
    assert response.status_code == 200
    data = response.json()
    assert data["version_id"] == published.version_id
    assert data["validation_status"] == "published"
    assert data["effective_from"] is data["effective_to"] is None
    assert data["published_at"].endswith("Z")
    assert data["observed_at"] == "2025-01-01T00:00:00Z"
    assert data["source"]["retrieved_at"] == "2025-01-01T00:00:00Z"
    assert "etl_run_id" not in data
    evidence = client.get(SOURCES + str(source.source_id))
    assert evidence.status_code == 200
    assert evidence.json() == data["source"]
    assert set(evidence.json()) == {
        "source_id", "source_type", "publisher", "title", "source_url",
        "retrieved_at", "published_date",
    }
    assert data["source"]["source_url"] == "https://example.invalid/catalog"


@pytest.mark.parametrize("decision", [None, False, True])
def test_unpublished_is_private(client, versions, pending, decision):
    if decision is not None:
        versions.review(pending.version_id, approved=decision)
    assert client.get(CURRENT).status_code == 404
    assert client.get(SOURCES + str(pending.source_id)).status_code == 404


@pytest.mark.parametrize("reason", ["card", "bank", "expired", "future", "scheduled"])
def test_visibility_applies_to_source_and_card(client, db_session, published, reason):
    if reason == "card":
        published.card.is_active = False
    elif reason == "bank":
        published.card.bank.is_active = False
    elif reason == "expired":
        published.effective_to = date(2000, 1, 1)
    elif reason == "future":
        published.effective_from = date(2999, 1, 1)
    else:
        published.published_at = datetime(2999, 1, 1, tzinfo=UTC)
    db_session.flush()
    assert client.get(CURRENT).status_code == 404
    assert client.get(SOURCES + str(published.source_id)).status_code == 404


def test_inclusive_dates_and_lima_midnight(db_session, versions, published):
    published.effective_from = published.effective_to = date(2099, 1, 1)
    db_session.flush()
    at = datetime(2099, 1, 2, 4, 59, tzinfo=UTC)
    assert versions.repository.get_current(1, at) is published
    assert versions.repository.get_current(1, at + timedelta(minutes=1)) is None


def test_replace_keeps_history_and_repeated_url(client, db_session, versions, published):
    source = DataSourceService(db_session).record(DataSourceCreate(
        source_type="product_document", publisher="Example",
        source_url=published.source.source_url, retrieved_at=OBSERVED + timedelta(days=1),
    ))
    assert source.source_id != published.source_id
    next_version = successor(versions, source)
    versions.publish(next_version.version_id)
    db_session.expire_all()
    assert published.validation_status == "superseded"
    assert published.superseded_at == next_version.published_at
    assert client.get(CURRENT).json()["version_number"] == 2
    assert client.get(SOURCES + str(published.source_id)).status_code == 404


def test_atomic_replacement_even_when_second_write_fails(db_session, versions, published, source):
    candidate = successor(versions, source)

    def fail_publication(session, *_):
        if candidate in session.dirty and candidate.validation_status == "published":
            assert published.validation_status == "superseded"
            raise RuntimeError("Simulated second write failure")

    event.listen(db_session, "before_flush", fail_publication)
    try:
        with pytest.raises(RuntimeError, match="second write"):
            versions.publish(candidate.version_id)
    finally:
        event.remove(db_session, "before_flush", fail_publication)
    db_session.expire_all()
    assert versions.get_current(1) is published
    assert published.superseded_at is None
    assert candidate.validation_status == "validated"


def test_cannot_publish_older_version(versions, source):
    newest = successor(versions, source, 2)
    versions.publish(newest.version_id)
    older = successor(versions, source, 1)
    with pytest.raises(ValueError, match="increase"):
        versions.publish(older.version_id)
    assert versions.get_current(1) is newest


@pytest.mark.parametrize("field", ["effective_to", "effective_from"])
def test_out_of_range_does_not_replace(versions, published, source, field):
    candidate = successor(versions, source)
    today = datetime.now(ZoneInfo("America/Lima")).date()
    setattr(candidate, field, today + timedelta(days=2 if field == "effective_from" else -2))
    with pytest.raises(ValueError):
        versions.publish(candidate.version_id)
    assert versions.get_current(1) is published


@pytest.mark.parametrize("invalid, error", [
    ({"version_number": 1}, "UNIQUE"),
    ({"version_number": 0}, "ck_card_versions_number"),
    ({"source_id": None}, "NOT NULL"),
    ({"source_id": 999}, "FOREIGN KEY"),
    ({"etl_run_id": 999}, "FOREIGN KEY"),
    ({"card_id": 999}, "FOREIGN KEY"),
    ({"validation_status": "published"}, "ck_card_versions_publication"),
    ({"validation_status": "published", "published_at": OBSERVED}, "UNIQUE"),
    ({"effective_from": date(2025, 1, 2), "effective_to": date(2025, 1, 1)},
     "ck_card_versions_dates"),
])
def test_database_version_constraints(db_session, published, invalid, error):
    values = dict(card_id=1, source_id=published.source_id, observed_at=OBSERVED,
                  version_number=2, validation_status="pending")
    db_session.add(CardVersion(**(values | invalid)))
    with pytest.raises(IntegrityError) as caught:
        db_session.flush()
    original = caught.value.orig
    states = {"UNIQUE": "23505", "NOT NULL": "23502", "FOREIGN KEY": "23503"}
    if hasattr(original, "sqlstate") and error in states:
        assert original.sqlstate == states[error]
    else:
        assert error in str(original)


@pytest.mark.parametrize("status", ["success", "failed", "partial_success"])
def test_etl_lifecycle(db_session, source, versions, status):
    service = EtlRunService(db_session)
    run = service.start(EtlRunStart(pipeline_name="sample", started_at=OBSERVED))
    assert run.status == "running" and run.records_processed == 0
    version = versions.create_pending(CardVersionCreate(
        card_id=1, source_id=source.source_id, etl_run_id=run.run_id,
        version_number=1, observed_at=OBSERVED,
    ))
    assert version.etl_run is run and version in run.versions
    result = EtlRunFinish(
        finished_at=OBSERVED + timedelta(minutes=1), status=status,
        records_processed=1, records_inserted=1, records_updated=0, records_rejected=0,
    )
    assert service.finish(run.run_id, result).status == status
    with pytest.raises(ValueError, match="running"):
        service.finish(run.run_id, result)


def test_database_rejects_negative_counters(db_session):
    run = EtlRunService(db_session).start(EtlRunStart(pipeline_name="sample", started_at=OBSERVED))
    run.records_processed = -1
    with pytest.raises(IntegrityError, match="ck_etl_runs_counts"):
        db_session.flush()


def test_database_rejects_invalid_hash(db_session, source):
    source.content_hash = "z" * 64
    with pytest.raises(IntegrityError, match="ck_data_sources_hash"):
        db_session.flush()


@pytest.mark.parametrize("value", ["0", "-1", "abc", "9223372036854775808"])
def test_identifiers(client, value):
    assert client.get(SOURCES + value).status_code == 422
    assert client.get(f"/api/v1/credit-cards/{value}/versions/current").status_code == 422


def test_read_only_openapi(client):
    spec = client.get("/openapi.json").json()
    assert not any("etl-runs" in path for path in spec["paths"])
    for path in ("/api/v1/credit-cards/{card_id}/versions/current",
                 "/api/v1/data-sources/{source_id}"):
        assert set(spec["paths"][path]) == {"get"}
        responses = spec["paths"][path]["get"]["responses"]
        assert set(responses) == {"200", "404", "422"}
        assert responses["404"]["content"]["application/json"]["schema"]["$ref"].endswith(
            "/ErrorResponse"
        )
