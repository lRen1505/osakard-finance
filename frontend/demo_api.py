"""Local-only FastAPI demo. Start from the repository root as a module."""
import argparse
from contextlib import contextmanager
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import dotenv
import sqlalchemy
import uvicorn
from sqlalchemy.orm import Session


def seed(session):
    from backend.app.models import Bank, CardVersion, CreditCard, DataSource, SpendingCategory
    from backend.app.schemas.financial_product import FinancialConditionsCreate
    from backend.app.services.card_version_service import CardVersionService
    from backend.app.services.financial_product_service import FinancialProductService

    now = datetime.now(UTC)
    bank = Bank(bank_id=1, name="Banco ficticio de demostración", slug="demo")
    source = DataSource(source_type="product_document", publisher="Fuente ficticia",
                        source_url="https://example.invalid/demo", retrieved_at=now)
    session.add(SpendingCategory(category_id=1, name="Alimentación", is_active=True))
    for key in range(1, 8):
        card = CreditCard(card_id=key, bank=bank, name=f"Tarjeta ficticia {key}", slug=f"demo-{key}")
        version = CardVersion(card=card, source=source, version_number=1, observed_at=now,
                              effective_from=now.date()-timedelta(days=1),
                              effective_to=now.date()+timedelta(days=365), validation_status="pending")
        session.add(version)
        session.flush()
        sid = source.source_id
        fees = [] if key == 7 else [dict(source_id=sid, fee_type="annual_membership",
                    frequency="annual", amount={1: "0", 6: "75"}.get(key, "20"), currency="PEN",
                    charge_method="fixed", no_waiver_verified=key in (2, 3, 4, 5),
                    source_locator="Fictitious demo terms, membership section")]
        terms = FinancialConditionsCreate(fees=fees, rewards=[dict(source_id=sid, reward_type="cashback",
            reward_rate="1", reward_unit="percentage", category_scope="all", cap_period="unlimited",
            is_machine_evaluable=True)], requirements=[dict(source_id=sid, requirement_type="minimum_income",
            minimum_income="500", currency="PEN", description="Ingreso ficticio mínimo mensual")])
        FinancialProductService(session).record_conditions(version.version_id, terms)
        service = CardVersionService(session)
        service.review(version.version_id, approved=True, fees_verified=bool(fees), cashback_verified=True)
        service.publish(version.version_id)
    session.commit()


@contextmanager
def demo_application(empty=False):
    with TemporaryDirectory() as folder:
        engine = sqlalchemy.create_engine(sqlalchemy.URL.create("sqlite", database=str(Path(folder)/"demo.sqlite")))
        try:
            with patch.object(dotenv, "load_dotenv", return_value=False), patch.dict(os.environ, {
                "DB_USER":"demo", "DB_PASSWORD":"demo", "DB_HOST":"127.0.0.1", "DB_PORT":"1",
                "DB_NAME":"demo", "DB_SSLMODE":"disable",
            }), patch.object(sqlalchemy, "create_engine", return_value=engine):
                from backend.app.main import app
                from backend.app.db import database
            if database.engine is not engine:
                raise RuntimeError("Demo database isolation failed")
            database.Base.metadata.create_all(engine)
            if not empty:
                with Session(engine) as session:
                    seed(session)
            yield app
        finally:
            engine.dispose()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--empty", action="store_true")
    args = parser.parse_args()
    with demo_application(args.empty) as app:
        uvicorn.run(app, host="127.0.0.1", port=8000, access_log=False)


if __name__ == "__main__":
    main()
