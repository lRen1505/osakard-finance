
import pytest
from fastapi.testclient import TestClient


@pytest.mark.integration
def test_health_check_returns_200(client: TestClient):
    response = client.get("/api/v1/health")

    assert response.status_code == 200


@pytest.mark.integration
def test_health_check_returns_expected_response(client: TestClient):
    response = client.get("/api/v1/health")

    assert response.json() == {
        "status": "ok",
        "service": "osakard-finance-api"
    }
