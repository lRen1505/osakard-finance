from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import event

from backend.app.models import Bank, CardVersion, CreditCard, DataSource
from backend.app.schemas.financial_product import FinancialConditionsCreate
from backend.app.services.card_version_service import CardVersionService
from backend.app.services.financial_product_service import FinancialProductService

pytestmark = pytest.mark.integration
PATH = "/api/v1/recommendations"
PROFILE = dict(income_min="1234.56", income_max="2345.67", payment_mode="full",
               currency="PEN", monthly_spending=[{"amount": "500"}])


@pytest.fixture
def create(db_session):
    bank = Bank(bank_id=1, name="Example", slug="example")
    service = CardVersionService(db_session)

    def add(key, rate="1", fee="0", points=False, verified=True, pending=False, minimum="1000",
            no_waiver=True, currency="PEN", waivers=()):
        now = datetime.now(UTC)
        today = now.astimezone(ZoneInfo("America/Lima")).date()
        source = DataSource(source_type="product_document", publisher="Example",
                            source_url=f"https://example.invalid/{key}", retrieved_at=now,
                            notes="private")
        card = CreditCard(card_id=key, bank=bank, name=f"Example {key}", slug=f"e{key}")
        version = CardVersion(card=card, source=source, observed_at=now, version_number=1,
                              validation_status="pending", effective_from=today,
                              effective_to=today + timedelta(days=365))
        db_session.add(version)
        db_session.flush()
        sid = source.source_id
        rewards = [dict(source_id=sid, reward_type="cashback", reward_rate=rate,
                        reward_unit="percentage", category_scope="all", cap_period="unlimited",
                        is_machine_evaluable=True)]
        if points:
            rewards.append(dict(source_id=sid, reward_type="points", category_scope="all"))
        FinancialProductService(db_session).record_conditions(version.version_id, FinancialConditionsCreate(
            fees=[dict(source_id=sid, fee_type="annual_membership", frequency="annual",
                       amount=fee, currency=currency, charge_method="fixed",
                       source_locator="Fixture, section 2", no_waiver_verified=no_waiver,
                       waivers=[dict(source_id=sid, **rule) for rule in waivers])],
            rewards=rewards,
            requirements=[dict(source_id=sid, requirement_type="minimum_income",
                               minimum_income=minimum, currency="PEN", description="Test")],
        ))
        if not pending:
            service.review(version.version_id, approved=True, fees_verified=verified,
                           cashback_verified=verified)
            service.publish(version.version_id)
        return version

    return add


def ids(data):
    return [a["simulation"]["product"]["card"]["card_id"] for a in data["alternatives"]]


def test_top_three_and_preference_ties(client, create):
    create(5, points=True)
    create(4, rate="2")
    create(2)
    create(1)
    create(3, rate="2", fee="60")
    first = client.post(PATH, json=PROFILE).json()
    assert ids(first) == [4, 1, 2]
    data = client.post(PATH, json=PROFILE | {"preferences": ["points"]}).json()
    assert data["status"] == "ranked" and ids(data) == [4, 5, 1]
    assert [a["rank"] for a in data["alternatives"]] == [1, 2, 3]
    assert data["alternatives"][1]["matched_preferences"] == ["points"]
    assert data["alternatives"][1]["simulation"]["estimate"]["net_benefit"] == "60.00"
    assert all(a["reasons"] for a in data["alternatives"])
    assert "no garantiza" in data["disclaimer"]


def test_scenario_matches_simulator_and_is_private(client, db_session, create):
    create(1)
    statements = []
    connection = db_session.connection()

    def capture(conn, cursor, statement, *args):
        statements.append(statement.strip().split()[0])

    event.listen(connection, "before_cursor_execute", capture)
    try:
        response = client.post(PATH, json=PROFILE)
    finally:
        event.remove(connection, "before_cursor_execute", capture)
    assert response.status_code == 200 and response.headers["Cache-Control"] == "no-store"
    assert not {"INSERT", "UPDATE", "DELETE"}.intersection(statements)
    assert not any(value in response.text for value in ("private", "1234.56", "2345.67", "income_min"))
    result = response.json()["alternatives"][0]["simulation"]
    assert result["product"]["conditions"]["requirements"][0]["source"]["publisher"] == "Example"
    standalone = client.post("/api/v1/simulations/annual", json=dict(
        card_id=1, currency="PEN", payment_mode="full", monthly_spending=PROFILE["monthly_spending"],
    ))
    assert standalone.json() == result


