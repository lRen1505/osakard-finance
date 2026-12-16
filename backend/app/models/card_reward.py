from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    ForeignKey,
    Identity,
    Index,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.database import Base

if TYPE_CHECKING:
    from backend.app.models.card_version import CardVersion
    from backend.app.models.data_source import DataSource
    from backend.app.models.spending_category import SpendingCategory


class CardReward(Base):
    __tablename__ = "card_rewards"
    __table_args__ = (
        CheckConstraint(
            "reward_type IN ('cashback', 'points', 'miles', 'discount', 'other')",
            name="ck_card_rewards_type",
        ),
        CheckConstraint(
            "NOT is_machine_evaluable OR (reward_rate IS NOT NULL AND "
            "length(trim(coalesce(reward_unit, ''))) > 0 AND (maximum_reward IS NULL "
            "OR length(trim(coalesce(cap_period, ''))) > 0))",
            name="ck_card_rewards_evaluable",
        ),
        CheckConstraint(
            "reward_rate >= 0",
            name="ck_card_rewards_reward_rate",
        ),
        CheckConstraint(
            "maximum_reward >= 0",
            name="ck_card_rewards_maximum_reward",
        ),
        CheckConstraint(
            "length(trim(category_scope)) > 0",
            name="ck_card_rewards_category_scope",
        ),
        Index("ix_card_rewards_version_id_reward_type", "version_id", "reward_type"),
        Index("ix_card_rewards_source_id", "source_id"),
    )

    reward_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), Identity(), primary_key=True
    )
    version_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("card_versions.version_id"))
    source_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("data_sources.source_id"))
    reward_type: Mapped[str] = mapped_column(String(30))
    reward_rate: Mapped[Decimal | None] = mapped_column(Numeric(12, 6))
    reward_unit: Mapped[str | None] = mapped_column(String(30))
    maximum_reward: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    cap_period: Mapped[str | None] = mapped_column(String(30))
    category_scope: Mapped[str] = mapped_column(String(30))
    conditions: Mapped[str | None] = mapped_column(Text)
    exclusions: Mapped[str | None] = mapped_column(Text)
    is_machine_evaluable: Mapped[bool] = mapped_column(Boolean)
    source_locator: Mapped[str | None] = mapped_column(Text)

    version: Mapped["CardVersion"] = relationship(
        back_populates="rewards"
    )
    source: Mapped["DataSource"] = relationship(
        back_populates="rewards"
    )
    categories: Mapped[list["SpendingCategory"]] = relationship(
        back_populates="rewards", secondary="reward_categories",
        order_by="SpendingCategory.category_id",
    )
