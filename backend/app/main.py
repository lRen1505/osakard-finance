

from fastapi import FastAPI

from backend.app.api.v1.banks import router as banks_router
from backend.app.api.v1.credit_cards import router as credit_cards_router


app = FastAPI(
    title="Osakard Finance API",
    description="API for credit card comparison and financial analytics.",
    version="0.1.0"
)


# Register routers
app.include_router(
    banks_router,
    prefix="/api/v1"
)

app.include_router(
    credit_cards_router,
    prefix="/api/v1"
)


@app.get("/", tags=["General"])
def root():
    return {
        "project": "Osakard Finance",
        "message": "Welcome to Osakard Finance API",
        "version": "0.1.0"
    }


@app.get("/api/v1/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "service": "osakard-finance-api"
    }
