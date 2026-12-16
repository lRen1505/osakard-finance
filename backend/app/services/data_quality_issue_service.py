from datetime import UTC, datetime

from sqlalchemy.orm import Session

from backend.app.models import DataQualityIssue
from backend.app.repositories.data_quality_issue_repository import DataQualityIssueRepository
from backend.app.schemas.data_quality_issue import DataQualityIssueCreate
from backend.app.schemas.data_source import as_utc


class DataQualityIssueService:
    def __init__(self, db: Session):
        self.repository = DataQualityIssueRepository(db)

    def record(self, data: DataQualityIssueCreate) -> DataQualityIssue:
        values = data.model_dump()
        values["detected_at"] = data.detected_at.astimezone(UTC)
        return self.repository.save(DataQualityIssue(**values, status="open"))

    def open_for_run(self, run_id: int) -> list[DataQualityIssue]:
        return self.repository.open_for_run(run_id)

    def resolve(self, issue_id: int, resolved_at: datetime) -> DataQualityIssue:
        if resolved_at.utcoffset() is None:
            raise ValueError("Resolution time requires a timezone")
        issue = self.repository.lock(issue_id)
        if issue is None or issue.status != "open":
            raise ValueError("An open issue is required")
        if resolved_at < as_utc(issue.detected_at):
            raise ValueError("Resolution precedes detection")
        issue.resolved_at = resolved_at.astimezone(UTC)
        issue.status = "resolved"
        return self.repository.save(issue)