@pytest.mark.parametrize("field,reason", [
    ("expired", "no_visible_publications"), ("pending", "no_visible_publications"),
    ("inactive", "no_visible_publications"), ("unverified", "incomplete_estimate"),
    ("old", "review_freshness"), ("undated", "incomplete_effective_dates"),
])
def test_abstention_for_missing_evidence(client, create, db_session, field, reason):
    row = create(1, pending=field == "pending", verified=field != "unverified")
    if field == "expired":
        row.effective_from = None
        row.effective_to = datetime(2000, 1, 1).date()
    if field == "old":
        row.source.retrieved_at = datetime.now(UTC) - timedelta(days=91)
    if field == "inactive":
        row.card.bank.is_active = False
    if field == "undated":
        row.effective_to = None
    db_session.flush()
    result = client.post(PATH, json=PROFILE).json()
    assert result["status"] == "abstained" and not result["alternatives"]
    assert reason in result["notices"] or result["exclusions"] == {reason: 1}


def test_partial_selection(client, create):
    create(1, minimum="1500")
    create(2, fee="70")
    create(3, minimum="2500")
    create(4)
    data = client.post(PATH, json=PROFILE).json()
    assert ids(data) == [4]
    assert data["exclusions"] == {
        "uncertain_income": 1, "negative_estimate": 1, "below_minimum_income": 1,
    }


def test_financing(client, create):
    create(1)
    result = client.post(PATH, json=PROFILE | {"payment_mode": "financed"}).json()
    assert result["status"] == "abstained" and not result["alternatives"]
    assert "financing_not_modeled" in result["notices"]


def test_bad_category_or_profile(client):
    spending = [{"amount": "1", "category_id": 999}]
    assert client.post(PATH, json=PROFILE | {"monthly_spending": spending}).status_code == 400
    assert client.post(PATH, json=PROFILE | {"income_min": "3000"}).status_code == 422
    assert client.post(PATH, json=PROFILE | {"monthly_spending": spending * 2}).status_code == 422


@pytest.mark.parametrize("fee,currency,confirmed,threshold,rate,waived,cost,net", [
    ("75", "PEN", False, None, "2", None, None, None),
    ("0", "PEN", False, None, "2", False, "0.00", "120.00"),
    ("75", "PEN", True, None, "2", False, "75.00", "45.00"),
    ("75", "PEN", False, "manual", "2", None, None, None),
    ("75", "USD", True, None, "2", None, None, None),
    ("75", "PEN", False, None, "0", None, None, None),
    ("75", "PEN", False, "500", "2", True, "0.00", "120.00"),
    ("75", "PEN", False, "501", "2", False, "75.00", "45.00"),
])
def test_membership_evidence_in_simulation_and_ranking(
    client, create, fee, currency, confirmed, threshold, rate, waived, cost, net
):
    rules = []
    if threshold == "manual":
        rules.append(dict(rule_type="other", description="Manual fixture"))
    elif threshold:
        rules.append(dict(rule_type="minimum_monthly_spend", currency="PEN", minimum_amount=threshold,
                          is_machine_evaluable=True, description="Fixture"))
    create(1, fee=fee, currency=currency, no_waiver=confirmed, waivers=rules, rate=rate)
    response = client.post("/api/v1/simulations/annual", json=dict(
        card_id=1, currency="PEN", payment_mode="full", monthly_spending=PROFILE["monthly_spending"]))
    assert response.status_code == 200
    data = response.json()
    base = data["product"]["conditions"]["fees"][0]
    assert (base["amount"], base["currency"], base["no_waiver_verified"]) == (fee + ".00", currency, confirmed)
    estimate = data["estimate"]
    assert (estimate["waived"], estimate["membership"], estimate["net_benefit"]) == (waived, cost, net)
    ranking = client.post(PATH, json=PROFILE).json()
    if net is None:
        assert ranking["exclusions"] == {"incomplete_estimate": 1} and not ids(ranking)
    else:
        assert ids(ranking) == [1]
