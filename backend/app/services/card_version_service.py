from datetime import UTC, datetime
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from backend.app.models import CardVersion
from backend.app.repositories.card_version_repository import CardVersionRepository
from backend.app.schemas.card_version import CardVersionCreate


class CardVersionService:
    """Internal writes participate in the caller's transaction."""

    def __init__(self, db: Session):
        self.db = db
        self.repository = CardVersionRepository(db)

    def get_current(self, card_id: int) -> CardVersion | None:
        return self.repository.get_current(card_id, datetime.now(UTC))

    def create_pending(self, data: CardVersionCreate) -> CardVersion:
        values = data.model_dump()
        values["observed_at"] = data.observed_at.astimezone(UTC)
        return self.repository.add(CardVersion(**values, validation_status="pending"))

    def review(self, version_id: int, *, approved: bool, fees_verified: bool = False,
               cashback_verified: bool = False) -> CardVersion:
        if not all(type(value) is bool for value in (approved, fees_verified, cashback_verified)):
            raise ValueError("Review decisions must be explicit booleans")
        if not approved and (fees_verified or cashback_verified):
            raise ValueError("Rejected versions cannot be verified")
        version = self.repository.lock_version(version_id)
        if version is None or version.validation_status != "pending":
            raise ValueError("Only pending versions can be reviewed")
        version.fees_verified = fees_verified
        version.cashback_verified = cashback_verified
        version.validation_status = "validated" if approved else "rejected"
        self.db.flush()
        return version

    def publish(self, version_id: int) -> CardVersion:
        with self.db.begin_nested():
            version = self.repository.lock_version(version_id)
            if version is None or version.validation_status != "validated":
                raise ValueError("Only validated versions can be published")
            previous = self.repository.lock_publication(version.card_id)
            now = datetime.now(UTC)
            today = now.astimezone(ZoneInfo("America/Lima")).date()
            if version.effective_from and version.effective_from > today:
                raise ValueError("The version is not yet effective")
            if version.effective_to and version.effective_to < today:
                raise ValueError("The version has expired")
            if previous is not None:
                if version.version_number <= previous.version_number:
                    raise ValueError("Version numbers must increase on publication")
                previous.validation_status = "superseded"
                previous.superseded_at = now
                # Release the partial unique index before publishing the successor.
                self.db.flush()
            version.validation_status = "published"
            version.published_at = now
            self.db.flush()
        return version
