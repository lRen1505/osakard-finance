import pytest

from backend.app.api.constants import MAX_BIGINT

pytestmark = pytest.mark.integration


@pytest.mark.parametrize(
    "route, status, body",
    [
        ("banks/", 404, {"detail": "Bank not found"}),
        ("credit-cards/", 404, {"detail": "Credit card not found"}),
        ("credit-cards/?bank_id=", 200, []),
    ],
)
def test_maximum_identifier_is_accepted(client, route, status, body):
    response = client.get(f"/api/v1/{route}{MAX_BIGINT}")

    assert response.status_code == status
    assert response.json() == body


@pytest.mark.parametrize(
    "route, location",
    [
        ("banks/", ["path", "bank_id"]),
        ("credit-cards/", ["path", "card_id"]),
        ("credit-cards/?bank_id=", ["query", "bank_id"]),
    ],
)
def test_identifier_overflow_is_rejected(client, route, location):
    response = client.get(f"/api/v1/{route}{MAX_BIGINT + 1}")

    assert response.status_code == 422
    error, = response.json()["detail"]
    assert error["loc"] == location
    assert error["type"] == "less_than_equal"
    assert error["ctx"]["le"] == MAX_BIGINT
