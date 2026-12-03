from dataclasses import dataclass


@dataclass(frozen=True)
class SubscriptionAccount:
    period_start: int
    period_end: int
    service_start: int
    cancellation_effective: int
    notice_received: int
    base_charge: int
    seat_count: int
    included_seats: int
    extra_seat_charge: int
    tax_bps: int
    credit_balance: int


def maximum(left: int, right: int) -> int:
    return max(left, right)

def minimum(left: int, right: int) -> int:
    return min(left, right)

def half_up(numerator: int, denominator: int) -> int:
    """Configured monetary rounding: half cents round toward the customer charge."""
    return (2 * numerator + denominator) // (2 * denominator)

def calculate_account(account: SubscriptionAccount) -> tuple[int, ...]:
    period_days = (account.period_end-account.period_start)
    last_service_day = minimum(account.period_end,account.cancellation_effective)
    first_service_day = maximum(account.period_start,account.service_start)
    service_days = maximum(0,(last_service_day-first_service_day))
    paid_seats = maximum(0,(account.seat_count-account.included_seats))
    base_line = half_up((account.base_charge*service_days),period_days)
    seat_line = half_up(((paid_seats*account.extra_seat_charge)*service_days),period_days)
    invoice_tax = half_up(((base_line+seat_line)*account.tax_bps),10000)
    gross_invoice = ((base_line+seat_line)+invoice_tax)
    credit_used = minimum(account.credit_balance,gross_invoice)
    invoice_due = (gross_invoice-credit_used)
    credit_remaining = (account.credit_balance-credit_used)
    return (service_days, base_line, seat_line, invoice_tax, credit_used, invoice_due, credit_remaining)

def decode_account(values: list[int]) -> SubscriptionAccount:
    return SubscriptionAccount(
        period_start=values[0],
        period_end=values[1],
        service_start=values[2],
        cancellation_effective=values[3],
        notice_received=values[4],
        base_charge=values[5],
        seat_count=values[6],
        included_seats=values[7],
        extra_seat_charge=values[8],
        tax_bps=values[9],
        credit_balance=values[10],
    )

def solve(line: str) -> str:
    serialized_fields = list(map(int, line.split()))
    account = decode_account(serialized_fields)
    receipt = calculate_account(account)
    return " ".join(str(amount) for amount in receipt)
