"""Offline extraction and validation. No application imports or network access."""

import hashlib
import json
import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import ClassVar, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

CATALOG = Path(__file__).resolve().parents[1] / "data/catalog/2026-12-16.json"
SOURCES = {
    "bcp": "https://www.viabcp.com/tarjetas/tarjetas-credito",
    "interbank": "https://interbank.pe/tarjetas/tarjetas-credito",
    "bbva": "https://www.bbva.pe/content/dam/public-web/peru/documents/personas/tarjetas/tarjeta-de-credito/membresia-bbva.pdf",
    "scotiabank": "https://www.scotiabank.com.pe/blog/tarjetas/tarjetas-de-credito/membresia-tarjeta-credito",
    "falabella": "https://www.bancofalabella.pe/tarjetas-credito-cmr",
}


def slugify(name: str) -> str:
    folded = unicodedata.normalize("NFKD", name.casefold()).encode("ascii", "ignore").decode()
    return re.sub("[^a-z0-9]+", "-", folded).strip("-")


class Observation(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, frozen=True)
    sources: ClassVar[dict[str, str]] = SOURCES

    bank: str
    name: str = Field(min_length=1, max_length=150)
    network: Literal["Visa", "Mastercard", "American Express"]
    currency: Literal["PEN", "USD"]
    annual_fee: Decimal = Field(ge=0, max_digits=14, decimal_places=2)
    monthly_spend: Decimal | None = Field(default=None, ge=0, max_digits=14, decimal_places=2)
    source_url: str
    locator: str = Field(min_length=1, max_length=200)
    retrieved_at: AwareDatetime

    @field_validator("name", "network", "bank", "currency", mode="before")
    @classmethod
    def normalize(cls, value):
        if isinstance(value, str):
            return " ".join(unicodedata.normalize("NFC", value).split())
        return value

    @field_validator("annual_fee", "monthly_spend", mode="before")
    @classmethod
    def exact_money(cls, value):
        if value is not None and (not isinstance(value, str) or not re.fullmatch(r"[0-9]+(?:[.][0-9]{1,2})?", value)):
            raise ValueError("Expected a decimal string")
        if value is not None and len(value) > 15:
            raise ValueError("Amount too large")
        return None if value is None else Decimal(value).quantize(Decimal("0.01"))

    @model_validator(mode="after")
    def check_origin(self):
        if self.sources.get(self.bank) != self.source_url or not self.slug or len(self.slug) > 150:
            raise ValueError("Unknown source or invalid key")
        if self.retrieved_at > datetime.now(UTC):
            raise ValueError("Future observation")
        if self.monthly_spend is not None and self.currency != "PEN":
            raise ValueError("This import supports PEN spend thresholds only")
        return self

    @property
    def slug(self) -> str:
        return slugify(self.name)

    @property
    def digest(self) -> str:
        # Hash the normalized transcription, never claim a hash of the remote page.
        payload = self.model_dump(mode="json", exclude={"retrieved_at"})
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()


@dataclass(frozen=True)
class Batch:
    rows: tuple[Observation, ...]
    rejected: tuple[tuple[int, str], ...]
    duplicates: int


def extract(payload: bytes, *, model: type[Observation] = Observation) -> Batch:
    records = json.loads(payload.decode("utf-8-sig"))
    if not isinstance(records, list) or not records:
        raise ValueError("Expected a nonempty list")
    groups = defaultdict(list)
    rejected = []
    for index, raw in enumerate(records, 1):
        try:
            row = model.model_validate(raw)
        except ValidationError:
            rejected.append((index, "invalid_format"))
            continue
        groups[row.bank, row.slug].append((index, row))

    rows = []
    duplicates = 0
    for key in sorted(groups):
        group = groups[key]
        if len({row.digest for _, row in group}) > 1:
            rejected.extend((index, "duplicate_record") for index, _ in group)
            continue
        rows.append(max(group, key=lambda pair: pair[1].retrieved_at)[1])
        duplicates += len(group) - 1
    return Batch(tuple(rows), tuple(rejected), duplicates)


if __name__ == "__main__":
    batch = extract(CATALOG.read_bytes())
    print(f"Products={len(batch.rows)} Banks={len({r.bank for r in batch.rows})} "
          f"Duplicates={batch.duplicates} Rejected={batch.rejected}")
    if batch.rejected or batch.duplicates or len(batch.rows) < 25 or {r.bank for r in batch.rows} != set(SOURCES):
        raise SystemExit(1)
