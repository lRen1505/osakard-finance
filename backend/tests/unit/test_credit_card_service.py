from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy.orm import Session

from backend.app.models import CreditCard
from backend.app.services.credit_card_service import CreditCardService

pytestmark = pytest.mark.unit


@pytest.fixture
def service():
    db = MagicMock(spec=Session)
    with patch(
        "backend.app.services.credit_card_service.CreditCardRepository",
        autospec=True,
    ) as repository_class:
        instance = CreditCardService(db)
        repository_class.assert_called_once_with(db)
        yield instance


def test_get_all_credit_cards(service):
    cards = [CreditCard(card_id=1, bank_id=3), CreditCard(card_id=2, bank_id=4)]
    service.repository.get_all.return_value = cards

    result = service.get_all_credit_cards()

    assert result == cards
    service.repository.get_all.assert_called_once_with(bank_id=None)


def test_get_credit_cards_by_bank(service):
    cards = [CreditCard(card_id=1, bank_id=3)]
    service.repository.get_all.return_value = cards

    result = service.get_all_credit_cards(bank_id=3)

    assert result == cards
    service.repository.get_all.assert_called_once_with(bank_id=3)


def test_get_all_credit_cards_returns_empty_list(service):
    service.repository.get_all.return_value = []

    result = service.get_all_credit_cards()

    assert result == []
    service.repository.get_all.assert_called_once_with(bank_id=None)


def test_get_credit_card_by_id(service):
    card = CreditCard(card_id=7, bank_id=3)
    service.repository.get_by_id.return_value = card

    result = service.get_credit_card_by_id(7)

    assert result is card
    service.repository.get_by_id.assert_called_once_with(7)


def test_missing_credit_card_returns_none(service):
    service.repository.get_by_id.return_value = None

    result = service.get_credit_card_by_id(99999)

    assert result is None
    service.repository.get_by_id.assert_called_once_with(99999)
