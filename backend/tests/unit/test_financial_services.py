from datetime import UTC, datetime
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

from backend.app.models import CardVersion, EtlRun
from backend.app.schemas.card_version import CardVersionCreate
from backend.app.schemas.data_source import DataSourceCreate
from backend.app.schemas.etl_run import EtlRunFinish
from backend.app.services.card_version_service import CardVersionService
from backend.app.services.etl_run_service import EtlRunService

pytestmark = pytest.mark.unit
NOW = datetime(2026, 1, 2, tzinfo=UTC)


@pytest.mark.parametrize("invalid", [
    {"source_url": "file:///sample"},
    {"source_url": "https://user@example.invalid"},
    {"source_type": "unknown"},
    {"publisher": " "},
    {"content_hash": "x" * 64},
    {"retrieved_at": "2026-01-02"},
])
def test_invalid_source(invalid):
    data = dict(source_type="sbs", publisher="Example", retrieved_at=NOW,
                source_url="https://example.invalid")
    with pytest.raises(ValidationError):
        DataSourceCreate(**(data | invalid))


@pytest.mark.parametrize("invalid", [
    {"effective_from": "2026-02-01", "effective_to": "2026-01-01"},
    {"version_number": 0},
    {"source_id": None},
    {"etl_run_id": -1},
    {"validation_status": "published"},
])
def test_invalid_version(invalid):
    data = dict(card_id=1, source_id=1, version_number=1, observed_at=NOW)
    with pytest.raises(ValidationError):
        CardVersionCreate(**(data | invalid))


@pytest.mark.parametrize("status", ["pending", "rejected", "published", "superseded"])
def test_publish_requires_review(status):
    db = MagicMock()
    db.get.return_value = CardVersion(validation_status=status)
    with pytest.raises(ValueError, match="validated"):
        CardVersionService(db).publish(1)
    db.flush.assert_not_called()
    db.commit.assert_not_called()


def test_etl_cannot_finish_before_start():
    db = MagicMock()
    db.get.return_value = EtlRun(status="running", started_at=NOW)
    finish = EtlRunFinish(status="failed", finished_at="2026-01-01T00:00:00Z",
                          records_processed=0, records_inserted=0,
                          records_updated=0, records_rejected=0)
    with pytest.raises(ValueError, match="before"):
        EtlRunService(db).finish(1, finish)
    db.flush.assert_not_called()
