from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models import Bank, CreditCard


class CreditCardRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_all(
        self,
        bank_id: int | None = None,
    ) -> list[CreditCard]:

        statement = (
            select(CreditCard)
            .join(CreditCard.bank)
            .where(
                CreditCard.is_active.is_(True),
                Bank.is_active.is_(True),
            )
        )

        if bank_id is not None:
            statement = statement.where(
                CreditCard.bank_id == bank_id
            )

        statement = statement.order_by(
            CreditCard.name,
            CreditCard.card_id,
        )

        return list(
            self.db.scalars(statement).all()
        )

    def get_by_id(
        self,
        card_id: int,
    ) -> CreditCard | None:

        statement = (
            select(CreditCard)
            .join(CreditCard.bank)
            .where(
                CreditCard.card_id == card_id,
                CreditCard.is_active.is_(True),
                Bank.is_active.is_(True),
            )
        )

        return self.db.scalars(statement).one_or_none()