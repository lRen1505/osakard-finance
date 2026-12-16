import pytest

from backend.app.models import Bank, CreditCard

pytestmark = pytest.mark.integration


@pytest.fixture
def spec(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    return response.json()


@pytest.mark.parametrize(
    "path, name, source",
    [
        ("/api/v1/banks/{bank_id}", "bank_id", "path"),
        ("/api/v1/credit-cards/{card_id}", "card_id", "path"),
        ("/api/v1/credit-cards/", "bank_id", "query"),
    ],
)
def test_identifier_contract(spec, path, name, source):
    operation = spec["paths"][path]["get"]
    parameter, = operation["parameters"]
    assert parameter["name"] == name
    assert parameter["in"] == source
    assert parameter["required"] is (source == "path")
    assert parameter["description"]
    schema = parameter["schema"]
    if source == "query":
        schema = next(s for s in schema["anyOf"] if s["type"] == "integer")
    assert schema["type"] == "integer"
    assert schema["exclusiveMinimum"] == 0
    assert schema["maximum"] == 9223372036854775807
    error = operation["responses"]["422"]["content"]["application/json"]
    assert error["schema"]["$ref"] == "#/components/schemas/HTTPValidationError"


@pytest.mark.parametrize(
    "route, key, model",
    [
        ("banks", "bank_id", "BankResponse"),
        ("credit-cards", "card_id", "CreditCardResponse"),
    ],
)
def test_examples_match_http_responses(spec, client, db_session, route, key, model):
    url = f"/api/v1/{route}/"
    responses = spec["paths"][url + "{" + key + "}"]["get"]["responses"]
    error = responses["404"]["content"]["application/json"]
    assert error["schema"]["$ref"] == "#/components/schemas/ErrorResponse"
    missing = client.get(url + "99")
    assert missing.status_code == 404
    assert missing.json() == error["example"]

    schemas = spec["components"]["schemas"]
    example = schemas[model]["examples"][0]
    db_session.add(Bank(**schemas["BankResponse"]["examples"][0]))
    db_session.flush()
    if model == "CreditCardResponse":
        db_session.add(CreditCard(**example))
        db_session.flush()

    detail = client.get(url + str(example[key]))
    listing = client.get(url)
    assert detail.status_code == listing.status_code == 200
    assert detail.json() == example
    assert listing.json() == [example]
    ref = {"$ref": f"#/components/schemas/{model}"}
    assert responses["200"]["content"]["application/json"]["schema"] == ref
    items = spec["paths"][url]["get"]["responses"]["200"]["content"]
    assert items["application/json"]["schema"]["items"] == ref


def test_health_contract_and_tags(spec, client):
    tags = {tag["name"] for tag in spec["tags"] if tag["description"]}
    assert {"Banks", "Credit Cards", "Health"} <= tags
    path = "/api/v1/health"
    success = spec["paths"][path]["get"]["responses"]["200"]["content"]
    schema = success["application/json"]["schema"]
    assert schema["$ref"] == "#/components/schemas/HealthResponse"
    fields = spec["components"]["schemas"]["HealthResponse"]["properties"]
    assert client.get(path).json() == {k: v["const"] for k, v in fields.items()}
