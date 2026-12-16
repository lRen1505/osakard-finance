from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

RecordCount = Annotated[int, Field(ge=0, le=2147483647)]


class EtlRunStart(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    pipeline_name: str = Field(min_length=1, max_length=100)
    started_at: AwareDatetime


class EtlRunFinish(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["success", "partial_success", "failed"]
    finished_at: AwareDatetime
    records_processed: RecordCount
    records_inserted: RecordCount
    records_updated: RecordCount
    records_rejected: RecordCount
    execution_notes: str | None = None
