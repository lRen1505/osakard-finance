from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from backend.app.models import CardVersion
from backend.app.repositories.catalog_repository import CatalogRepository
from backend.app.schemas.catalog import CatalogFilters, CatalogItem, CatalogResult, ComparisonResponse
from backend.app.schemas.financial_product import FinancialConditionsResponse

REVIEW_INTERVAL = timedelta(days=90)


def describe(version: CardVersion, at: datetime) -> CatalogItem:
    data = FinancialConditionsResponse.model_validate(version)
    fees = [fee for fee in data.fees if fee.fee_type == "annual_membership"]
    membership = "unknown"
    if len(fees) == 1:
        fee = fees[0]
        if (fee.amount is not None and fee.currency and fee.charge_method == "fixed"
                and fee.percentage_rate is None):
            membership = "free" if fee.amount == 0 else "paid"

    warnings = []
    incomplete = data.effective_from is None or data.effective_to is None
    if incomplete:
        warnings.append("incomplete_effective_dates")
    sources = [data.source]
    for group in (data.rates, data.fees, data.rewards, data.requirements):
        sources.extend(item.source for item in group)
    sources.extend(rule.source for fee in data.fees for rule in fee.waivers)
    if min(data.observed_at, *(s.retrieved_at for s in sources)) < at - REVIEW_INTERVAL:
        warnings.append("review_freshness")
    if membership == "unknown":
        warnings.append("unknown_membership")
    if not data.rates or any(r.min_rate is None or r.max_rate is None for r in data.rates):
        warnings.append("incomplete_rates")
    if any(r.is_referential for r in data.rates):
        warnings.append("referential_rates")
    if not data.rewards:
        warnings.append("unknown_rewards")
    if not data.requirements:
        warnings.append("unknown_requirements")
    if not data.fees or any(f.amount is None and f.percentage_rate is None for f in data.fees):
        warnings.append("incomplete_fees")
    if any(f.waivers for f in data.fees):
        warnings.append("waivers_not_applied")
    return CatalogItem(bank=version.card.bank, card=version.card, conditions=data,
                       membership_notice="Información no disponible" if membership == "unknown" else None,
                       membership=membership, warnings=warnings,
                       validity="incomplete_dates" if incomplete else "within_known_dates")


class CatalogService:
    def __init__(self, db: Session):
        self.repository = CatalogRepository(db)

    def search(self, filters: CatalogFilters) -> CatalogResult:
        at = datetime.now(UTC)
        items = []
        skip = filters.offset
        for version in self.repository.find(at, filters):
            item = describe(version, at)
            if filters.membership and filters.membership != item.membership:
                continue
            if skip:
                skip -= 1
                continue
            items.append(item)
            if len(items) > filters.limit:
                break
        return CatalogResult(as_of=at, items=items[:filters.limit], has_more=len(items) > filters.limit)

    def detail(self, card_id: int) -> CatalogItem | None:
        at = datetime.now(UTC)
        versions = self.repository.find(at, CatalogFilters(), [card_id])
        return describe(versions[0], at) if versions else None

    def compare(self, ids: list[int]) -> ComparisonResponse | None:
        at = datetime.now(UTC)
        versions = self.repository.find(at, CatalogFilters(), ids)
        by_id = {v.card_id: describe(v, at) for v in versions}
        if len(by_id) != len(ids):
            return None
        items = [by_id[key] for key in ids]
        currencies = {f.currency for item in items for f in item.conditions.fees if f.currency}
        currencies.update(r.currency for item in items for r in item.conditions.rates)
        warnings = ["published_conditions_only"]
        if len(currencies) > 1:
            warnings.append("mixed_currencies")
        return ComparisonResponse(as_of=at, items=items, warnings=warnings)
