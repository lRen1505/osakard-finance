from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    Boolean,
    CHAR,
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
    from backend.app.models.card_fee import CardFee
    from backend.app.models.data_source import DataSource


class WaiverRule(Base):
    __tablename__ = "waiver_rules"
    __table_args__ = (
        CheckConstraint(
            "rule_type IN ('minimum_monthly_spend', 'minimum_annual_spend', "
            "'minimum_transactions', 'recurring_monthly_purchase', 'other')",
            name="ck_waiver_rules_type",
        ),
        CheckConstraint(
            "NOT is_machine_evaluable OR (rule_type IN ('minimum_monthly_spend', "
            "'minimum_annual_spend') AND minimum_amount IS NOT NULL AND currency IS "
            "NOT NULL) OR (rule_type IN ('minimum_transactions', "
            "'recurring_monthly_purchase') AND minimum_transactions IS NOT NULL AND "
            "length(trim(coalesce(evaluation_period, ''))) > 0)",
            name="ck_waiver_rules_evaluable",
        ),
        CheckConstraint(
            "minimum_amount >= 0",
            name="ck_waiver_rules_minimum_amount",
        ),
        CheckConstraint(
            "minimum_transactions >= 0",
            name="ck_waiver_rules_minimum_transactions",
        ),
        CheckConstraint(
            "currency IN ('PEN', 'USD')",
            name="ck_waiver_rules_currency",
        ),
        CheckConstraint(
            "length(trim(description)) > 0",
            name="ck_waiver_rules_description",
        ),
        Index("ix_waiver_rules_fee_id", "fee_id"),
        Index("ix_waiver_rules_source_id", "source_id"),
    )

    waiver_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), Identity(), primary_key=True
    )
    fee_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("card_fees.fee_id"))
    source_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("data_sources.source_id"))
    rule_type: Mapped[str] = mapped_column(String(50))
    minimum_amount: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    minimum_transactions: Mapped[int | None] = mapped_column(Integer)
    evaluation_period: Mapped[str | None] = mapped_column(String(30))
    currency: Mapped[str | None] = mapped_column(CHAR(3))
    description: Mapped[str] = mapped_column(Text)
    is_machine_evaluable: Mapped[bool] = mapped_column(Boolean)

    fee: Mapped["CardFee"] = relationship(
        back_populates="waivers"
    )
    source: Mapped["DataSource"] = relationship(
        back_populates="waivers"
    )
