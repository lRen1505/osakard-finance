
from fastapi import FastAPI

app = FastAPI(
    title="Osakard Finance API",
    description="API for credit card comparison and financial analytics.",
    version="0.1.0"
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
