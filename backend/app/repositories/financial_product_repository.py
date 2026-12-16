from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from backend.app.models import (
    CardFee, CardRequirement, CardReward, CardVersion, InterestRate,
    SpendingCategory, WaiverRule,
)
from backend.app.repositories.card_version_repository import visible_versions


class FinancialProductRepository:
    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def conditions_query(at: datetime):
        # Load collections separately to avoid multiplying fees, rates and rewards.
        return (
            visible_versions(at)
            .options(
                joinedload(CardVersion.source),
                selectinload(CardVersion.rates).joinedload(InterestRate.source),
                selectinload(CardVersion.fees).joinedload(CardFee.source),
                selectinload(CardVersion.fees)
                .selectinload(CardFee.waivers)
                .joinedload(WaiverRule.source),
                selectinload(CardVersion.rewards).joinedload(CardReward.source),
                selectinload(CardVersion.rewards).selectinload(CardReward.categories),
                selectinload(CardVersion.requirements).joinedload(CardRequirement.source),
            )
            .execution_options(populate_existing=True)
        )

    def current(self, card_id: int, at: datetime) -> CardVersion | None:
        statement = self.conditions_query(at).where(CardVersion.card_id == card_id)
        return self.db.scalars(statement).one_or_none()

    def active_categories(self, ids: set[int] | None = None) -> list[SpendingCategory]:
        statement = select(SpendingCategory).where(SpendingCategory.is_active.is_(True))
        if ids is not None:
            statement = statement.where(SpendingCategory.category_id.in_(ids))
        return list(self.db.scalars(statement.order_by(SpendingCategory.name)))

    def add_category(self, category: SpendingCategory) -> SpendingCategory:
        self.db.add(category)
        self.db.flush()
        return category
