import pytest

from backend.app.models import Bank

pytestmark = pytest.mark.integration
URL = "/api/v1/banks/"


@pytest.fixture
def banks(db_session):
    alpha = {
        "bank_id": 2,
        "name": "Alpha",
        "slug": "alpha",
        "website_url": "https://alpha.invalid",
        "logo_url": None,
        "is_active": True,
    }
    beta = dict(alpha, bank_id=1, name="Beta", slug="beta", website_url=None)
    hidden = dict(alpha, bank_id=3, name="Hidden", slug="hidden", is_active=False)
    db_session.add_all([Bank(**beta), Bank(**hidden), Bank(**alpha)])
    db_session.flush()
    return [alpha, beta]


def test_list_active_banks_in_name_order(client, banks):
    response = client.get(URL)

    assert response.status_code == 200
    assert response.json() == banks


def test_empty_bank_catalog(client):
    response = client.get(URL)

    assert response.status_code == 200
    assert response.json() == []


def test_get_active_bank(client, banks):
    response = client.get(f"{URL}2")

    assert response.status_code == 200
    assert response.json() == banks[0]


@pytest.mark.parametrize("bank_id", [3, 99999], ids=["inactive", "missing"])
def test_bank_not_found(client, banks, bank_id):
    response = client.get(f"{URL}{bank_id}")

    assert response.status_code == 404
    assert response.json() == {"detail": "Bank not found"}


@pytest.mark.parametrize("value", ["0", "-5", "ABC"])
def test_invalid_bank_id(client, value):
    response = client.get(f"{URL}{value}")

    assert response.status_code == 422
    error, = response.json()["detail"]
    assert error["loc"] == ["path", "bank_id"]
    assert error["type"] == ("int_parsing" if value == "ABC" else "greater_than")


def test_order_banks_with_equal_names_by_id(client, db_session):
    db_session.add_all([
        Bank(bank_id=i, name="Twin", slug=f"twin-{i}", is_active=True)
        for i in (2, 1)
    ])
    db_session.flush()

    response = client.get(URL)

    assert response.status_code == 200
    assert [bank["bank_id"] for bank in response.json()] == [1, 2]
