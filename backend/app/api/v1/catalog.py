from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.app.db.database import get_db
from backend.app.schemas.card_version import Identifier
from backend.app.schemas.catalog import (
    CatalogFilters, CatalogItem, CatalogResult, ComparisonRequest, ComparisonResponse,
)
from backend.app.schemas.error import ErrorResponse
from backend.app.services.catalog_service import CatalogService

router = APIRouter(tags=["Catalog"])
NOT_FOUND = {404: {"model": ErrorResponse, "description": "No visible publication for selection"}}


@router.get("/catalog/cards", response_model=CatalogResult,
            summary="Search published cards with current financial conditions",
            description="Membership uses the base fee before waivers. Unknown amounts never match a cap.")
def search_cards(filters: Annotated[CatalogFilters, Query()],
                 db: Session = Depends(get_db)) -> CatalogResult:
    return CatalogService(db).search(filters)


@router.get("/catalog/cards/{card_id}", response_model=CatalogItem, responses=NOT_FOUND,
            summary="Get financial details, dates, warnings and sources")
def get_card_details(card_id: Identifier, db: Session = Depends(get_db)) -> CatalogItem:
    item = CatalogService(db).detail(card_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Published card not found")
    return item


@router.post("/comparisons", response_model=ComparisonResponse, responses=NOT_FOUND,
             summary="Compare two or three distinct published cards in selection order",
             description="Read only. No conversion, ranking, or assumption that missing fees are zero.")
def compare_cards(selection: ComparisonRequest, db: Session = Depends(get_db)) -> ComparisonResponse:
    result = CatalogService(db).compare(selection.card_ids)
    if result is None:
        raise HTTPException(status_code=404, detail="Selection unavailable")
    return result
