from datetime import datetime
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from backend.app.schemas.bank import BankResponse
from backend.app.schemas.card_version import Identifier
from backend.app.schemas.credit_card import CreditCardResponse
from backend.app.schemas.financial_product import Currency, FinancialConditionsResponse, Money


class CatalogFilters(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    q: str | None = Field(None, min_length=1, max_length=150, description="Literal card name search")
    bank_id: Identifier | None = None
    reward_type: Literal["cashback", "points", "miles", "discount", "other"] | None = None
    membership: Literal["free", "paid", "unknown"] | None = None
    fee_type: Literal["annual_membership", "insurance", "cash_advance_fee",
                      "foreign_transaction_fee", "other"] | None = None
    currency: Currency | None = None
    max_amount: Money | None = Field(None, description="Maximum fixed fee in the selected currency")
    limit: int = Field(20, ge=1, le=100)
    offset: int = Field(0, ge=0, le=2147483647)

    @model_validator(mode="after")
    def validate_cost(self) -> Self:
        if self.max_amount is not None and not (self.currency and self.fee_type):
            raise ValueError("max_amount requires currency and fee_type")
        if self.currency and not self.fee_type:
            raise ValueError("currency requires fee_type")
        return self


class ComparisonRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    card_ids: list[Annotated[Identifier, Field(strict=True)]] = Field(min_length=2, max_length=3)

    @model_validator(mode="after")
    def unique(self) -> Self:
        if len(set(self.card_ids)) != len(self.card_ids):
            raise ValueError("Choose different cards")
        return self


class CatalogItem(BaseModel):
    bank: BankResponse
    card: CreditCardResponse
    conditions: FinancialConditionsResponse
    membership: Literal["free", "paid", "unknown"]
    membership_notice: str | None
    validity: Literal["within_known_dates", "incomplete_dates"]
    warnings: list[str]


class CatalogResult(BaseModel):
    as_of: datetime
    items: list[CatalogItem]
    has_more: bool


class ComparisonResponse(BaseModel):
    as_of: datetime
    items: list[CatalogItem]
    warnings: list[str]
