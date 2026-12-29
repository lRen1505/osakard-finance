from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    Boolean,
    false,
    UniqueConstraint,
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

from backend.app.db.base import Base

if TYPE_CHECKING:
    from backend.app.models.card_version import CardVersion
    from backend.app.models.data_source import DataSource
    from backend.app.models.waiver_rule import WaiverRule


class CardFee(Base):
    __tablename__ = "card_fees"
    __table_args__ = (
        CheckConstraint(
            "fee_type IN ('annual_membership', 'insurance', 'cash_advance_fee', "
            "'foreign_transaction_fee', 'other')",
            name="ck_card_fees_type",
        ),
        CheckConstraint(
            "amount >= 0",
            name="ck_card_fees_amount",
        ),
        CheckConstraint(
            "percentage_rate >= 0",
            name="ck_card_fees_percentage_rate",
        ),
        CheckConstraint(
            "currency IN ('PEN', 'USD')",
            name="ck_card_fees_currency",
        ),
        CheckConstraint(
            "length(trim(frequency)) > 0",
            name="ck_card_fees_frequency",
        ),
        CheckConstraint(
            "length(trim(charge_method)) > 0",
            name="ck_card_fees_charge_method",
        ),
        CheckConstraint(
            "maximum_amount >= 0",
            name="ck_card_fees_maximum_amount",
        ),
        UniqueConstraint("fee_id", "no_waiver_verified", name="uq_fee_waiver_evidence"),
        CheckConstraint(
            "NOT no_waiver_verified OR length(trim(coalesce(source_locator, ''))) > 0",
            name="ck_fee_no_waiver_locator",
        ),
        Index("ix_card_fees_version_id_fee_type", "version_id", "fee_type"),
        Index("ix_card_fees_source_id", "source_id"),
    )

    fee_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), Identity(), primary_key=True
    )
    version_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("card_versions.version_id"))
    source_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("data_sources.source_id"))
    fee_type: Mapped[str] = mapped_column(String(50))
    amount: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    percentage_rate: Mapped[Decimal | None] = mapped_column(Numeric(9, 4))
    currency: Mapped[str | None] = mapped_column(CHAR(3))
    frequency: Mapped[str] = mapped_column(String(30))
    charge_method: Mapped[str] = mapped_column(String(30))
    calculation_basis: Mapped[str | None] = mapped_column(Text)
    maximum_amount: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    conditions: Mapped[str | None] = mapped_column(Text)
    source_locator: Mapped[str | None] = mapped_column(Text)

    no_waiver_verified: Mapped[bool] = mapped_column(Boolean, server_default=false())

    version: Mapped["CardVersion"] = relationship(
        back_populates="fees"
    )
    source: Mapped["DataSource"] = relationship(
        back_populates="fees"
    )
    waivers: Mapped[list["WaiverRule"]] = relationship(
        foreign_keys="WaiverRule.fee_id", back_populates="fee", passive_deletes="all", order_by="WaiverRule.waiver_id"
    )
