from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy.orm import Session

from backend.app.api.constants import MAX_BIGINT
from backend.app.db.database import get_db
from backend.app.schemas.credit_card import CreditCardResponse
from backend.app.services.credit_card_service import CreditCardService


router = APIRouter(
    prefix="/credit-cards",
    tags=["Credit Cards"]
)


@router.get("/", response_model=list[CreditCardResponse])
def get_credit_cards(
    bank_id: int | None = Query(
        default=None,
        gt=0,
        le=MAX_BIGINT,
    ),
    db: Session = Depends(get_db),
):

    service = CreditCardService(db)

    return service.get_all_credit_cards(bank_id=bank_id)


@router.get(
    "/{card_id}",
    response_model=CreditCardResponse,
    responses={
        404: {"description": "Credit card not found"}
    },
)
def get_credit_card(
    card_id: int = Path(
        ...,
        gt=0,
        le=MAX_BIGINT,
    ),
    db: Session = Depends(get_db),
):

    service = CreditCardService(db)

    credit_card = service.get_credit_card_by_id(card_id)

    if credit_card is None:
        raise HTTPException(
            status_code=404,
            detail="Credit card not found"
        )

    return credit_card
