import json
from itertools import count

import pytest
from sqlalchemy import event, func, select

from backend.app.models import Bank, CardVersion, CreditCard, DataSource, EtlRun
from pipelines.admin import deactivate_card, review_capture
from pipelines.catalog import SOURCES
from pipelines.load import load_catalog

pytestmark = pytest.mark.integration


@pytest.fixture
def banks(db_session):
    # SQLite does not auto-generate BIGINT identities for the original catalog.
    ids = count(1)

    def assign_id(mapper, connection, target):
        if target.card_id is None:
            target.card_id = next(ids)

    if db_session.get_bind().dialect.name == "sqlite":
        event.listen(CreditCard, "before_insert", assign_id)
    try:
        for key, slug in enumerate(SOURCES, 1):
            db_session.add(Bank(bank_id=key, slug=slug, name=slug))
        db_session.flush()
        yield
    finally:
        if event.contains(CreditCard, "before_insert", assign_id):
            event.remove(CreditCard, "before_insert", assign_id)


def payload(*rows):
    return json.dumps(rows).encode()


@pytest.fixture
def sample():
    return dict(bank="bcp", name="Visa Fixture", network="Visa", annual_fee="1",
                currency="PEN", monthly_spend="1", source_url=SOURCES["bcp"],
                retrieved_at="2024-01-01T00:00:00Z", locator="Fixture")


def test_snapshot_replay(db_session, banks, client, sample):
    data = payload(*(sample | dict(bank=bank, source_url=url, name=f"Fixture {i}")
                     for bank, url in SOURCES.items() for i in range(5)))
    first = load_catalog(db_session, data)
    assert first.status == "success" and first.records_inserted == 25
    second = load_catalog(db_session, data)
    assert second.execution_notes == "unchanged=25 duplicates=0"
    assert second.records_updated == second.records_inserted == second.records_rejected == 0
    versions = db_session.scalars(select(CardVersion)).all()
    assert len(versions) == 25
    for version in versions:
        assert version.validation_status == "pending" and not version.card.is_active
        assert version.etl_run_id == first.run_id
        assert version.fees[0].source.source_url == SOURCES[version.card.bank.slug]
        assert version.fees[0].source_id == version.source_id
        assert all(not w.is_machine_evaluable for w in version.fees[0].waivers)
    assert client.get("/api/v1/credit-cards/").json() == []


def test_history_and_stale_capture(db_session, banks, sample):
    load_catalog(db_session, payload(sample))
    newer = sample | {"annual_fee": "2", "retrieved_at": "2024-02-01T00:00:00Z"}
    assert load_catalog(db_session, payload(newer)).records_updated == 1
    stale = load_catalog(db_session, payload(sample))
    assert stale.status == "failed" and stale.issues[0].issue_type == "outdated_information"
    versions = db_session.scalars(select(CardVersion).order_by(CardVersion.version_number)).all()
    assert [v.fees[0].amount for v in versions] == [1, 2]


def test_null_threshold_does_not_confirm_absence(db_session, banks, sample, client):
    load_catalog(db_session, payload(sample | dict(annual_fee="75", monthly_spend=None)))
    version = db_session.scalar(select(CardVersion))
    fee, = version.fees
    assert fee.amount == 75 and fee.waivers == [] and not fee.no_waiver_verified
    assert version.validation_status == "pending"
    assert client.get(f"/api/v1/credit-cards/{version.card_id}/financial-conditions").status_code == 404


def test_partial_load_and_safe_issue(db_session, banks, sample):
    run = load_catalog(db_session, payload(sample, sample, {"invalid": "private"}))
    assert (run.records_processed, run.records_inserted, run.records_rejected) == (3, 1, 1)
    assert run.status == "partial_success"
    assert run.issues[0].record_reference == "row:3"
    assert "private" not in run.issues[0].description


def test_unknown_bank(db_session, sample):
    run = load_catalog(db_session, payload(sample))
    assert run.status == "failed" and run.issues[0].issue_type == "missing_value"


@pytest.mark.parametrize("approve", [True, False])
def test_review_is_explicit(db_session, banks, sample, approve, client):
    load_catalog(db_session, payload(sample))
    version = db_session.scalar(select(CardVersion))
    with pytest.raises(ValueError, match="mismatched"):
        review_capture(db_session, version.version_id, expected_digest="wrong", approve=True)
    assert version.validation_status == "pending"
    review_capture(db_session, version.version_id, expected_digest=version.source.content_hash,
                   approve=approve)
    path = f"/api/v1/credit-cards/{version.card_id}/financial-conditions"
    assert client.get(path).status_code == (200 if approve else 404)
    assert version.validation_status == ("published" if approve else "rejected")
    deactivate_card(db_session, version.card_id)
    assert client.get(path).status_code == 404


def test_atomic_load(db_session, banks, sample, monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("stop")

    monkeypatch.setattr("pipelines.load.FinancialProductService.record_conditions", fail)
    with pytest.raises(RuntimeError, match="stop"):
        load_catalog(db_session, payload(sample))
    for model in (CreditCard, CardVersion, DataSource, EtlRun):
        assert db_session.scalar(select(func.count()).select_from(model)) == 0
