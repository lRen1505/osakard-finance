from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.api.profile_route import ProfileRoute
from backend.app.db.database import get_db
from backend.app.schemas.error import ErrorResponse
from backend.app.schemas.simulation import AnnualRequest, AnnualResponse
from backend.app.services.simulation_service import InvalidCategory, SimulationService

router = APIRouter(tags=["Simulations"], route_class=ProfileRoute)


@router.post(
    "/simulations/annual",
    response_model=AnnualResponse,
    summary="Estimate annual cashback and costs for full monthly payment",
    description="Uses published terms only. Unknown amounts remain null. No profile is saved.",
    responses={
        400: {"model": ErrorResponse, "description": "Unknown or inactive category"},
        404: {"model": ErrorResponse, "description": "No visible publication"},
    },
)
def simulate_annual(profile: AnnualRequest, db: Session = Depends(get_db)) -> AnnualResponse:
    try:
        result = SimulationService(db).annual(profile)
    except InvalidCategory as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if result is None:
        raise HTTPException(status_code=404, detail="Published card not found")
    return result
