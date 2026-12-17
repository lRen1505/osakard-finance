from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from backend.app.schemas.financial_product import CardRequirementResponse
from backend.app.schemas.recommendation import RecommendationRequest
from backend.app.services.recommendation_service import incompatibility

pytestmark = pytest.mark.unit
PROFILE = dict(income_min="1000", income_max="2000", age=25, currency="PEN",
               payment_mode="full", monthly_spending=[{"amount": "500"}])


def rule(kind="minimum_income", **fields):
    return CardRequirementResponse(
        requirement_id=1, requirement_type=kind, description="Fixture", source_id=1,
        source=dict(source_id=1, publisher="Test", source_type="product_document",
                    title=None, source_url="https://example.invalid", published_date=None,
                    retrieved_at=datetime.now(UTC)), **fields,
    )


@pytest.mark.parametrize("minimum,expected", [
    ("1000", None), ("1000.01", "uncertain_income"), ("2000", "uncertain_income"),
    ("2000.01", "below_minimum_income"), (None, "unknown_income_requirement"),
])
def test_range_must_clear_threshold(minimum, expected):
    assert incompatibility(RecommendationRequest(**PROFILE), [
        rule(minimum_income=minimum, currency="PEN")
    ]) == expected


@pytest.mark.parametrize("age,expected", [
    (None, "unknown_age_compatibility"), (24, "below_minimum_age"), (25, None),
])
def test_age_requirement(age, expected):
    profile = RecommendationRequest(**(PROFILE | {"age": age}))
    assert incompatibility(profile, [
        rule(currency="PEN", minimum_income=1000), rule("minimum_age", minimum_age=25),
    ]) == expected


@pytest.mark.parametrize("kind", ["other", "documentation", "employment"])
def test_manual_checks_are_not_assumed(kind):
    assert incompatibility(RecommendationRequest(**PROFILE), [rule(kind)]) == "manual_requirement"


def test_unknown_or_foreign_income():
    profile = RecommendationRequest(**PROFILE)
    for requirements in ([], [rule("credit_evaluation")], [rule(minimum_income=10, currency="USD")]):
        assert incompatibility(profile, requirements) == "unknown_income_requirement"


@pytest.mark.parametrize("override", [
    {"income_min": "2001"}, {"income_max": "1e5"}, {"income_min": "0.999"},
    {"income_min": -1}, {"age": True}, {"age": 121}, {"preferences": ["miles", "miles"]},
    {"preferences": ["invalid"]}, {"card_id": 1}, {"fees_verified": True},
])
def test_validate_profile(override):
    with pytest.raises(ValidationError):
        RecommendationRequest(**(PROFILE | override))
