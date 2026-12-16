from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session

from backend.app.api.constants import MAX_BIGINT
from backend.app.db.database import get_db
from backend.app.models import CardVersion, DataSource, SpendingCategory
from backend.app.schemas.card_version import CardVersionResponse
from backend.app.schemas.data_source import DataSourceResponse
from backend.app.schemas.error import ErrorResponse
from backend.app.schemas.financial_product import FinancialConditionsResponse, SpendingCategoryResponse
from backend.app.services.card_version_service import CardVersionService
from backend.app.services.data_source_service import DataSourceService
from backend.app.services.financial_product_service import FinancialProductService

router = APIRouter(tags=["Financial data"])


@router.get(
    "/credit-cards/{card_id}/versions/current",
    response_model=CardVersionResponse,
    summary="Get the current published version of a card",
    description=(
        "Return the version and its primary source for an active card and bank. "
        "Known effective dates are inclusive in Peru. Null dates are unknown."
    ),
    responses={404: {"model": ErrorResponse, "description": "No current publication"}},
)
def get_current_version(
    card_id: int = Path(..., gt=0, le=MAX_BIGINT, description="Credit card ID"),
    db: Session = Depends(get_db),
) -> CardVersion:
    version = CardVersionService(db).get_current(card_id)
    if version is None:
        raise HTTPException(status_code=404, detail="Published card version not found")
    return version


@router.get(
    "/data-sources/{source_id}",
    response_model=DataSourceResponse,
    summary="Get the public evidence for a financial source",
    description="Return a source only while it supports a visible card version.",
    responses={404: {"model": ErrorResponse, "description": "No visible source"}},
)
def get_data_source(
    source_id: int = Path(..., gt=0, le=MAX_BIGINT, description="Source observation ID"),
    db: Session = Depends(get_db),
) -> DataSource:
    source = DataSourceService(db).get_public(source_id)
    if source is None:
        raise HTTPException(status_code=404, detail="Data source not found")
    return source


@router.get(
    "/credit-cards/{card_id}/financial-conditions",
    response_model=FinancialConditionsResponse,
    summary="Get current financial conditions and their sources",
    description="Only visible publications qualify. Unknown amounts are null. Decimals are strings.",
    responses={404: {"model": ErrorResponse, "description": "No current publication"}},
)
def get_financial_conditions(
    card_id: int = Path(..., gt=0, le=MAX_BIGINT, description="Credit card ID"),
    db: Session = Depends(get_db),
) -> CardVersion:
    version = FinancialProductService(db).current(card_id)
    if version is None:
        raise HTTPException(status_code=404, detail="Published card version not found")
    return version


@router.get(
    "/spending-categories/",
    response_model=list[SpendingCategoryResponse],
    summary="List active spending categories in name order",
)
def get_spending_categories(db: Session = Depends(get_db)) -> list[SpendingCategory]:
    return FinancialProductService(db).active_categories()
