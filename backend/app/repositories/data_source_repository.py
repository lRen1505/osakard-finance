from datetime import datetime

from sqlalchemy import select, union_all
from sqlalchemy.orm import Session

from backend.app.models import (
    CardFee, CardRequirement, CardReward, DataSource, InterestRate, WaiverRule,
)
from backend.app.repositories.card_version_repository import visible_versions


class DataSourceRepository:
    def __init__(self, db: Session):
        self.db = db

    def add(self, source: DataSource) -> DataSource:
        self.db.add(source)
        self.db.flush()
        return source

    def get_public(self, source_id: int, at: datetime) -> DataSource | None:
        visible = visible_versions(at).cte()
        linked = union_all(
            select(visible.c.source_id),
            *(
                select(model.source_id).join(visible, model.version_id == visible.c.version_id)
                for model in (InterestRate, CardFee, CardReward, CardRequirement)
            ),
            select(WaiverRule.source_id)
            .join(WaiverRule.fee)
            .join(visible, CardFee.version_id == visible.c.version_id),
        )
        return self.db.scalar(
            select(DataSource).where(DataSource.source_id == source_id, DataSource.source_id.in_(linked))
        )
