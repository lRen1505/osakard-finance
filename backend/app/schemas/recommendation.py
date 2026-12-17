from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal, Self

from pydantic import BaseModel, Field, model_validator

from backend.app.schemas.simulation import AnnualResponse, SpendingProfile

Income = Annotated[str, Field(pattern=r"^(0|[1-9][0-9]{0,11})(\.[0-9]{1,2})?$")]
Preference = Literal["cashback", "points", "miles", "discount", "no_membership"]


class RecommendationRequest(SpendingProfile):
    income_min: Income = Field(description="Lower bound of monthly income in PEN")
    income_max: Income = Field(description="Upper bound of monthly income in PEN")
    age: int | None = Field(None, ge=0, le=120, strict=True)
    preferences: list[Preference] = Field(default_factory=list, max_length=5)

    @model_validator(mode="after")
    def validate_range(self) -> Self:
        if Decimal(self.income_min) > Decimal(self.income_max):
            raise ValueError("Invalid income range")
        if len(set(self.preferences)) != len(self.preferences):
            raise ValueError("Duplicate preference")
        return self


class Alternative(BaseModel):
    rank: int = Field(ge=1, le=3)
    simulation: AnnualResponse
    matched_preferences: list[Preference]
    reasons: list[str]


class RecommendationResponse(BaseModel):
    as_of: datetime
    status: Literal["ranked", "abstained"]
    alternatives: list[Alternative] = Field(max_length=3)
    exclusions: dict[str, int]
    notices: list[str]
    disclaimer: str = "La recomendación es informativa y no garantiza la aprobación bancaria."
