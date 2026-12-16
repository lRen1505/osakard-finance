from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.db.database import Base

if TYPE_CHECKING:
    from backend.app.models.etl_run import EtlRun


class DataQualityIssue(Base):
    __tablename__ = "data_quality_issues"
    __table_args__ = (
        CheckConstraint(
            "issue_type IN ('missing_value', 'duplicate_record', 'invalid_format', "
            "'inconsistent_rate', 'outdated_information', 'missing_source', "
            "'unsupported_condition')",
            name="ck_data_quality_issues_type",
        ),
        CheckConstraint(
            "resolved_at >= detected_at",
            name="ck_data_quality_issues_resolution",
        ),
        CheckConstraint(
            "length(trim(entity_name)) > 0",
            name="ck_data_quality_issues_entity_name",
        ),
        CheckConstraint(
            "length(trim(severity)) > 0",
            name="ck_data_quality_issues_severity",
        ),
        CheckConstraint(
            "length(trim(description)) > 0",
            name="ck_data_quality_issues_description",
        ),
        CheckConstraint(
            "length(trim(status)) > 0",
            name="ck_data_quality_issues_status",
        ),
        Index("ix_data_quality_issues_run_id_status", "run_id", "status"),
    )

    issue_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), Identity(), primary_key=True
    )
    run_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("etl_runs.run_id"))
    entity_name: Mapped[str] = mapped_column(String(100))
    record_reference: Mapped[str | None] = mapped_column(Text)
    issue_type: Mapped[str] = mapped_column(String(50))
    severity: Mapped[str] = mapped_column(String(20))
    description: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(30))
    detected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    run: Mapped["EtlRun"] = relationship(
        back_populates="issues"
    )
