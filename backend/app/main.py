

from fastapi import FastAPI

from backend.app.api.v1.banks import router as banks_router
from backend.app.api.v1.catalog import router as catalog_router
from backend.app.api.v1.credit_cards import router as credit_cards_router
from backend.app.api.v1.financial_data import router as financial_data_router
from backend.app.api.v1.recommendations import router as recommendations_router
from backend.app.api.v1.simulations import router as simulations_router
from backend.app.schemas.health import HealthResponse


app = FastAPI(
    title="Osakard Finance API",
    description="API for credit card comparison and financial analytics.",
    version="0.1.0",
    openapi_tags=[
        {"name": "Banks", "description": "Browse active banks."},
        {"name": "Catalog", "description": "Search and compare published financial conditions."},
        {"name": "Credit Cards", "description": "Browse active cards from active banks."},
        {"name": "Health", "description": "Check API availability."},
        {"name": "Financial data", "description": "Published versions and sources."},
    ],
)


# Register routers
app.include_router(recommendations_router, prefix="/api/v1")
app.include_router(simulations_router, prefix="/api/v1")
app.include_router(catalog_router, prefix="/api/v1")
app.include_router(financial_data_router, prefix="/api/v1")
app.include_router(
    banks_router,
    prefix="/api/v1"
)

app.include_router(
    credit_cards_router,
    prefix="/api/v1"
)


@app.get(
    "/",
    tags=["General"],
    summary="Get API information",
    description="Return the project name, welcome message and API version.",
)
def root():
    return {
        "project": "Osakard Finance",
        "message": "Welcome to Osakard Finance API",
        "version": "0.1.0"
    }


@app.get(
    "/api/v1/health",
    tags=["Health"],
    response_model=HealthResponse,
    summary="Check API health",
    description="Check that the API responds without probing database connectivity.",
)
def health_check():
    return {
        "status": "ok",
        "service": "osakard-finance-api"
    }
