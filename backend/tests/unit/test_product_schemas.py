import pytest
from pydantic import ValidationError

from backend.app.schemas.financial_product import FinancialConditionsCreate

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("fields", [
    {"min_rate": -1}, {"min_rate": 2, "max_rate": 1},
    {"max_rate": "1.12345"}, {"currency": "INVALID"}, {"source_id": 0},
])
def test_invalid_rate(fields):
    rate = dict(source_id=1, rate_type="TEA", transaction_type="test",
                currency="PEN", is_referential=True)
    with pytest.raises(ValidationError):
        FinancialConditionsCreate(rates=[rate | fields])


@pytest.mark.parametrize("fields", [
    {"category_ids": [1, 1]}, {"category_ids": [0]},
    {"is_machine_evaluable": True},
    {"is_machine_evaluable": True, "reward_rate": 1, "reward_unit": "points",
     "maximum_reward": 1},
])
def test_invalid_reward(fields):
    reward = dict(source_id=1, reward_type="points", category_scope="specific")
    with pytest.raises(ValidationError):
        FinancialConditionsCreate(rewards=[reward | fields])


def test_waiver_without_currency_requires_manual_review():
    rule = dict(source_id=1, rule_type="minimum_monthly_spend",
                minimum_amount=1, description="Fixture")
    fee = dict(source_id=1, fee_type="annual_membership", frequency="annual",
               charge_method="fixed", waivers=[rule])
    assert not FinancialConditionsCreate(fees=[fee]).fees[0].waivers[0].is_machine_evaluable
    rule["is_machine_evaluable"] = True
    with pytest.raises(ValidationError):
        FinancialConditionsCreate(fees=[fee])


@pytest.mark.parametrize("fields", [{"minimum_age": -1}, {"minimum_income": -1}])
def test_invalid_requirement(fields):
    item = dict(source_id=1, requirement_type="other", description="Fixture")
    with pytest.raises(ValidationError):
        FinancialConditionsCreate(requirements=[item | fields])
