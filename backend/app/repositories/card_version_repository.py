from datetime import datetime
from zoneinfo import ZoneInfo

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from backend.app.models import Bank, CardVersion, CreditCard


def visible_versions(at: datetime):
    """One public visibility policy for versions and their source evidence."""
    today = at.astimezone(ZoneInfo("America/Lima")).date()
    return (
        select(CardVersion)
        .join(CardVersion.card)
        .join(CreditCard.bank)
        .where(
            Bank.is_active.is_(True),
            CreditCard.is_active.is_(True),
            CardVersion.validation_status == "published",
            CardVersion.superseded_at.is_(None),
            CardVersion.published_at <= at,
            or_(CardVersion.effective_from.is_(None), CardVersion.effective_from <= today),
            or_(CardVersion.effective_to.is_(None), CardVersion.effective_to >= today),
        )
    )


class CardVersionRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_current(self, card_id: int, at: datetime) -> CardVersion | None:
        statement = (
            visible_versions(at)
            .where(CardVersion.card_id == card_id)
            .options(joinedload(CardVersion.source))
        )
        return self.db.scalars(statement).one_or_none()

    def add(self, version: CardVersion) -> CardVersion:
        self.db.add(version)
        self.db.flush()
        return version

    def lock_version(self, version_id: int) -> CardVersion | None:
        return self.db.get(CardVersion, version_id, with_for_update=True, populate_existing=True)

    def lock_publication(self, card_id: int) -> CardVersion | None:
        # Serialize publications even when there is no previous version.
        self.db.execute(
            select(CreditCard.card_id).where(CreditCard.card_id == card_id).with_for_update()
        ).scalar_one()
        return self.db.scalar(
            select(CardVersion)
            .where(
                CardVersion.card_id == card_id,
                CardVersion.validation_status == "published",
            )
            .execution_options(populate_existing=True)
            .with_for_update()
        )
