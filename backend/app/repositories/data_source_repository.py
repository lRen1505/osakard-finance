from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models import CardVersion, DataSource
from backend.app.repositories.card_version_repository import visible_versions


class DataSourceRepository:
    def __init__(self, db: Session):
        self.db = db

    def add(self, source: DataSource) -> DataSource:
        self.db.add(source)
        self.db.flush()
        return source

    def get_public(self, source_id: int, at: datetime) -> DataSource | None:
        linked = visible_versions(at).where(CardVersion.source_id == DataSource.source_id)
        return self.db.scalar(
            select(DataSource).where(DataSource.source_id == source_id, linked.exists())
        )
