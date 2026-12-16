from datetime import datetime

from sqlalchemy import and_
from sqlalchemy.orm import Session, contains_eager

from backend.app.models import Bank, CardFee, CardReward, CardVersion, CreditCard
from backend.app.repositories.financial_product_repository import FinancialProductRepository
from backend.app.schemas.catalog import CatalogFilters


class CatalogRepository:
    def __init__(self, db: Session):
        self.db = db

    def find(self, at: datetime, filters: CatalogFilters,
             ids: list[int] | None = None) -> list[CardVersion]:
        query = FinancialProductRepository.conditions_query(at).options(
            contains_eager(CardVersion.card).contains_eager(CreditCard.bank)
        )
        if ids is not None:
            query = query.where(CardVersion.card_id.in_(ids))
        if filters.q:
            query = query.where(CreditCard.name.icontains(filters.q, autoescape=True))
        if filters.bank_id:
            query = query.where(Bank.bank_id == filters.bank_id)
        if filters.reward_type:
            query = query.where(CardVersion.rewards.any(CardReward.reward_type == filters.reward_type))
        if filters.fee_type:
            conditions = [CardFee.fee_type == filters.fee_type]
            if filters.currency:
                conditions.append(CardFee.currency == filters.currency)
            if filters.max_amount is not None:
                conditions.extend([
                    CardFee.amount <= filters.max_amount,
                    CardFee.charge_method == "fixed",
                    CardFee.percentage_rate.is_(None),
                ])
            query = query.where(CardVersion.fees.any(and_(*conditions)))
        query = query.order_by(Bank.name, CreditCard.name, CreditCard.card_id)
        return list(self.db.scalars(query))
