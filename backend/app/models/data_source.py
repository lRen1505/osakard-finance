from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Date,
    DateTime,
    Identity,
    Index,
    Integer,
    String,
    Text,
    column,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.base import Base

if TYPE_CHECKING:
    from backend.app.models.interest_rate import InterestRate
    from backend.app.models.card_fee import CardFee
    from backend.app.models.card_reward import CardReward
    from backend.app.models.card_requirement import CardRequirement
    from backend.app.models.waiver_rule import WaiverRule
    from backend.app.models.card_version import CardVersion


class DataSource(Base):
    __tablename__ = "data_sources"
    __table_args__ = (
        CheckConstraint(
            "source_type IN ('official_website', 'bank_tariff', 'product_document', "
            "'sbs', 'other_official_source')",
            name="ck_data_sources_type",
        ),
        CheckConstraint(
            "length(trim(publisher)) > 0",
            name="ck_data_sources_publisher",
        ),
        CheckConstraint(
            "length(trim(source_url)) > 0",
            name="ck_data_sources_url",
        ),
        CheckConstraint(
            column("content_hash").regexp_match("^[0-9a-fA-F]{64}$"),
            name="ck_data_sources_hash",
        ),
        Index("ix_data_sources_retrieved_at", "retrieved_at"),
    )

    source_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), Identity(), primary_key=True
    )
    source_type: Mapped[str] = mapped_column(String(50))
    publisher: Mapped[str] = mapped_column(String(150))
    title: Mapped[str | None] = mapped_column(Text)
    source_url: Mapped[str] = mapped_column(Text)
    retrieved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    published_date: Mapped[date | None] = mapped_column(Date)
    content_hash: Mapped[str | None] = mapped_column(String(64), deferred=True)
    notes: Mapped[str | None] = mapped_column(Text, deferred=True)

    versions: Mapped[list["CardVersion"]] = relationship(
        back_populates="source", passive_deletes="all"
    )

    rates: Mapped[list["InterestRate"]] = relationship(
        back_populates="source", passive_deletes="all", order_by="InterestRate.rate_id"
    )
    fees: Mapped[list["CardFee"]] = relationship(
        back_populates="source", passive_deletes="all", order_by="CardFee.fee_id"
    )
    rewards: Mapped[list["CardReward"]] = relationship(
        back_populates="source", passive_deletes="all", order_by="CardReward.reward_id"
    )
    requirements: Mapped[list["CardRequirement"]] = relationship(
        back_populates="source", passive_deletes="all", order_by="CardRequirement.requirement_id"
    )
    waivers: Mapped[list["WaiverRule"]] = relationship(
        back_populates="source", passive_deletes="all", order_by="WaiverRule.waiver_id"
    )
