from dataclasses import dataclass


@dataclass(frozen=True)
class WarehousePromise:
    physical_on_hand: int
    quality_quarantine: int
    committed_orders: int
    confirmed_receipt: int
    unconfirmed_receipt: int
    requested_quantity: int
    accepts_partial: int
    receipt_due_day: int
    promised_ship_day: int


def maximum(left: int, right: int) -> int:
    return max(left, right)

def minimum(left: int, right: int) -> int:
    return min(left, right)

def half_up(numerator: int, denominator: int) -> int:
    """Configured monetary rounding: half cents round toward the customer charge."""
    return (2 * numerator + denominator) // (2 * denominator)

def calculate_account(account: WarehousePromise) -> tuple[int, ...]:
    eligible_receipt = (account.confirmed_receipt if (account.receipt_due_day<=account.promised_ship_day) else 0)
    usable_now = ((account.physical_on_hand-account.quality_quarantine)-account.committed_orders)
    available_quantity = maximum(0,(usable_now+eligible_receipt))
    promised_quantity = (minimum(account.requested_quantity,available_quantity) if account.accepts_partial else (account.requested_quantity if (account.requested_quantity<=available_quantity) else 0))
    backordered_quantity = (account.requested_quantity-promised_quantity)
    remaining_availability = (available_quantity-promised_quantity)
    return (available_quantity, promised_quantity, backordered_quantity, remaining_availability)

def decode_account(values: list[int]) -> WarehousePromise:
    return WarehousePromise(
        physical_on_hand=values[0],
        quality_quarantine=values[1],
        committed_orders=values[2],
        confirmed_receipt=values[3],
        unconfirmed_receipt=values[4],
        requested_quantity=values[5],
        accepts_partial=values[6],
        receipt_due_day=values[7],
        promised_ship_day=values[8],
    )

def solve(line: str) -> str:
    serialized_fields = list(map(int, line.split()))
    account = decode_account(serialized_fields)
    receipt = calculate_account(account)
    return " ".join(str(amount) for amount in receipt)
