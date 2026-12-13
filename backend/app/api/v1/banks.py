
from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session

from backend.app.api.constants import MAX_BIGINT
from backend.app.db.database import get_db
from backend.app.schemas.bank import BankResponse
from backend.app.schemas.error import ErrorResponse
from backend.app.services.bank_service import BankService


router = APIRouter(
    prefix="/banks",
    tags=["Banks"]
)


@router.get(
    "/",
    response_model=list[BankResponse],
    summary="List active banks",
    description=(
        "Return active banks "
        "ordered by name and then bank_id, both ascending. "
        "Return an empty list when there are no matches."
    ),
)
def get_banks(db: Session = Depends(get_db)):

    service = BankService(db)

    return service.get_all_banks()


@router.get(
    "/{bank_id}",
    response_model=BankResponse,
    summary="Get an active bank by ID",
    description=(
        "Return the requested bank. "
        "Return 404 if it is missing or inactive."
    ),
    responses={
        404: {
            "model": ErrorResponse,
            "description": "Bank not found",
            "content": {
                "application/json": {"example": {"detail": "Bank not found"}}
            },
        },
    },
)
def get_bank(
    bank_id: int = Path(
        ..., gt=0, le=MAX_BIGINT, description="Unique identifier of the bank"
    ),
    db: Session = Depends(get_db),
):

    service = BankService(db)

    bank = service.get_bank_by_id(bank_id)

    if bank is None:
        raise HTTPException(
            status_code=404,
            detail="Bank not found"
        )

    return bank
