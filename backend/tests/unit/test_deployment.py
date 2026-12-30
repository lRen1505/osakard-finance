import pytest

from backend.app.deployment import settings

pytestmark = pytest.mark.unit
REF = "x" * 20
CONFIG = dict(OSAKARD_MODE="catalog", FRONTEND_ORIGIN="https://example.invalid",
              SUPABASE_PROJECT_REF=REF, DB_USER="osakard_api", DB_PASSWORD="fixture",
              DB_HOST=f"db.{REF}.supabase.co", DB_SSLMODE="verify-full", PGSSLROOTCERT="system")


def test_catalog_login_modes():
    assert settings(CONFIG) == ("catalog", CONFIG["FRONTEND_ORIGIN"])
    assert settings(CONFIG | dict(DB_HOST="aws-0-test.pooler.supabase.com",
                                  DB_USER=f"osakard_api.{REF}"))[0] == "catalog"


@pytest.mark.parametrize("changes", [
    {"OSAKARD_MODE": "demo"}, {"DB_USER": "postgres"}, {"DB_SSLMODE": "require"},
    {"FRONTEND_ORIGIN": "*"}, {"FRONTEND_ORIGIN": "http://example.invalid"},
    {"DB_HOST": "wrong.invalid"}, {"DB_PORT": "6543"}, {"PGSSLROOTCERT": ""},
])
def test_unsafe_hosted_configuration(changes):
    with pytest.raises(ValueError):
        settings(CONFIG | changes)
