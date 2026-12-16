from sqlalchemy.orm import Session

from backend.app.models.credit_card import CreditCard
from backend.app.repositories.credit_card_repository import (
    CreditCardRepository,
)


class CreditCardService:

    def __init__(self, db: Session):
        self.repository = CreditCardRepository(db)

    def get_all_credit_cards(
        self,
        bank_id: int | None = None,
    ) -> list[CreditCard]:

        return self.repository.get_all(
            bank_id=bank_id,
        )

    def get_credit_card_by_id(
        self,
        card_id: int,
    ) -> CreditCard | None:

        return self.repository.get_by_id(card_id)