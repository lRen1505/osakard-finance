from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy.exc import IntegrityError

from backend.app.models import Bank, CreditCard, DataSource, InterestRate
from backend.app.schemas.card_version import CardVersionCreate
from backend.app.schemas.data_quality_issue import DataQualityIssueCreate
from backend.app.schemas.etl_run import EtlRunStart
from backend.app.schemas.financial_product import FinancialConditionsCreate, SpendingCategoryCreate
from backend.app.services.card_version_service import CardVersionService
from backend.app.services.data_quality_issue_service import DataQualityIssueService
from backend.app.services.etl_run_service import EtlRunService
from backend.app.services.financial_product_service import FinancialProductService

pytestmark = pytest.mark.integration
TIME = datetime(2025, 1, 1, tzinfo=UTC)
PATH = "/api/v1/credit-cards/1/financial-conditions"
CATEGORIES = "/api/v1/spending-categories/"


@pytest.fixture
def product(db_session):
    return FinancialProductService(db_session)


@pytest.fixture
def version(db_session):
    bank = Bank(bank_id=1, name="Fixture", slug="fixture")
    db_session.add(CreditCard(card_id=1, bank=bank, name="Fixture", slug="fixture"))
    for key in range(1, 7):
        db_session.add(DataSource(
            source_id=key, source_type="product_document", publisher="Example",
            source_url=f"https://example.invalid/{key}", retrieved_at=TIME, notes="internal",
        ))
    db_session.flush()
    return CardVersionService(db_session).create_pending(CardVersionCreate(
        card_id=1, source_id=1, version_number=1, observed_at=TIME,
    ))


@pytest.fixture
def snapshot(product):
    category = product.create_category(SpendingCategoryCreate(name="Example"))
    return FinancialConditionsCreate(
        rates=[dict(source_id=2, rate_type="TEA", transaction_type="fixture",
                    currency="PEN", min_rate=0, is_referential=True)],
        fees=[dict(source_id=3, fee_type="annual_membership", amount=0, currency="USD",
                   frequency="annual", charge_method="fixed", waivers=[
                       dict(source_id=4, rule_type="other", description="Manual"),
                   ])],
        rewards=[dict(source_id=5, reward_type="points", category_scope="specific",
                      category_ids=[category.category_id])],
        requirements=[dict(source_id=6, requirement_type="documentation", description="Fixture")],
    )


def publish(db_session, version):
    service = CardVersionService(db_session)
    service.review(version.version_id, approved=True)
    service.publish(version.version_id)


def test_conditions_and_evidence(client, db_session, version, product, snapshot):
    product.record_conditions(version.version_id, snapshot)
    urls = [f"/api/v1/data-sources/{key}" for key in range(1, 7)]
    assert client.get(PATH).status_code == 404
    assert all(client.get(url).status_code == 404 for url in urls)
    publish(db_session, version)
    response = client.get(PATH)
    assert response.status_code == 200
    body = response.json()
    assert body["rates"][0]["min_rate"] == "0.0000"
    assert body["rates"][0]["max_rate"] is None
    assert body["fees"][0]["amount"] == "0.00"
    assert body["fees"][0]["waivers"][0]["source"]["source_id"] == 4
    assert body["rewards"][0]["categories"] == client.get(CATEGORIES).json()
    assert body["requirements"][0]["minimum_income"] is None
    assert "internal" not in response.text
    assert all(client.get(url).status_code == 200 for url in urls)
    version.card.bank.is_active = False
    db_session.flush()
    assert client.get(PATH).status_code == 404
    assert all(client.get(url).status_code == 404 for url in urls)


@pytest.mark.parametrize("key", ["0", "-1", "abc", str(2**63)])
def test_invalid_id(client, key):
    assert client.get(PATH.replace("/1/", f"/{key}/")).status_code == 422


def test_no_conditions(client, db_session, version):
    publish(db_session, version)
    data = client.get(PATH).json()
    assert all(data[key] == [] for key in ("rates", "fees", "rewards", "requirements"))


def test_snapshot_not_overwritten(product, version, snapshot, db_session):
    with pytest.raises(ValueError, match="At least"):
        product.record_conditions(version.version_id, FinancialConditionsCreate())
    product.record_conditions(version.version_id, snapshot)
    with pytest.raises(ValueError, match="already"):
        product.record_conditions(version.version_id, snapshot)
    publish(db_session, version)
    with pytest.raises(ValueError, match="pending"):
        product.record_conditions(version.version_id, snapshot)


def test_failed_snapshot_rolls_back(product, version, snapshot):
    snapshot.requirements[0].source_id = 999
    with pytest.raises(IntegrityError):
        product.record_conditions(version.version_id, snapshot)
    assert not any((version.rates, version.fees, version.rewards, version.requirements))
    snapshot.requirements[0].source_id = 6
    product.record_conditions(version.version_id, snapshot)
    assert len(version.fees) == 1


def test_inactive_category(client, product, version, snapshot, db_session):
    product.active_categories()[0].is_active = False
    for name in ("Zulu", "Alpha"):
        product.create_category(SpendingCategoryCreate(name=name))
    db_session.flush()
    assert [row["name"] for row in client.get(CATEGORIES).json()] == ["Alpha", "Zulu"]
    with pytest.raises(ValueError, match="inactive"):
        product.record_conditions(version.version_id, snapshot)


@pytest.mark.parametrize("low,high,field", [
    (2, 1, "range"), (-1, 1, "min_rate"), (None, -1, "max_rate"),
])
def test_database_rate_check(db_session, version, low, high, field):
    with pytest.raises(IntegrityError, match=f"ck_interest_rates_{field}"):
        with db_session.begin_nested():
            db_session.add(InterestRate(
                version_id=version.version_id, source_id=1, rate_type="TEA",
                transaction_type="fixture", currency="USD", min_rate=low,
                max_rate=high, is_referential=True,
            ))
            db_session.flush()


def test_internal_issue_lifecycle(db_session, client):
    run = EtlRunService(db_session).start(EtlRunStart(pipeline_name="fixture", started_at=TIME))
    service = DataQualityIssueService(db_session)
    issue = service.record(DataQualityIssueCreate(
        run_id=run.run_id, entity_name="interest_rates", issue_type="missing_value",
        severity="warning", description="Fixture", detected_at=TIME,
    ))
    assert service.open_for_run(run.run_id) == [issue]
    with pytest.raises(ValueError, match="precedes"):
        service.resolve(issue.issue_id, TIME - timedelta(seconds=1))
    assert service.resolve(issue.issue_id, TIME).status == "resolved"
    assert service.open_for_run(run.run_id) == []
    with pytest.raises(ValueError, match="open"):
        service.resolve(issue.issue_id, TIME)
    assert "DataQualityIssue" not in client.get("/openapi.json").text
