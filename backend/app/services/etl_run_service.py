from datetime import UTC

from sqlalchemy.orm import Session

from backend.app.models import EtlRun
from backend.app.repositories.etl_run_repository import EtlRunRepository
from backend.app.schemas.etl_run import EtlRunFinish, EtlRunStart


class EtlRunService:
    def __init__(self, db: Session):
        self.repository = EtlRunRepository(db)

    def start(self, data: EtlRunStart) -> EtlRun:
        return self.repository.save(EtlRun(
            pipeline_name=data.pipeline_name,
            started_at=data.started_at.astimezone(UTC),
            status="running",
            records_processed=0,
            records_inserted=0,
            records_updated=0,
            records_rejected=0,
        ))

    def finish(self, run_id: int, data: EtlRunFinish) -> EtlRun:
        run = self.repository.get_for_update(run_id)
        if run is None or run.status != "running":
            raise ValueError("A running ETL job is required")
        # SQLite returns naive timestamps for values stored in UTC.
        start = run.started_at
        if start.tzinfo is None:
            start = start.replace(tzinfo=UTC)
        if data.finished_at < start:
            raise ValueError("ETL execution cannot finish before it starts")
        run.finished_at = data.finished_at.astimezone(UTC)
        run.status = data.status
        run.records_processed = data.records_processed
        run.records_inserted = data.records_inserted
        run.records_updated = data.records_updated
        run.records_rejected = data.records_rejected
        run.execution_notes = data.execution_notes
        return self.repository.save(run)
