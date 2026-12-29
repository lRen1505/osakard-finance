from datetime import UTC, datetime

from sqlalchemy.orm import Session

from backend.app.models import (
    CardFee, CardRequirement, CardReward, CardVersion, InterestRate,
    SpendingCategory, WaiverRule,
)
from backend.app.repositories.card_version_repository import CardVersionRepository
from backend.app.repositories.financial_product_repository import FinancialProductRepository
from backend.app.schemas.financial_product import FinancialConditionsCreate, SpendingCategoryCreate


class FinancialProductService:
    """Internal writes leave the outer transaction to the caller."""

    def __init__(self, db: Session):
        self.db = db
        self.repository = FinancialProductRepository(db)
        self.versions = CardVersionRepository(db)

    def current(self, card_id: int) -> CardVersion | None:
        return self.repository.current(card_id, datetime.now(UTC))

    def active_categories(self) -> list[SpendingCategory]:
        return self.repository.active_categories()

    def create_category(self, data: SpendingCategoryCreate) -> SpendingCategory:
        return self.repository.add_category(SpendingCategory(**data.model_dump(), is_active=True))

    def record_conditions(self, version_id: int, data: FinancialConditionsCreate) -> None:
        """Attach a single snapshot. Corrections require a new version."""
        if not any((data.rates, data.fees, data.rewards, data.requirements)):
            raise ValueError("At least one financial condition is required")
        with self.db.begin_nested():
            version = self.versions.lock_version(version_id)
            if version is None or version.validation_status != "pending":
                raise ValueError("Only pending versions accept conditions")
            if any((version.rates, version.fees, version.rewards, version.requirements)):
                raise ValueError("Conditions already recorded")

            ids = {key for reward in data.rewards for key in reward.category_ids}
            categories = {
                row.category_id: row for row in self.repository.active_categories(ids)
            } if ids else {}
            if ids != categories.keys():
                raise ValueError("Unknown or inactive category")

            version.rates = [InterestRate(**rate.model_dump()) for rate in data.rates]
            version.requirements = [
                CardRequirement(**item.model_dump()) for item in data.requirements
            ]
            version.fees = [
                CardFee(
                    **fee.model_dump(exclude={"waivers"}, exclude_defaults=True),
                    waivers=[WaiverRule(**rule.model_dump()) for rule in fee.waivers],
                )
                for fee in data.fees
            ]
            version.rewards = [
                CardReward(
                    **reward.model_dump(exclude={"category_ids"}),
                    categories=[categories[key] for key in reward.category_ids],
                )
                for reward in data.rewards
            ]
            self.db.flush()
