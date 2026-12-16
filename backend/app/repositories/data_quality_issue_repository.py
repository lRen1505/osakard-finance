from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models import DataQualityIssue


class DataQualityIssueRepository:
    def __init__(self, db: Session):
        self.db = db

    def save(self, issue: DataQualityIssue) -> DataQualityIssue:
        self.db.add(issue)
        self.db.flush()
        return issue

    def lock(self, issue_id: int) -> DataQualityIssue | None:
        return self.db.get(DataQualityIssue, issue_id, with_for_update=True, populate_existing=True)

    def open_for_run(self, run_id: int) -> list[DataQualityIssue]:
        statement = (
            select(DataQualityIssue)
            .where(DataQualityIssue.run_id == run_id, DataQualityIssue.status == "open")
            .order_by(DataQualityIssue.detected_at, DataQualityIssue.issue_id)
        )
        return list(self.db.scalars(statement))
