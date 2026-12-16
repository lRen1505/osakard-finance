from sqlalchemy.orm import Session

from backend.app.models import EtlRun


class EtlRunRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_for_update(self, run_id: int) -> EtlRun | None:
        return self.db.get(EtlRun, run_id, with_for_update=True, populate_existing=True)

    def save(self, run: EtlRun) -> EtlRun:
        self.db.add(run)
        self.db.flush()
        return run
