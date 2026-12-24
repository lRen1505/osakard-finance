"""Internal adapter. The caller provides a trusted session and owns the transaction."""

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models import Bank, CardVersion, CreditCard, EtlRun
from backend.app.schemas.card_version import CardVersionCreate
from backend.app.schemas.data_quality_issue import DataQualityIssueCreate
from backend.app.schemas.data_source import DataSourceCreate, as_utc
from backend.app.schemas.etl_run import EtlRunFinish, EtlRunStart
from backend.app.schemas.financial_product import FinancialConditionsCreate
from backend.app.services.card_version_service import CardVersionService
from backend.app.services.data_quality_issue_service import DataQualityIssueService
from backend.app.services.data_source_service import DataSourceService
from backend.app.services.etl_run_service import EtlRunService
from backend.app.services.financial_product_service import FinancialProductService
from pipelines.catalog import Batch, Observation, extract


def conditions(row: Observation, source_id: int) -> FinancialConditionsCreate:
    waivers = []
    if row.monthly_spend is not None:
        period = "12 months" if row.bank == "falabella" else None
        waivers.append(dict(
            source_id=source_id, rule_type="minimum_monthly_spend",
            minimum_amount=row.monthly_spend, currency="PEN", evaluation_period=period,
            description="Umbral mensual observado. Verificar periodo, exclusiones y vigencia.",
            is_machine_evaluable=False,
        ))
    return FinancialConditionsCreate(fees=[dict(
        source_id=source_id, fee_type="annual_membership", currency=row.currency,
        amount=row.annual_fee, frequency="annual", charge_method="fixed",
        source_locator=row.locator, waivers=waivers,
    )])


def stage(db: Session, row: Observation, run_id: int) -> str:
    # The bank lock also serializes creation when a card does not exist yet.
    bank = db.scalar(select(Bank).where(Bank.slug == row.bank, Bank.is_active.is_(True))
                     .with_for_update().execution_options(populate_existing=True))
    if bank is None:
        return "missing_value"
    card = db.scalar(select(CreditCard).where(
        CreditCard.bank_id == bank.bank_id, CreditCard.slug == row.slug,
    ).with_for_update().execution_options(populate_existing=True))
    if card is None:
        card = CreditCard(bank=bank, name=row.name, slug=row.slug,
                          payment_network=row.network, is_active=False)
        db.add(card)
        db.flush()
    elif card.payment_network and card.payment_network != row.network:
        return "invalid_format"

    previous = db.scalar(select(CardVersion).where(CardVersion.card_id == card.card_id)
                         .order_by(CardVersion.version_number.desc()).limit(1))
    if previous:
        if previous.source.content_hash == row.digest:
            return "unchanged"
        if row.retrieved_at <= as_utc(previous.observed_at):
            return "outdated_information"

    source = DataSourceService(db).record(DataSourceCreate(
        publisher=bank.name, title=row.name, source_url=row.source_url,
        source_type="product_document" if row.source_url.endswith(".pdf") else "official_website",
        retrieved_at=row.retrieved_at, content_hash=row.digest,
        notes="Manual observation. SHA-256 of normalized fields, not the original document.",
    ))
    version = CardVersionService(db).create_pending(CardVersionCreate(
        card_id=card.card_id, source_id=source.source_id, etl_run_id=run_id,
        observed_at=row.retrieved_at, version_number=previous.version_number + 1 if previous else 1,
    ))
    FinancialProductService(db).record_conditions(version.version_id, conditions(row, source.source_id))
    return "updated" if previous else "inserted"


def load_catalog(db: Session, payload: bytes) -> EtlRun:
    return load_batch(db, extract(payload))


def load_batch(db: Session, batch: Batch) -> EtlRun:
    runs = EtlRunService(db)
    issues = DataQualityIssueService(db)
    with db.begin_nested():
        run = runs.start(EtlRunStart(pipeline_name="banking_catalog", started_at=datetime.now(UTC)))
        errors = [(f"row:{index}", kind) for index, kind in batch.rejected]
        counts = dict(inserted=0, updated=0, unchanged=0)
        for row in batch.rows:
            outcome = stage(db, row, run.run_id)
            if outcome in counts:
                counts[outcome] += 1
            else:
                errors.append((f"{row.bank}/{row.slug}", outcome))
        for reference, kind in errors:
            issues.record(DataQualityIssueCreate(
                run_id=run.run_id, entity_name="credit_cards", record_reference=reference,
                issue_type=kind, severity="error", description="Review catalog observation before retry",
                detected_at=datetime.now(UTC),
            ))
        status = "success"
        if errors:
            status = "partial_success" if sum(counts.values()) else "failed"
        return runs.finish(run.run_id, EtlRunFinish(
            status=status, finished_at=datetime.now(UTC),
            records_processed=len(batch.rows) + len(batch.rejected) + batch.duplicates,
            records_inserted=counts["inserted"], records_updated=counts["updated"],
            records_rejected=len(errors),
            execution_notes=f"unchanged={counts['unchanged']} duplicates={batch.duplicates}",
        ))
