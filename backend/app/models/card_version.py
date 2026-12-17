from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Integer,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.database import Base

if TYPE_CHECKING:
    from backend.app.models.interest_rate import InterestRate
    from backend.app.models.card_fee import CardFee
    from backend.app.models.card_reward import CardReward
    from backend.app.models.card_requirement import CardRequirement
    from backend.app.models.credit_card import CreditCard
    from backend.app.models.data_source import DataSource
    from backend.app.models.etl_run import EtlRun

_PUBLISHED = "validation_status = 'published' AND superseded_at IS NULL"


class CardVersion(Base):
    __tablename__ = "card_versions"
    __table_args__ = (
        CheckConstraint(
            "version_number > 0",
            name="ck_card_versions_number",
        ),
        CheckConstraint(
            "effective_to IS NULL OR effective_from IS NULL OR effective_to >= "
            "effective_from",
            name="ck_card_versions_dates",
        ),
        CheckConstraint(
            "validation_status IN ('pending', 'validated', 'rejected', 'published', "
            "'superseded')",
            name="ck_card_versions_status",
        ),
        CheckConstraint(
            "(validation_status = 'published' AND published_at IS NOT NULL AND "
            "superseded_at IS NULL) OR (validation_status = 'superseded' AND published_at "
            "IS NOT NULL AND superseded_at IS NOT NULL AND superseded_at >= published_at) "
            "OR (validation_status IN ('pending', 'validated', 'rejected') AND "
            "published_at IS NULL AND superseded_at IS NULL)",
            name="ck_card_versions_publication",
        ),
        UniqueConstraint("card_id", "version_number", name="uq_card_versions_number"),
        Index(
            "uq_card_versions_published",
            "card_id",
            unique=True,
            postgresql_where=text(_PUBLISHED),
            sqlite_where=text(_PUBLISHED),
        ),
        Index("ix_card_versions_card_id_validation_status", "card_id", "validation_status"),
        Index("ix_card_versions_source_id", "source_id"),
        Index("ix_card_versions_etl_run_id", "etl_run_id"),
    )

    version_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), Identity(), primary_key=True
    )
    card_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("credit_cards.card_id"))
    source_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("data_sources.source_id"))
    etl_run_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("etl_runs.run_id"))
    version_number: Mapped[int] = mapped_column(Integer)
    effective_from: Mapped[date | None] = mapped_column(Date)
    effective_to: Mapped[date | None] = mapped_column(Date)
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    superseded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    validation_status: Mapped[str] = mapped_column(String(30))
    fees_verified: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    cashback_verified: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))

    card: Mapped["CreditCard"] = relationship(back_populates="versions")
    source: Mapped["DataSource"] = relationship(back_populates="versions")
    etl_run: Mapped["EtlRun | None"] = relationship(back_populates="versions")

    rates: Mapped[list["InterestRate"]] = relationship(
        back_populates="version", passive_deletes="all", order_by="InterestRate.rate_id"
    )
    fees: Mapped[list["CardFee"]] = relationship(
        back_populates="version", passive_deletes="all", order_by="CardFee.fee_id"
    )
    rewards: Mapped[list["CardReward"]] = relationship(
        back_populates="version", passive_deletes="all", order_by="CardReward.reward_id"
    )
    requirements: Mapped[list["CardRequirement"]] = relationship(
        back_populates="version", passive_deletes="all", order_by="CardRequirement.requirement_id"
    )
