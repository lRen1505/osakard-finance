from datetime import date
from typing import Annotated, Literal, Self

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator

from backend.app.api.constants import MAX_BIGINT
from backend.app.schemas.data_source import DataSourceResponse, UtcTimestamp

Identifier = Annotated[int, Field(gt=0, le=MAX_BIGINT)]


class CardVersionCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    card_id: Identifier
    source_id: Identifier
    etl_run_id: Identifier | None = None
    version_number: int = Field(gt=0, le=2147483647)
    observed_at: AwareDatetime
    effective_from: date | None = None
    effective_to: date | None = None

    @model_validator(mode="after")
    def check_dates(self) -> Self:
        if self.effective_from and self.effective_to and self.effective_to < self.effective_from:
            raise ValueError("The effective date range is reversed")
        return self


class CardVersionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    version_id: int
    card_id: int
    source_id: int
    version_number: int
    observed_at: UtcTimestamp
    published_at: UtcTimestamp
    effective_from: date | None
    effective_to: date | None
    validation_status: Literal["published"]
    source: DataSourceResponse
