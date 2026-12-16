from datetime import UTC, date, datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, AnyHttpUrl, AwareDatetime, BaseModel, ConfigDict, Field, field_validator


def as_utc(value: datetime) -> datetime:
    # SQLite strips the timezone from timestamps stored in UTC.
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


UtcTimestamp = Annotated[datetime, AfterValidator(as_utc)]

SourceType = Literal[
    "official_website", "bank_tariff", "product_document", "sbs", "other_official_source"
]


class DataSourceCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    source_type: SourceType
    publisher: str = Field(min_length=1, max_length=150)
    title: str | None = None
    source_url: AnyHttpUrl
    retrieved_at: AwareDatetime
    published_date: date | None = None
    content_hash: str | None = Field(default=None, pattern=r"^[a-fA-F0-9]{64}$")
    notes: str | None = None

    @field_validator("source_url")
    @classmethod
    def reject_credentials(cls, value: AnyHttpUrl) -> AnyHttpUrl:
        if value.username or value.password:
            raise ValueError("Source URLs must not contain credentials")
        return value


class DataSourceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    source_id: int
    source_type: SourceType
    publisher: str
    title: str | None
    source_url: str
    retrieved_at: UtcTimestamp
    published_date: date | None
