"""Exercise the deployable entrypoint in demo mode. No remote database or credentials."""
import os
from unittest.mock import patch

from fastapi.testclient import TestClient


def main():
    origin = "https://example.invalid"
    with patch.dict(os.environ, {"VERCEL": "1", "OSAKARD_MODE": "demo", "FRONTEND_ORIGIN": origin}):
        from index import app, resources

        try:
            with TestClient(app) as client:
                for path in ("health", "ready", "catalog/cards"):
                    response = client.get("/api/v1/" + path, headers={"Origin": origin})
                    assert response.status_code == 200
                    assert response.headers["X-Osakard-Mode"] == "demo"
                    assert response.headers["Access-Control-Allow-Origin"] == origin
                    if path == "catalog/cards":
                        assert response.json()["items"]
                for site, code in [(origin, 200), ("https://other.invalid", 400)]:
                    response = client.options("/api/v1/recommendations", headers={
                        "Origin": site, "Access-Control-Request-Method": "POST",
                        "Access-Control-Request-Headers": "Content-Type"})
                    assert response.status_code == code
        finally:
            resources.close()
    print("Hosted demo ASGI, readiness, dataset marker and CORS verified")


if __name__ == "__main__":
    main()
