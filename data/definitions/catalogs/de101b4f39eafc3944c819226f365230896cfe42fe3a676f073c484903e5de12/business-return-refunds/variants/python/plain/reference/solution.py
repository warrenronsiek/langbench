from dataclasses import dataclass


@dataclass(frozen=True)
class OriginalReturnInvoice:
    purchased_quantity: int
    returned_before: int
    requested_return: int
    original_merchandise_charge: int
    original_tax_charge: int
    restocking_bps: int
    defective: int
    original_shipping_charge: int


def maximum(left: int, right: int) -> int:
    return max(left, right)

def minimum(left: int, right: int) -> int:
    return min(left, right)

def half_up(numerator: int, denominator: int) -> int:
    """Configured monetary rounding: half cents round toward the customer charge."""
    return (2 * numerator + denominator) // (2 * denominator)

def calculate_account(account: OriginalReturnInvoice) -> tuple[int, ...]:
    accepted_quantity = minimum(account.requested_return,(account.purchased_quantity-account.returned_before))
    returned_after = (account.returned_before+accepted_quantity)
    merchandise_credit = (((account.original_merchandise_charge*returned_after)//account.purchased_quantity)-((account.original_merchandise_charge*account.returned_before)//account.purchased_quantity))
    tax_credit = (((account.original_tax_charge*returned_after)//account.purchased_quantity)-((account.original_tax_charge*account.returned_before)//account.purchased_quantity))
    restocking_fee = (0 if account.defective else ((merchandise_credit*account.restocking_bps)//10000))
    shipping_credit = (account.original_shipping_charge if (account.defective and (accepted_quantity>0) and (returned_after==account.purchased_quantity)) else 0)
    customer_refund = (((merchandise_credit+tax_credit)-restocking_fee)+shipping_credit)
    return (accepted_quantity, merchandise_credit, tax_credit, restocking_fee, shipping_credit, customer_refund)

def decode_account(values: list[int]) -> OriginalReturnInvoice:
    return OriginalReturnInvoice(
        purchased_quantity=values[0],
        returned_before=values[1],
        requested_return=values[2],
        original_merchandise_charge=values[3],
        original_tax_charge=values[4],
        restocking_bps=values[5],
        defective=values[6],
        original_shipping_charge=values[7],
    )

def solve(line: str) -> str:
    serialized_fields = list(map(int, line.split()))
    account = decode_account(serialized_fields)
    receipt = calculate_account(account)
    return " ".join(str(amount) for amount in receipt)
