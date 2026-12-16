from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    Identity,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.database import Base

if TYPE_CHECKING:
    from backend.app.models.data_quality_issue import DataQualityIssue
    from backend.app.models.card_version import CardVersion


class EtlRun(Base):
    __tablename__ = "etl_runs"
    __table_args__ = (
        CheckConstraint(
            "length(trim(pipeline_name)) > 0",
            name="ck_etl_runs_name",
        ),
        CheckConstraint(
            "status IN ('running', 'success', 'partial_success', 'failed')",
            name="ck_etl_runs_status",
        ),
        CheckConstraint(
            "finished_at IS NULL OR finished_at >= started_at",
            name="ck_etl_runs_duration",
        ),
        CheckConstraint(
            "records_processed >= 0 AND records_inserted >= 0 AND records_updated >= 0 "
            "AND records_rejected >= 0",
            name="ck_etl_runs_counts",
        ),
        Index("ix_etl_runs_started_at_status", "started_at", "status"),
    )

    run_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), Identity(), primary_key=True
    )
    pipeline_name: Mapped[str] = mapped_column(String(100))
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    status: Mapped[str] = mapped_column(String(30))
    records_processed: Mapped[int] = mapped_column(Integer)
    records_inserted: Mapped[int] = mapped_column(Integer)
    records_updated: Mapped[int] = mapped_column(Integer)
    records_rejected: Mapped[int] = mapped_column(Integer)
    execution_notes: Mapped[str | None] = mapped_column(Text)

    versions: Mapped[list["CardVersion"]] = relationship(
        back_populates="etl_run", passive_deletes="all"
    )

    issues: Mapped[list["DataQualityIssue"]] = relationship(
        back_populates="run", passive_deletes="all", order_by="DataQualityIssue.issue_id"
    )
