
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.bank import Bank


class BankRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_all(self):

        statement = (
            select(Bank)
            .where(Bank.is_active.is_(True))
            .order_by(Bank.name)
        )

        return self.db.scalars(statement).all()

    def get_by_id(self, bank_id: int):

        statement = select(Bank).where(
            Bank.bank_id == bank_id,
            Bank.is_active.is_(True)
        )

        return self.db.scalar(statement)
