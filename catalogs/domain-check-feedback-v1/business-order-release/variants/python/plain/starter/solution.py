from dataclasses import dataclass


@dataclass(frozen=True)
class CustomerOrderRelease:
    open_invoices: int
    disputed_invoices: int
    posted_credit_memos: int
    unapplied_cash: int
    pending_payment: int
    credit_limit: int
    merchandise_charge: int
    tax_charge: int
    shipping_charge: int
    captured_deposit: int
    cancelled: int
    manual_hold: int
    prepaid_account: int


def maximum(left: int, right: int) -> int:
    return max(left, right)

def minimum(left: int, right: int) -> int:
    return min(left, right)

def half_up(numerator: int, denominator: int) -> int:
    """Configured monetary rounding: half cents round toward the customer charge."""
    return (2 * numerator + denominator) // (2 * denominator)

def calculate_account(account: CustomerOrderRelease) -> tuple[int, ...]:
    posted_exposure = maximum(0,((((account.open_invoices-account.disputed_invoices)-account.posted_credit_memos)-account.unapplied_cash)-account.pending_payment))
    credit_headroom = maximum(0,(account.credit_limit-posted_exposure))
    order_funding = maximum(0,(((account.merchandise_charge+account.tax_charge)+account.shipping_charge)-account.captured_deposit))
    finance_clear = (1 if ((order_funding==0) or ((account.prepaid_account==0) and (order_funding<=credit_headroom))) else 0)
    release = (1 if ((account.cancelled==0) and (account.manual_hold==0) and finance_clear) else 0)
    shortfall = maximum(0,(order_funding-credit_headroom))
    return (posted_exposure, credit_headroom, order_funding, release, shortfall)

def decode_account(values: list[int]) -> CustomerOrderRelease:
    return CustomerOrderRelease(
        open_invoices=values[0],
        disputed_invoices=values[1],
        posted_credit_memos=values[2],
        unapplied_cash=values[3],
        pending_payment=values[4],
        credit_limit=values[5],
        merchandise_charge=values[6],
        tax_charge=values[7],
        shipping_charge=values[8],
        captured_deposit=values[9],
        cancelled=values[10],
        manual_hold=values[11],
        prepaid_account=values[12],
    )

def solve(line: str) -> str:
    serialized_fields = list(map(int, line.split()))
    account = decode_account(serialized_fields)
    receipt = calculate_account(account)
    return " ".join(str(amount) for amount in receipt)
