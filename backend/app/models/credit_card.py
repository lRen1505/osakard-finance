from typing import TYPE_CHECKING

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Identity,
    String,
    Text,
    UniqueConstraint,
    func,
    true,
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.database import Base

if TYPE_CHECKING:
    from backend.app.models.bank import Bank
    from backend.app.models.card_version import CardVersion

class CreditCard(Base):

    __tablename__ = "credit_cards"

    __table_args__ = (
        UniqueConstraint(
            "bank_id",
            "slug",
            name="uq_credit_cards_bank_slug",
        ),
    )

    card_id: Mapped[int] = mapped_column(
        BigInteger,
        Identity(),
        primary_key=True,
    )

    bank_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("banks.bank_id"),
        nullable=False,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    slug: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    payment_network: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True,
    )

    card_segment: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    product_url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    image_url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=true(),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
    bank: Mapped["Bank"] = relationship(
        back_populates="credit_cards",
    )
    versions: Mapped[list["CardVersion"]] = relationship(
        back_populates="card", passive_deletes="all"
    )
