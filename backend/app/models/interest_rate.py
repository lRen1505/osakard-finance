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
    from backend.app.models.card_version import CardVersion
    from backend.app.models.data_source import DataSource


class InterestRate(Base):
    __tablename__ = "interest_rates"
    __table_args__ = (
        CheckConstraint(
            "min_rate <= max_rate",
            name="ck_interest_rates_range",
        ),
        CheckConstraint(
            "length(trim(rate_type)) > 0",
            name="ck_interest_rates_rate_type",
        ),
        CheckConstraint(
            "length(trim(transaction_type)) > 0",
            name="ck_interest_rates_transaction_type",
        ),
        CheckConstraint(
            "currency IN ('PEN', 'USD')",
            name="ck_interest_rates_currency",
        ),
        CheckConstraint(
            "min_rate >= 0",
            name="ck_interest_rates_min_rate",
        ),
        CheckConstraint(
            "max_rate >= 0",
            name="ck_interest_rates_max_rate",
        ),
        Index("ix_interest_rates_version_id_rate_type", "version_id", "rate_type"),
        Index("ix_interest_rates_source_id", "source_id"),
    )

    rate_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), Identity(), primary_key=True
    )
    version_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("card_versions.version_id"))
    source_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("data_sources.source_id"))
    rate_type: Mapped[str] = mapped_column(String(20))
    transaction_type: Mapped[str] = mapped_column(String(50))
    currency: Mapped[str] = mapped_column(CHAR(3))
    min_rate: Mapped[Decimal | None] = mapped_column(Numeric(9, 4))
    max_rate: Mapped[Decimal | None] = mapped_column(Numeric(9, 4))
    is_referential: Mapped[bool] = mapped_column(Boolean)
    conditions: Mapped[str | None] = mapped_column(Text)
    source_locator: Mapped[str | None] = mapped_column(Text)

    version: Mapped["CardVersion"] = relationship(
        back_populates="rates"
    )
    source: Mapped["DataSource"] = relationship(
        back_populates="rates"
    )
