from datetime import UTC, datetime

import pytest
from sqlalchemy import event
from sqlalchemy.exc import IntegrityError
from pydantic import ValidationError

from backend.app.models import Bank, CardVersion, CreditCard, DataSource
from backend.app.models import WaiverRule
from backend.app.schemas.financial_product import CardFeeCreate
from backend.app.schemas.financial_product import FinancialConditionsCreate, SpendingCategoryCreate
from backend.app.services.card_version_service import CardVersionService
from backend.app.services.financial_product_service import FinancialProductService

pytestmark = pytest.mark.integration
PATH = "/api/v1/simulations/annual"
PROFILE = dict(card_id=1, currency="PEN", payment_mode="full", monthly_spending=[{"amount": "500"}])


@pytest.fixture
def pending(db_session):
    bank = Bank(bank_id=1, name="Test", slug="test")
    card = CreditCard(card_id=1, bank=bank, name="Test", slug="test")
    now = datetime.now(UTC)
    source = DataSource(source_type="product_document", publisher="Test", notes="private",
                        source_url="https://example.invalid/1", retrieved_at=now)
    version = CardVersion(card=card, source=source, observed_at=now, version_number=1,
                          validation_status="pending")
    db_session.add(version)
    db_session.flush()
    assert not version.fees_verified and not version.cashback_verified
    sid = source.source_id
    FinancialProductService(db_session).record_conditions(version.version_id, FinancialConditionsCreate(
        fees=[dict(source_id=sid, fee_type="annual_membership", frequency="annual", amount=0,
                   currency="PEN", charge_method="fixed")],
        rewards=[dict(source_id=sid, reward_type="cashback", reward_rate="1",
                      reward_unit="percentage", category_scope="all", cap_period="unlimited",
                      is_machine_evaluable=True)],
    ))
    return version


def publish(db_session, version, **flags):
    service = CardVersionService(db_session)
    service.review(version.version_id, approved=True, **flags)
    return service.publish(version.version_id)


@pytest.fixture
def published(db_session, pending):
    return publish(db_session, pending, fees_verified=True, cashback_verified=True)


def test_contract_read_only(client, published, db_session):
    statements = []
    connection = db_session.connection()

    def record(conn, cursor, statement, *args):
        statements.append(statement.strip().split()[0])

    event.listen(connection, "before_cursor_execute", record)
    try:
        response = client.post(PATH, json=PROFILE)
    finally:
        event.remove(connection, "before_cursor_execute", record)
    assert response.status_code == 200, response.text
    assert not set(statements).intersection({"INSERT", "DELETE", "UPDATE"})
    data = response.json()
    assert data["estimate"]["net_benefit"] == "60.00"
    assert data["estimate"]["annual_spend"] == "6000.00"
    assert data["product"]["conditions"]["rewards"][0]["source"]["publisher"] == "Test"
    assert "private" not in response.text and "monthly_spending" not in response.text


@pytest.mark.parametrize("flags", [{}, {"fees_verified": True}, {"cashback_verified": True}])
def test_partial_review(client, db_session, pending, flags):
    publish(db_session, pending, **flags)
    estimate = client.post(PATH, json=PROFILE).json()["estimate"]
    assert estimate["net_benefit"] is None
    assert (estimate["cashback"] is not None) == flags.get("cashback_verified", False)
    assert (estimate["annual_costs"] is not None) == flags.get("fees_verified", False)


def test_financed(client, published):
    data = client.post(PATH, json=PROFILE | {"payment_mode": "financed"}).json()
    assert "financing_not_modeled" in data["estimate"]["warnings"]
    assert data["estimate"]["net_benefit"] is data["estimate"]["annual_costs"] is None
    assert data["product"]["conditions"]["fees"]


@pytest.mark.parametrize("path", [PATH, "/api/v1/recommendations"])
def test_invalid_profile_kept_private(client, path):
    response = client.post(path, json={"private-fixture-key": "private-fixture-value"})
    assert response.status_code == 422
    assert "private-fixture" not in response.text
    assert response.headers["Cache-Control"] == "no-store"


def test_unpublished(client, pending):
    response = client.post(PATH, json=PROFILE)
    assert response.status_code == 404
    assert response.headers["Cache-Control"] == "no-store"


@pytest.mark.parametrize("reason", ["expired", "inactive", "bank"])
def test_hidden(client, db_session, published, reason):
    if reason == "expired":
        published.effective_to = datetime(2000, 1, 1).date()
    elif reason == "bank":
        published.card.bank.is_active = False
    else:
        published.card.is_active = False
    db_session.flush()
    assert client.post(PATH, json=PROFILE).status_code == 404


def test_categories(client, published, db_session):
    category = FinancialProductService(db_session).create_category(SpendingCategoryCreate(name="Test"))
    row = dict(amount="15", category_id=category.category_id)
    profile = PROFILE | dict(monthly_spending=[row])
    assert client.post(PATH, json=profile).status_code == 200
    assert client.post(PATH, json=PROFILE | dict(monthly_spending=[row, row])).status_code == 422
    category.is_active = False
    db_session.flush()
    assert client.post(PATH, json=profile).status_code == 400


@pytest.mark.parametrize("changes", [
    {"card_id": 0}, {"currency": "USD"}, {"monthly_transactions": 0},
    {"monthly_spending": []}, {"fees_verified": True}, {"cashback": 100},
])
def test_invalid_profile(client, changes):
    assert client.post(PATH, json=PROFILE | changes).status_code == 422


def test_review_guard(db_session, pending):
    service = CardVersionService(db_session)
    with pytest.raises(ValueError, match="booleans"):
        service.review(pending.version_id, approved=True, fees_verified="false")
    with pytest.raises(ValueError, match="Rejected"):
        service.review(pending.version_id, approved=False, cashback_verified=True)


def test_evidence_cannot_conflict_with_existing_rules(db_session, pending):
    fee, = pending.fees
    rule = dict(source_id=fee.source_id, rule_type="other", description="Fixture",
                is_machine_evaluable=False)
    fields = dict(source_id=fee.source_id, fee_type="annual_membership", charge_method="fixed",
                  frequency="annual", no_waiver_verified=True)
    with pytest.raises(ValidationError):
        CardFeeCreate(**fields, source_locator=" ")
    with pytest.raises(ValidationError):
        CardFeeCreate(**fields, source_locator="Fixture p. 2", waivers=[rule])
    fee.source_locator = "Fixture p. 2"
    db_session.add(WaiverRule(fee_id=fee.fee_id, **rule))
    db_session.flush()
    with pytest.raises(IntegrityError), db_session.begin_nested():
        fee.no_waiver_verified = True
        db_session.flush()
