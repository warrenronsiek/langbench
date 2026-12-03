from dataclasses import dataclass


@dataclass(frozen=True)
class TransferredWarrantyClaim:
    delivery_day: int
    transfer_day: int
    claim_day: int
    base_days: int
    extension_days: int
    delivery_odometer: int
    transfer_odometer: int
    claim_odometer: int
    base_distance: int
    extension_distance: int
    transfer_allowed: int
    claim_amount: int
    deductible: int


def maximum(left: int, right: int) -> int:
    return max(left, right)

def minimum(left: int, right: int) -> int:
    return min(left, right)

def half_up(numerator: int, denominator: int) -> int:
    """Configured monetary rounding: half cents round toward the customer charge."""
    return (2 * numerator + denominator) // (2 * denominator)

def calculate_account(account: TransferredWarrantyClaim) -> tuple[int, ...]:
    coverage_origin_day = (account.transfer_day if (account.transfer_day>0) else account.delivery_day)
    coverage_origin_odometer = (account.transfer_odometer if (account.transfer_day>0) else account.delivery_odometer)
    coverage_end_day = ((coverage_origin_day+account.base_days)+account.extension_days)
    maximum_odometer = ((coverage_origin_odometer+account.base_distance)+account.extension_distance)
    permitted_transfer = (1 if ((account.transfer_day==0) or (account.transfer_allowed==1)) else 0)
    eligible = (1 if ((account.claim_day>=account.delivery_day) and (account.claim_day<=coverage_end_day) and (account.claim_odometer>=account.delivery_odometer) and (account.claim_odometer<=maximum_odometer) and permitted_transfer) else 0)
    remaining_days = maximum(0,(coverage_end_day-account.claim_day))
    remaining_distance = maximum(0,(maximum_odometer-account.claim_odometer))
    payout = (maximum(0,(account.claim_amount-account.deductible)) if eligible else 0)
    return (eligible, remaining_days, remaining_distance, payout)

def decode_account(values: list[int]) -> TransferredWarrantyClaim:
    return TransferredWarrantyClaim(
        delivery_day=values[0],
        transfer_day=values[1],
        claim_day=values[2],
        base_days=values[3],
        extension_days=values[4],
        delivery_odometer=values[5],
        transfer_odometer=values[6],
        claim_odometer=values[7],
        base_distance=values[8],
        extension_distance=values[9],
        transfer_allowed=values[10],
        claim_amount=values[11],
        deductible=values[12],
    )

def solve(line: str) -> str:
    serialized_fields = list(map(int, line.split()))
    account = decode_account(serialized_fields)
    receipt = calculate_account(account)
    return " ".join(str(amount) for amount in receipt)
