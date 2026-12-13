import pytest

from backend.app.models import Bank, CreditCard

pytestmark = pytest.mark.integration
URL = "/api/v1/credit-cards/"


@pytest.fixture
def cards(db_session):
    for bank_id in (1, 2, 3):
        db_session.add(Bank(
            bank_id=bank_id,
            name=f"Bank {bank_id}",
            slug=f"bank-{bank_id}",
            is_active=bank_id != 3,
        ))
    db_session.flush()

    alpha = {
        "card_id": 4,
        "bank_id": 1,
        "name": "Alpha",
        "slug": "alpha",
        "payment_network": None,
        "card_segment": None,
        "product_url": None,
        "image_url": None,
        "is_active": True,
    }
    beta = dict(alpha, card_id=1, name="Beta", slug="beta",
                payment_network="Demo", card_segment="Sample",
                product_url="https://demo.invalid/card",
                image_url="https://demo.invalid/card.png")
    other = dict(beta, card_id=2, bank_id=2)
    inactive = dict(alpha, card_id=5, slug="inactive", is_active=False)
    hidden = dict(alpha, card_id=6, bank_id=3)
    for data in (other, inactive, hidden, beta, alpha):
        db_session.add(CreditCard(**data))
    db_session.flush()
    return [alpha, beta, other]


def test_list_visible_cards_ordered_by_name_and_id(client, cards):
    response = client.get(URL)

    assert response.status_code == 200
    assert response.json() == cards


@pytest.mark.parametrize("bank_id", [1, 2, 3, 99999])
def test_filter_by_bank(client, cards, bank_id):
    expected = [card for card in cards if card["bank_id"] == bank_id]

    response = client.get(URL, params={"bank_id": bank_id})

    assert response.status_code == 200
    assert response.json() == expected


def test_empty_card_catalog(client):
    response = client.get(URL)

    assert response.status_code == 200
    assert response.json() == []


def test_get_card_with_nullable_fields(client, cards):
    response = client.get(f"{URL}4")

    assert response.status_code == 200
    assert response.json() == cards[0]


@pytest.mark.parametrize(
    "card_id", [5, 6, 99999], ids=["inactive-card", "inactive-bank", "missing"]
)
def test_card_not_found(client, cards, card_id):
    response = client.get(f"{URL}{card_id}")

    assert response.status_code == 404
    assert response.json() == {"detail": "Credit card not found"}


@pytest.mark.parametrize("value", ["0", "-5", "ABC"])
@pytest.mark.parametrize(
    "route, location",
    [("{value}", ["path", "card_id"]), ("?bank_id={value}", ["query", "bank_id"])],
)
def test_invalid_identifiers(client, route, location, value):
    response = client.get(URL + route.format(value=value))

    assert response.status_code == 422
    error, = response.json()["detail"]
    assert error["loc"] == location
    assert error["type"] == ("int_parsing" if value == "ABC" else "greater_than")
