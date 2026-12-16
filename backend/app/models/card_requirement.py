from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    CHAR,
    CheckConstraint,
    ForeignKey,
    Identity,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.database import Base

if TYPE_CHECKING:
    from backend.app.models.card_version import CardVersion
    from backend.app.models.data_source import DataSource


class CardRequirement(Base):
    __tablename__ = "card_requirements"
    __table_args__ = (
        CheckConstraint(
            "requirement_type IN ('minimum_income', 'minimum_age', 'employment', "
            "'credit_evaluation', 'documentation', 'other')",
            name="ck_card_requirements_type",
        ),
        CheckConstraint(
            "minimum_income >= 0",
            name="ck_card_requirements_minimum_income",
        ),
        CheckConstraint(
            "currency IN ('PEN', 'USD')",
            name="ck_card_requirements_currency",
        ),
        CheckConstraint(
            "minimum_age >= 0",
            name="ck_card_requirements_minimum_age",
        ),
        CheckConstraint(
            "length(trim(description)) > 0",
            name="ck_card_requirements_description",
        ),
        Index("ix_card_requirements_version_id", "version_id"),
        Index("ix_card_requirements_source_id", "source_id"),
    )

    requirement_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), Identity(), primary_key=True
    )
    version_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("card_versions.version_id"))
    source_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("data_sources.source_id"))
    requirement_type: Mapped[str] = mapped_column(String(50))
    minimum_income: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    currency: Mapped[str | None] = mapped_column(CHAR(3))
    minimum_age: Mapped[int | None] = mapped_column(SmallInteger)
    description: Mapped[str] = mapped_column(Text)

    version: Mapped["CardVersion"] = relationship(
        back_populates="requirements"
    )
    source: Mapped["DataSource"] = relationship(
        back_populates="requirements"
    )
