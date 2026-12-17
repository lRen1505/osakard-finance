from datetime import UTC, datetime

from sqlalchemy.orm import Session

from backend.app.repositories.financial_product_repository import FinancialProductRepository
from backend.app.schemas.simulation import AnnualRequest, AnnualResponse
from backend.app.services.annual_calculator import calculate
from backend.app.services.catalog_service import describe


class InvalidCategory(ValueError):
    pass


class SimulationService:
    def __init__(self, db: Session):
        self.repository = FinancialProductRepository(db)

    def annual(self, profile: AnnualRequest) -> AnnualResponse | None:
        at = datetime.now(UTC)
        version = self.repository.current(profile.card_id, at)
        if version is None:
            return None
        ids = {s.category_id for s in profile.monthly_spending if s.category_id is not None}
        if ids and len(self.repository.active_categories(ids)) != len(ids):
            raise InvalidCategory("Unknown or inactive spending category")
        product = describe(version, at)
        flags = dict(fees_verified=version.fees_verified, cashback_verified=version.cashback_verified)
        estimate = calculate(profile, product.conditions, **flags)
        if estimate.waived and "waivers_not_applied" in product.warnings:
            product.warnings.remove("waivers_not_applied")
        assumptions = [
            "Twelve identical monthly profiles of eligible domestic purchases in PEN.",
            "Current published terms held constant, not guaranteed for the next year.",
            "No currency conversion or monetary valuation of points or miles.",
            "Final annual cashback rounded half up to cents.",
        ]
        if profile.payment_mode == "full":
            assumptions.append("Full monthly payment without financing or late fees.")
        return AnnualResponse(product=product, assumptions=assumptions, estimate=estimate, **flags)
