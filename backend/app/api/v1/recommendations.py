from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from backend.app.db.database import get_db
from backend.app.schemas.error import ErrorResponse
from backend.app.schemas.recommendation import RecommendationRequest, RecommendationResponse
from backend.app.services.recommendation_service import RecommendationService
from backend.app.services.simulation_service import InvalidCategory

router = APIRouter(tags=["Recommendations"])


@router.post(
    "/recommendations",
    response_model=RecommendationResponse,
    summary="Rank up to three published cards or abstain",
    description="Temporary profile in PEN. Estimated net benefit, preference matches, "
                "lower costs and card ID determine order. Bank approval is never guaranteed.",
    responses={400: {"model": ErrorResponse, "description": "Unknown or inactive category"}},
)
def recommend_cards(profile: RecommendationRequest, response: Response,
                    db: Session = Depends(get_db)) -> RecommendationResponse:
    response.headers["Cache-Control"] = "no-store"
    try:
        return RecommendationService(db).recommend(profile)
    except InvalidCategory as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
