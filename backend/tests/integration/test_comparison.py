from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import event

from backend.app.models import Bank, CardVersion, CreditCard, DataSource
from backend.app.schemas.financial_product import FinancialConditionsCreate
from backend.app.services.card_version_service import CardVersionService
from backend.app.services.financial_product_service import FinancialProductService

pytestmark = pytest.mark.integration
PATH = "/api/v1/catalog/cards"
COMPARE = "/api/v1/comparisons"


@pytest.fixture
def cards(db_session):
    now = datetime.now(UTC)
    today = now.astimezone(ZoneInfo("America/Lima")).date()
    banks = [Bank(bank_id=i, name=f"Bank {i}", slug=f"b{i}") for i in (1, 2)]
    source = DataSource(source_type="product_document", publisher="Example",
                        source_url="https://example.invalid/fixture", retrieved_at=now,
                        notes="private")
    service = CardVersionService(db_session)
    products = FinancialProductService(db_session)
    versions = []
    for key, name in enumerate(("Zero%", "Basic", "Plus", "Private"), 1):
        card = CreditCard(card_id=key, bank=banks[int(key > 2)], name=name, slug=f"c{key}")
        version = CardVersion(card=card, source=source, version_number=1, observed_at=now,
                              validation_status="pending", effective_from=today,
                              effective_to=today if key == 1 else None)
        db_session.add(version)
        db_session.flush()
        versions.append(version)
        if key == 4:
            continue
        if key != 3:
            sid = source.source_id
            fee = dict(source_id=sid, fee_type="annual_membership", amount=0 if key == 1 else 10,
                       currency="PEN" if key == 1 else "USD", frequency="annual",
                       charge_method="fixed", waivers=[dict(source_id=sid, rule_type="other",
                                                           description="Manual")])
            products.record_conditions(version.version_id, FinancialConditionsCreate(
                fees=[fee],
                rewards=[dict(source_id=sid, reward_type="points" if key == 1 else "miles",
                              category_scope="all")],
                requirements=[dict(source_id=sid, requirement_type="other", description="Fixture")],
                rates=[dict(source_id=sid, rate_type="TEA", transaction_type="fixture",
                            currency=fee["currency"], min_rate=1, is_referential=True)],
            ))
        service.review(version.version_id, approved=True)
        service.publish(version.version_id)
    return versions


@pytest.mark.parametrize("params,expected", [
    ({}, [2, 1, 3]), ({"q": "BAs"}, [2]), ({"q": "%"}, [1]), ({"q": "_"}, []),
    ({"bank_id": 2}, [3]), ({"bank_id": 1, "reward_type": "points"}, [1]),
    ({"membership": "unknown"}, [3]), ({"membership": "free"}, [1]),
    ({"membership": "paid"}, [2]), ({"reward_type": "cashback"}, []),
    ({"fee_type": "annual_membership", "currency": "PEN", "max_amount": "0"}, [1]),
    ({"fee_type": "annual_membership", "currency": "USD", "max_amount": "9.99"}, []),
    ({"fee_type": "annual_membership", "currency": "USD", "max_amount": "10"}, [2]),
])
def test_filters(client, cards, params, expected):
    response = client.get(PATH, params=params)
    assert response.status_code == 200, response.text
    assert [i["card"]["card_id"] for i in response.json()["items"]] == expected


def test_pagination(client, cards):
    first = client.get(PATH, params={"limit": 1}).json()
    last = client.get(PATH, params={"limit": 2, "offset": 1}).json()
    assert first["has_more"] and not last["has_more"]
    assert [r["card"]["card_id"] for r in first["items"] + last["items"]] == [2, 1, 3]


@pytest.mark.parametrize("params", [{"max_amount": 0}, {"bank_id": 0}, {"q": " "},
                                    {"limit": -1}, {"currency": "EUR"}, {"extra": 1}])
def test_filter_validation(client, params):
    assert client.get(PATH, params=params).status_code == 422


def test_unknown_and_old_source(client, cards, db_session):
    cards[2].source.retrieved_at = datetime.now(UTC) - timedelta(days=91)
    db_session.flush()
    data = client.get(PATH + "/3").json()
    assert data["validity"] == "incomplete_dates"
    assert data["membership"] == "unknown"
    assert data["membership_notice"] == "Información no disponible"
    assert {"unknown_membership", "review_freshness", "incomplete_rates"} <= set(data["warnings"])
    assert data["conditions"]["fees"] == []


@pytest.mark.parametrize("ids", [[2, 1], [3, 1, 2]])
def test_comparison_read_only(client, cards, db_session, ids):
    statements = []
    connection = db_session.connection()

    def record(conn, cursor, statement, *args):
        statements.append(statement.strip().split()[0])

    event.listen(connection, "before_cursor_execute", record)
    try:
        response = client.post(COMPARE, json={"card_ids": ids})
    finally:
        event.remove(connection, "before_cursor_execute", record)
    assert not set(statements).intersection({"INSERT", "UPDATE", "DELETE"})
    assert response.status_code == 200, response.text
    data = response.json()
    assert [row["card"]["card_id"] for row in data["items"]] == ids
    assert "mixed_currencies" in data["warnings"]
    row = data["items"][ids.index(1)]
    assert row["validity"] == "within_known_dates"
    assert row["bank"]["bank_id"] == 1
    assert {"waivers_not_applied", "referential_rates"} <= set(row["warnings"])
    conditions = row["conditions"]
    assert conditions["fees"][0]["waivers"][0]["source"]["publisher"] == "Example"
    assert conditions["rates"][0]["max_rate"] is None
    assert conditions["rewards"][0]["reward_type"] == "points"
    assert conditions["requirements"][0]["description"] == "Fixture"
    assert "private" not in response.text and "etl_run_id" not in response.text


@pytest.mark.parametrize("reason", ["pending", "inactive", "bank", "expired", "future"])
def test_hidden_selection_is_atomic(client, cards, db_session, reason):
    key = 4 if reason == "pending" else 3
    version = cards[key - 1]
    if reason == "inactive":
        version.card.is_active = False
    elif reason == "bank":
        version.card.bank.is_active = False
    elif reason == "expired":
        version.effective_from = None
        version.effective_to = datetime(2000, 1, 1).date()
    elif reason == "future":
        version.effective_from = datetime(2999, 1, 1).date()
    db_session.flush()
    assert client.get(f"{PATH}/{key}").status_code == 404
    response = client.post(COMPARE, json={"card_ids": [1, key]})
    assert response.status_code == 404
    assert response.json() == {"detail": "Selection unavailable"}


@pytest.mark.parametrize("ids", [[1], [1, 1], [1, 2, 3, 4], [1, 0], [1, "2"]])
def test_invalid_comparison(client, ids):
    assert client.post(COMPARE, json={"card_ids": ids}).status_code == 422
