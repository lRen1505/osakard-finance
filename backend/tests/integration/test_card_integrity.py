import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from backend.app.models import Bank, CreditCard

pytestmark = pytest.mark.integration


@pytest.fixture
def empty_catalog(test_engine):
    def assert_empty():
        with test_engine.connect() as connection:
            assert connection.scalar(select(CreditCard.card_id).limit(1)) is None
            assert connection.scalar(select(Bank.bank_id).limit(1)) is None

    assert_empty()
    yield
    assert_empty()


@pytest.fixture
def catalog(empty_catalog, db_session):
    # Reverse teardown order ensures rollback precedes the final empty check.
    db_session.add_all([
        Bank(bank_id=i, name=f"Bank {i}", slug=f"bank-{i}") for i in (1, 2)
    ])
    db_session.flush()
    db_session.add(CreditCard(card_id=1, bank_id=1, name="First", slug="shared"))
    db_session.flush()
    return db_session


def test_duplicate_slug_in_same_bank_is_rejected(catalog):
    catalog.add(CreditCard(card_id=2, bank_id=1, name="Second", slug="shared"))

    with pytest.raises(
        IntegrityError,
        match=r"UNIQUE constraint failed: credit_cards\.bank_id, credit_cards\.slug",
    ):
        catalog.flush()


def test_same_slug_in_different_banks_is_allowed(catalog):
    catalog.add(CreditCard(card_id=2, bank_id=2, name="Second", slug="shared"))
    catalog.flush()

    query = select(CreditCard.bank_id, CreditCard.slug).order_by(CreditCard.bank_id)
    assert catalog.execute(query).all() == [(1, "shared"), (2, "shared")]


def test_card_cannot_be_reassigned_to_missing_bank(catalog):
    card = catalog.get(CreditCard, 1)
    card.bank_id = 99

    with pytest.raises(IntegrityError, match="FOREIGN KEY constraint failed"):
        catalog.flush()
