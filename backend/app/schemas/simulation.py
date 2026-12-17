from decimal import Decimal
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from backend.app.schemas.card_version import Identifier
from backend.app.schemas.catalog import CatalogItem


class Spending(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category_id: Annotated[Identifier, Field(strict=True)] | None = None
    amount: str = Field(pattern=r"^(0|[1-9][0-9]{0,11})(\.[0-9]{1,2})?$",
                        description="Monthly eligible spending in PEN, decimal string")


class SpendingProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")

    payment_mode: Literal["full", "financed"]
    currency: Literal["PEN"]
    monthly_spending: list[Spending] = Field(min_length=1, max_length=100)
    monthly_transactions: int | None = Field(None, strict=True, ge=0, le=1_000_000)

    @model_validator(mode="after")
    def validate_profile(self) -> Self:
        keys = [s.category_id for s in self.monthly_spending]
        if len(set(keys)) != len(keys):
            raise ValueError("Use one amount per category")
        if self.monthly_transactions is not None:
            positive = sum(Decimal(s.amount) > 0 for s in self.monthly_spending)
            if self.monthly_transactions < positive or (not positive and self.monthly_transactions):
                raise ValueError("Inconsistent transaction count")
        return self


class AnnualRequest(SpendingProfile):
    card_id: Annotated[Identifier, Field(strict=True)]


class AnnualEstimate(BaseModel):
    annual_spend: Decimal
    cashback: Decimal | None
    membership: Decimal | None
    waived: bool | None
    other_costs: Decimal | None
    annual_costs: Decimal | None
    net_benefit: Decimal | None
    warnings: list[str]


class AnnualResponse(BaseModel):
    product: CatalogItem
    currency: Literal["PEN"] = "PEN"
    fees_verified: bool
    cashback_verified: bool
    assumptions: list[str]
    estimate: AnnualEstimate
