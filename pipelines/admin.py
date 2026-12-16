"""Internal commands only. Access requires a trusted operator's database session."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models import CardVersion, CreditCard
from backend.app.services.card_version_service import CardVersionService


def review_capture(db: Session, version_id: int, *, expected_digest: str, approve: bool) -> None:
    """Apply an explicit operator decision to the reviewed snapshot only."""
    if type(approve) is not bool:
        raise ValueError("Explicit decision required")
    with db.begin_nested():
        version = db.get(CardVersion, version_id, with_for_update=True, populate_existing=True)
        if not version or not version.etl_run_id or not expected_digest or version.source.content_hash != expected_digest:
            raise ValueError("Unknown or mismatched capture")
        card = db.get(CreditCard, version.card_id, with_for_update=True, populate_existing=True)
        if approve:
            latest = db.scalar(select(CardVersion.version_id)
                               .where(CardVersion.card_id == card.card_id)
                               .order_by(CardVersion.version_number.desc()).limit(1))
            if latest != version_id or not card.bank.is_active:
                raise ValueError("Review the latest capture of an active bank")
        service = CardVersionService(db)
        service.review(version_id, approved=approve)
        if approve:
            service.publish(version_id)
            card.is_active = True
            db.flush()


def deactivate_card(db: Session, card_id: int) -> None:
    card = db.get(CreditCard, card_id, with_for_update=True, populate_existing=True)
    if card is None:
        raise ValueError("Unknown card")
    card.is_active = False
    db.flush()
