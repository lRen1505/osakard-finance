
from sqlalchemy.orm import Session

from backend.app.models.bank import Bank
from backend.app.repositories.bank_repository import BankRepository


class BankService:

    def __init__(self, db: Session):
        self.repository = BankRepository(db)

    def get_all_banks(self) -> list[Bank]:
        return self.repository.get_all()

    def get_bank_by_id(self, bank_id: int) -> Bank | None:
        return self.repository.get_by_id(bank_id)
