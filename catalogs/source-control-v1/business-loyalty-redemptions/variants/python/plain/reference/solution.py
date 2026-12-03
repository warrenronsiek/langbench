from dataclasses import dataclass


@dataclass(frozen=True)
class LoyaltyRedemptionAccount:
    settled_points: int
    pending_points: int
    expired_points: int
    requested_points: int
    eligible_merchandise: int
    excluded_charges: int
    coupon_credit: int
    points_per_cent: int
    redemption_cap_bps: int
    minimum_cash: int


def maximum(left: int, right: int) -> int:
    return max(left, right)

def minimum(left: int, right: int) -> int:
    return min(left, right)

def half_up(numerator: int, denominator: int) -> int:
    """Configured monetary rounding: half cents round toward the customer charge."""
    return (2 * numerator + denominator) // (2 * denominator)

def calculate_account(account: LoyaltyRedemptionAccount) -> tuple[int, ...]:
    usable_points = maximum(0,(account.settled_points-account.expired_points))
    eligible_after_coupon = maximum(0,(account.eligible_merchandise-account.coupon_credit))
    gross_due = (eligible_after_coupon+account.excluded_charges)
    ceiling_basis = eligible_after_coupon
    credit_ceiling = minimum(((ceiling_basis*account.redemption_cap_bps)//10000),maximum(0,(gross_due-account.minimum_cash)))
    redemption_cents = minimum((minimum(account.requested_points,usable_points)//account.points_per_cent),credit_ceiling)
    points_reserved = (redemption_cents*account.points_per_cent)
    cash_due = (gross_due-redemption_cents)
    remaining_points = (usable_points-points_reserved)
    return (points_reserved, redemption_cents, cash_due, remaining_points, account.pending_points)

def decode_account(values: list[int]) -> LoyaltyRedemptionAccount:
    return LoyaltyRedemptionAccount(
        settled_points=values[0],
        pending_points=values[1],
        expired_points=values[2],
        requested_points=values[3],
        eligible_merchandise=values[4],
        excluded_charges=values[5],
        coupon_credit=values[6],
        points_per_cent=values[7],
        redemption_cap_bps=values[8],
        minimum_cash=values[9],
    )

def solve(line: str) -> str:
    serialized_fields = list(map(int, line.split()))
    account = decode_account(serialized_fields)
    receipt = calculate_account(account)
    return " ".join(str(amount) for amount in receipt)
