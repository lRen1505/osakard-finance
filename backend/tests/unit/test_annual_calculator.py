from decimal import Decimal

import pytest
from pydantic import ValidationError

from backend.app.schemas.financial_product import FinancialConditionsResponse
from backend.app.schemas.simulation import AnnualRequest
from backend.app.services.annual_calculator import calculate

pytestmark = pytest.mark.unit
TIME = "2025-01-01T00:00:00Z"
SOURCE = dict(source_id=1, publisher="Fixture", source_type="product_document", title=None,
              retrieved_at=TIME, source_url="https://example.invalid", published_date=None)
REF = dict(source=SOURCE, source_id=1)
FEE = dict(**REF, fee_id=1, fee_type="annual_membership", frequency="annual",
           charge_method="fixed", amount="0.00", currency="PEN", waivers=[])
REWARD = dict(**REF, reward_id=1, reward_type="cashback", reward_rate="1",
              reward_unit="percentage", category_scope="all", categories=[],
              cap_period="unlimited", is_machine_evaluable=True)
RULE = dict(**REF, waiver_id=1, rule_type="minimum_monthly_spend", currency="PEN",
            minimum_amount="500", is_machine_evaluable=True, description="Test")
CATEGORY = dict(category_id=1, name="Fixture", is_active=True)


def simulate(*, fees=(FEE,), rewards=(REWARD,), amount="500", spending=None,
             transactions=None, verified=True):
    data = FinancialConditionsResponse(
        **REF, version_id=1, version_number=1, card_id=1, observed_at=TIME,
        published_at=TIME, validation_status="published", effective_from=None,
        effective_to=None, fees=fees, rewards=rewards, rates=[], requirements=[],
    )
    profile = AnnualRequest(card_id=1, payment_mode="full", currency="PEN",
                            monthly_spending=spending or [{"amount": amount}],
                            monthly_transactions=transactions)
    return calculate(profile, data, fees_verified=verified, cashback_verified=verified)


def test_ca04():
    result = simulate()
    assert result.annual_spend == 6000
    assert result.cashback == result.net_benefit == Decimal("60.00")
    assert result.annual_costs == 0


@pytest.mark.parametrize("period,cap,expected", [
    ("monthly", "3.01", "36.12"), ("annual", "40", "40"), ("annual", "0", "0"),
    ("monthly", "5", "60"), ("annual", "100", "60"),
])
def test_caps(period, cap, expected):
    result = simulate(rewards=[REWARD | dict(cap_period=period, maximum_reward=cap)])
    assert result.cashback == Decimal(expected)


def test_round_only_after_annualization():
    assert simulate(amount="0.05").cashback == Decimal("0.01")
    assert simulate(amount="0.01").cashback == Decimal("0.00")
    assert simulate(amount="0.25", rewards=[REWARD | {"reward_rate": "0.5"}]).cashback == Decimal("0.02")


@pytest.mark.parametrize("change", [
    {"conditions": "manual"}, {"exclusions": "manual"}, {"reward_unit": "points"},
    {"cap_period": None}, {"cap_period": "monthly"}, {"reward_rate": "101"},
    {"is_machine_evaluable": False}, {"category_scope": "specific"},
])
def test_ambiguous_reward(change):
    result = simulate(rewards=[REWARD | change])
    assert result.cashback is result.net_benefit is None


def test_disjoint_categories_and_exclusions():
    included = REWARD | dict(category_scope="specific", categories=[CATEGORY])
    excluded = REWARD | dict(category_scope="excluded", categories=[CATEGORY], reward_rate="2")
    spending = [dict(category_id=1, amount="100"), dict(category_id=2, amount="50")]
    assert simulate(rewards=[included, excluded], spending=spending).cashback == 24
    assert simulate(rewards=[included, REWARD], spending=spending).net_benefit is None
    assert simulate(rewards=[included]).cashback is None


@pytest.mark.parametrize("change", [
    {"currency": "USD"}, {"amount": None}, {"frequency": "monthly"},
    {"percentage_rate": 1}, {"conditions": "manual"}, {"charge_method": "variable"},
])
def test_unsupported_fee(change):
    result = simulate(fees=[FEE | change])
    assert result.membership is result.annual_costs is result.net_benefit is None


def test_costs_and_negative_net():
    confirmed = FEE | dict(no_waiver_verified=True, source_locator="Fixture, section 2")
    insurance = confirmed | dict(fee_type="insurance", frequency="monthly", amount="1.50")
    result = simulate(fees=[confirmed | {"amount": "80"}, insurance])
    assert result.other_costs == 18 and result.net_benefit == -38
    assert simulate(fees=[FEE, insurance | {"amount": None}]).net_benefit is None


@pytest.mark.parametrize("rule,transactions,waived", [
    (RULE, None, True), (RULE | {"minimum_amount": "500.01"}, None, False),
    (RULE | dict(rule_type="minimum_annual_spend", minimum_amount="6000"), None, True),
    (RULE | dict(is_machine_evaluable=False), None, None),
    (RULE | dict(currency="USD"), None, None),
    (RULE | dict(rule_type="minimum_transactions", minimum_amount=None,
                 minimum_transactions=12, evaluation_period="annual"), 1, True),
    (RULE | dict(rule_type="minimum_transactions", minimum_amount=None,
                 minimum_transactions=2, evaluation_period="monthly"), None, None),
])
def test_waiver(rule, transactions, waived):
    result = simulate(fees=[FEE | dict(waivers=[rule], amount="50")], transactions=transactions)
    assert result.waived is waived
    assert result.membership == {True: 0, False: 50, None: None}[waived]


def test_missing_is_not_zero():
    assert simulate(fees=[]).net_benefit is None
    assert simulate(fees=[FEE, FEE]).membership is None
    assert simulate(fees=[FEE | dict(waivers=[RULE, RULE])]).membership is None
    assert simulate(verified=False).net_benefit is None
    assert simulate(rewards=[], verified=False).cashback is None
    assert simulate(rewards=[], verified=True).cashback == 0


@pytest.mark.parametrize("amount", [True, 1.5, "-1", "NaN", "0.001", "1e3", "9999999999999"])
def test_invalid_money(amount):
    with pytest.raises(ValidationError):
        simulate(amount=amount)
