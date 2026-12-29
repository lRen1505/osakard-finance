from decimal import Decimal
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from backend.app.schemas.card_version import CardVersionResponse, Identifier
from backend.app.schemas.data_source import DataSourceResponse

Money = Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)]
Rate = Annotated[Decimal, Field(ge=0, max_digits=9, decimal_places=4)]
RewardRate = Annotated[Decimal, Field(ge=0, max_digits=12, decimal_places=6)]
Currency = Literal["PEN", "USD"]
Label = Annotated[str, Field(min_length=1, max_length=30)]
Description = Annotated[str, Field(min_length=1)]


class FinancialRecord(BaseModel):
    model_config = ConfigDict(from_attributes=True, extra="forbid", str_strip_whitespace=True)


class SpendingCategoryCreate(FinancialRecord):
    name: str = Field(min_length=1, max_length=80)
    description: str | None = None


class SpendingCategoryResponse(SpendingCategoryCreate):
    category_id: int
    is_active: bool


class SourcedRecord(FinancialRecord):
    source_id: Identifier


class InterestRateCreate(SourcedRecord):
    rate_type: str = Field(min_length=1, max_length=20)
    transaction_type: str = Field(min_length=1, max_length=50)
    currency: Currency
    min_rate: Rate | None = None
    max_rate: Rate | None = None
    is_referential: bool
    conditions: str | None = None
    source_locator: str | None = None

    @model_validator(mode="after")
    def validate_range(self) -> Self:
        if self.min_rate is not None and self.max_rate is not None and self.min_rate > self.max_rate:
            raise ValueError("Minimum rate exceeds maximum rate")
        return self


class InterestRateResponse(InterestRateCreate):
    rate_id: int
    source: DataSourceResponse


class WaiverRuleCreate(SourcedRecord):
    rule_type: Literal[
        "minimum_monthly_spend", "minimum_annual_spend", "minimum_transactions",
        "recurring_monthly_purchase", "other",
    ]
    minimum_amount: Money | None = None
    minimum_transactions: int | None = Field(default=None, ge=0, le=2147483647)
    evaluation_period: Label | None = None
    currency: Currency | None = None
    description: Description
    is_machine_evaluable: bool = False

    @model_validator(mode="after")
    def check_automation(self) -> Self:
        if not self.is_machine_evaluable:
            return self
        if self.rule_type in ("minimum_monthly_spend", "minimum_annual_spend"):
            if self.minimum_amount is None or self.currency is None:
                raise ValueError("Spend rules require an amount and currency")
        elif self.rule_type == "other" or self.minimum_transactions is None or not self.evaluation_period:
            raise ValueError("Automated rules require a known threshold and period")
        return self


class WaiverRuleResponse(WaiverRuleCreate):
    waiver_id: int
    source: DataSourceResponse


class FeeFields(SourcedRecord):
    fee_type: Literal[
        "annual_membership", "insurance", "cash_advance_fee", "foreign_transaction_fee", "other"
    ]
    amount: Money | None = None
    percentage_rate: Rate | None = None
    currency: Currency | None = None
    frequency: Label
    charge_method: Label
    calculation_basis: str | None = None
    maximum_amount: Money | None = None
    conditions: str | None = None
    source_locator: str | None = None


class CardFeeCreate(FeeFields):
    no_waiver_verified: bool = Field(default=False, strict=True)
    waivers: list[WaiverRuleCreate] = Field(default_factory=list)


    @model_validator(mode="after")
    def validate_waiver_evidence(self) -> Self:
        if self.no_waiver_verified and (self.waivers or not self.source_locator):
            raise ValueError("Confirmed absence requires a source locator and no waiver rules")
        return self


class CardFeeResponse(FeeFields):
    no_waiver_verified: bool = False
    fee_id: int
    source: DataSourceResponse
    waivers: list[WaiverRuleResponse]


class RewardFields(SourcedRecord):
    reward_type: Literal["cashback", "points", "miles", "discount", "other"]
    reward_rate: RewardRate | None = None
    reward_unit: Label | None = None
    maximum_reward: Money | None = None
    cap_period: Label | None = None
    category_scope: Label
    conditions: str | None = None
    exclusions: str | None = None
    is_machine_evaluable: bool = False
    source_locator: str | None = None

    @model_validator(mode="after")
    def check_automation(self) -> Self:
        if self.is_machine_evaluable:
            if self.reward_rate is None or not self.reward_unit:
                raise ValueError("Automated rewards require a rate and unit")
            if self.maximum_reward is not None and not self.cap_period:
                raise ValueError("A reward cap requires its period")
        return self


class CardRewardCreate(RewardFields):
    category_ids: list[Identifier] = Field(default_factory=list)

    @model_validator(mode="after")
    def unique_categories(self) -> Self:
        if len(set(self.category_ids)) != len(self.category_ids):
            raise ValueError("Duplicate category")
        return self


class CardRewardResponse(RewardFields):
    reward_id: int
    source: DataSourceResponse
    categories: list[SpendingCategoryResponse]


class CardRequirementCreate(SourcedRecord):
    requirement_type: Literal[
        "minimum_income", "minimum_age", "employment", "credit_evaluation", "documentation", "other"
    ]
    minimum_income: Money | None = None
    currency: Currency | None = None
    minimum_age: int | None = Field(default=None, ge=0, le=32767)
    description: Description


class CardRequirementResponse(CardRequirementCreate):
    requirement_id: int
    source: DataSourceResponse


class FinancialConditionsCreate(FinancialRecord):
    rates: list[InterestRateCreate] = Field(default_factory=list)
    fees: list[CardFeeCreate] = Field(default_factory=list)
    rewards: list[CardRewardCreate] = Field(default_factory=list)
    requirements: list[CardRequirementCreate] = Field(default_factory=list)


class FinancialConditionsResponse(CardVersionResponse):
    rates: list[InterestRateResponse]
    fees: list[CardFeeResponse]
    rewards: list[CardRewardResponse]
    requirements: list[CardRequirementResponse]
