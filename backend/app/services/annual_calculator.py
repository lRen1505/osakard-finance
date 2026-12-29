"""Deterministic PEN estimates. Inputs must come from reviewed publications."""

from decimal import Decimal, ROUND_HALF_UP, localcontext

from backend.app.schemas.financial_product import CardFeeResponse, FinancialConditionsResponse
from backend.app.schemas.simulation import AnnualEstimate, SpendingProfile

ZERO = Decimal("0.00")
CENT = Decimal("0.01")


def waiver(fee: CardFeeResponse, monthly: Decimal, transactions: int | None) -> bool | None:
    if not fee.waivers:
        return False if fee.no_waiver_verified or fee.amount == 0 else None
    if len(fee.waivers) != 1:
        return None
    rule = fee.waivers[0]
    if not rule.is_machine_evaluable:
        return None
    if rule.rule_type in ("minimum_monthly_spend", "minimum_annual_spend"):
        if rule.currency != "PEN" or rule.minimum_amount is None or rule.minimum_transactions is not None:
            return None
        annual = rule.rule_type == "minimum_annual_spend"
        if rule.evaluation_period not in (None, "annual" if annual else "monthly"):
            return None
        return monthly * (12 if annual else 1) >= rule.minimum_amount
    if rule.rule_type in ("minimum_transactions", "recurring_monthly_purchase"):
        if transactions is None or rule.minimum_transactions is None or rule.minimum_amount is not None:
            return None
        if rule.evaluation_period == "monthly":
            return transactions >= rule.minimum_transactions
        if rule.evaluation_period == "annual" and rule.rule_type == "minimum_transactions":
            return transactions * 12 >= rule.minimum_transactions
    return None


def fixed_cost(fee: CardFeeResponse, monthly: Decimal,
               transactions: int | None) -> tuple[Decimal | None, bool | None]:
    if (fee.currency != "PEN" or fee.charge_method != "fixed" or fee.amount is None
            or fee.percentage_rate is not None or fee.conditions or fee.calculation_basis
            or fee.maximum_amount is not None or fee.frequency not in ("annual", "monthly")
            or (fee.fee_type == "annual_membership" and fee.frequency != "annual")):
        return None, None
    waived = waiver(fee, monthly, transactions)
    if waived is None:
        return None, None
    return (ZERO if waived else fee.amount * (12 if fee.frequency == "monthly" else 1)), waived


def cashback(data: FinancialConditionsResponse, spending: dict[int | None, Decimal]) -> Decimal | None:
    total = ZERO
    covered = set()
    for reward in data.rewards:
        if reward.reward_type != "cashback":
            continue
        if (not reward.is_machine_evaluable or reward.reward_unit != "percentage"
                or reward.reward_rate is None or reward.reward_rate > 100
                or reward.exclusions or reward.conditions):
            return None
        if reward.category_scope == "all" and not reward.categories:
            eligible = set(spending)
        elif reward.category_scope in ("specific", "excluded") and reward.categories:
            if spending.get(None, ZERO) or any(not c.is_active for c in reward.categories):
                return None
            categories = {c.category_id for c in reward.categories}
            eligible = (categories.intersection(spending) if reward.category_scope == "specific"
                        else set(spending).difference(categories))
        else:
            return None
        if covered.intersection(eligible):
            return None
        covered.update(eligible)
        base = sum((spending[key] for key in eligible), ZERO)
        monthly = base * reward.reward_rate / 100
        cap = reward.maximum_reward
        if cap is None and reward.cap_period == "unlimited":
            total += monthly * 12
        elif cap is not None and reward.cap_period == "monthly":
            total += min(monthly, cap) * 12
        elif cap is not None and reward.cap_period == "annual":
            total += min(monthly * 12, cap)
        else:
            return None
    return total.quantize(CENT, rounding=ROUND_HALF_UP)


def calculate(profile: SpendingProfile, data: FinancialConditionsResponse, *,
              fees_verified: bool, cashback_verified: bool) -> AnnualEstimate:
    with localcontext() as context:
        context.prec = 40
        spending = {s.category_id: Decimal(s.amount) for s in profile.monthly_spending}
        monthly = sum(spending.values(), ZERO)
        warnings = []
        membership = waived = other = benefit = None
        if fees_verified:
            members = [fee for fee in data.fees if fee.fee_type == "annual_membership"]
            if len(members) == 1:
                membership, waived = fixed_cost(members[0], monthly, profile.monthly_transactions)
            costs = [fixed_cost(fee, monthly, profile.monthly_transactions)[0]
                     for fee in data.fees if fee.fee_type != "annual_membership"]
            if None not in costs:
                other = sum(costs, ZERO)
        else:
            warnings.append("unverified_fee_coverage")
        if membership is None:
            warnings.append("unknown_applicable_membership")
        if other is None:
            warnings.append("unknown_other_costs")
        costs_total = membership + other if membership is not None and other is not None else None
        if cashback_verified:
            benefit = cashback(data, spending)
        if benefit is None:
            warnings.append("unknown_cashback")
        net = None
        if profile.payment_mode == "financed":
            warnings.append("financing_not_modeled")
            benefit = membership = other = costs_total = waived = None
        elif benefit is not None and costs_total is not None:
            net = benefit - costs_total
        return AnnualEstimate(annual_spend=monthly * 12, cashback=benefit, membership=membership,
                              waived=waived, other_costs=other, annual_costs=costs_total,
                              net_benefit=net, warnings=warnings)
