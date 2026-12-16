from datetime import UTC, datetime

from sqlalchemy.orm import Session

from backend.app.models import DataSource
from backend.app.repositories.data_source_repository import DataSourceRepository
from backend.app.schemas.data_source import DataSourceCreate


class DataSourceService:
    def __init__(self, db: Session):
        self.repository = DataSourceRepository(db)

    def record(self, data: DataSourceCreate) -> DataSource:
        values = data.model_dump()
        values["source_url"] = str(data.source_url)
        values["retrieved_at"] = data.retrieved_at.astimezone(UTC)
        return self.repository.add(DataSource(**values))

    def get_public(self, source_id: int) -> DataSource | None:
        return self.repository.get_public(source_id, datetime.now(UTC))
