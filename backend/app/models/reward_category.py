from sqlalchemy import (
    BigInteger,
    ForeignKey,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db.database import Base


class RewardCategory(Base):
    __tablename__ = "reward_categories"
    __table_args__ = (
        Index("ix_reward_categories_category_id", "category_id"),
    )

    reward_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("card_rewards.reward_id"), primary_key=True
    )
    category_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("spending_categories.category_id"), primary_key=True
    )
