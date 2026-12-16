from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from backend.app.schemas.card_version import Identifier


class DataQualityIssueCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    run_id: Identifier
    entity_name: str = Field(min_length=1, max_length=100)
    record_reference: str | None = None
    issue_type: Literal[
        "missing_value", "duplicate_record", "invalid_format", "inconsistent_rate",
        "outdated_information", "missing_source", "unsupported_condition",
    ]
    severity: str = Field(min_length=1, max_length=20)
    description: str = Field(min_length=1)
    detected_at: AwareDatetime
