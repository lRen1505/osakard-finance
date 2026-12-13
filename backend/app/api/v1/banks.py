
from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session

from backend.app.api.constants import MAX_BIGINT
from backend.app.db.database import get_db
from backend.app.schemas.bank import BankResponse
from backend.app.services.bank_service import BankService


router = APIRouter(
    prefix="/banks",
    tags=["Banks"]
)


@router.get("/", response_model=list[BankResponse])
def get_banks(db: Session = Depends(get_db)):

    service = BankService(db)

    return service.get_all_banks()


@router.get("/{bank_id}", response_model=BankResponse)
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
