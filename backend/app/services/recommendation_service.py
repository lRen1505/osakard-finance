from collections import Counter
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from backend.app.repositories.catalog_repository import CatalogRepository
from backend.app.schemas.catalog import CatalogFilters
from backend.app.schemas.financial_product import CardRequirementResponse
from backend.app.schemas.recommendation import (
    Alternative, Preference, RecommendationRequest, RecommendationResponse,
)
from backend.app.schemas.simulation import AnnualResponse
from backend.app.services.simulation_service import SimulationService


def incompatibility(profile: RecommendationRequest,
                    requirements: list[CardRequirementResponse]) -> str | None:
    income_checked = False
    for rule in requirements:
        if rule.requirement_type == "minimum_income":
            if rule.currency != "PEN" or rule.minimum_income is None:
                return "unknown_income_requirement"
            if Decimal(profile.income_max) < rule.minimum_income:
                return "below_minimum_income"
            if Decimal(profile.income_min) < rule.minimum_income:
                return "uncertain_income"
            income_checked = True
        elif rule.requirement_type == "minimum_age":
            if profile.age is None or rule.minimum_age is None:
                return "unknown_age_compatibility"
            if profile.age < rule.minimum_age:
                return "below_minimum_age"
        elif rule.requirement_type != "credit_evaluation":
            return "manual_requirement"
    return None if income_checked else "unknown_income_requirement"


def matches(profile: RecommendationRequest, result: AnnualResponse) -> list[Preference]:
    available = {reward.reward_type for reward in result.product.conditions.rewards}
    if not result.estimate.cashback:
        available.discard("cashback")
    if result.product.membership == "free":
        available.add("no_membership")
    return [preference for preference in profile.preferences if preference in available]


def explain(result: AnnualResponse, preferences: list[Preference]) -> list[str]:
    estimate = result.estimate
    reasons = [
        "El límite inferior del rango de ingresos cumple el mínimo publicado.",
        f"Beneficio anual estimado de S/ {estimate.net_benefit:.2f} al descontar "
        f"S/ {estimate.annual_costs:.2f} de costos de S/ {estimate.cashback:.2f} de cashback.",
    ]
    if any(r.requirement_type == "minimum_age" for r in result.product.conditions.requirements):
        reasons.append("Se cumple la edad mínima publicada.")
    if estimate.waived:
        reasons.append("El gasto o la frecuencia declarada permite estimar una exoneración.")
    if preferences:
        reasons.append("Coincidencias con preferencias declaradas: " + ", ".join(preferences))
    return reasons


class RecommendationService:
    def __init__(self, db: Session):
        self.catalog = CatalogRepository(db)
        self.simulator = SimulationService(db)

    def recommend(self, profile: RecommendationRequest) -> RecommendationResponse:
        at = datetime.now(UTC)
        self.simulator.validate_categories(profile)
        if profile.payment_mode == "financed":
            return RecommendationResponse(
                as_of=at, status="abstained", alternatives=[], exclusions={},
                notices=["financing_not_modeled", "compare_published_rates_and_fees"],
            )

        exclusions = Counter()
        candidates = []
        for version in self.catalog.find(at, CatalogFilters()):
            result = self.simulator.estimate_version(profile, version, at)
            item = result.product
            reason = incompatibility(profile, item.conditions.requirements)
            if not reason and "review_freshness" in item.warnings:
                reason = "review_freshness"
            if not reason and item.validity != "within_known_dates":
                reason = "incomplete_effective_dates"
            net = result.estimate.net_benefit
            costs = result.estimate.annual_costs
            if reason:
                exclusions[reason] += 1
            elif net is None or costs is None:
                exclusions["incomplete_estimate"] += 1
            elif net < 0:
                exclusions["negative_estimate"] += 1
            else:
                preferences = matches(profile, result)
                key = (-net, -len(preferences), costs, item.card.card_id)
                candidates.append((key, result, preferences))

        alternatives = [
            Alternative(rank=rank, simulation=result, matched_preferences=preferences,
                        reasons=explain(result, preferences))
            for rank, (_, result, preferences) in enumerate(sorted(candidates, key=lambda c: c[0])[:3], 1)
        ]
        notices = ["bank_review_required", "benefit_presence_only_no_points_valuation"]
        if not alternatives:
            notices.append("no_eligible_options" if exclusions else "no_visible_publications")
        return RecommendationResponse(
            as_of=at, status="ranked" if alternatives else "abstained",
            alternatives=alternatives, exclusions=dict(exclusions), notices=notices,
        )
