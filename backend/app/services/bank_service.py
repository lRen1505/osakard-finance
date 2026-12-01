
from sqlalchemy.orm import Session

from backend.app.repositories.bank_repository import BankRepository


class BankService:

    def __init__(self, db: Session):
        self.repository = BankRepository(db)

    def get_all_banks(self):
        return self.repository.get_all()

    def get_bank_by_id(self, bank_id: int):
        return self.repository.get_by_id(bank_id)
