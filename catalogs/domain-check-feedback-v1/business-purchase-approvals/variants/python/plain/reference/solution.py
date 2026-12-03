from dataclasses import dataclass


@dataclass(frozen=True)
class PurchaseApprovalAccount:
    merchandise_subtotal: int
    supplier_discount: int
    shipping_charge: int
    tax_bps: int
    recoverable_tax_bps: int
    prepaid_deposit: int
    department_budget: int
    manager_limit: int
    director_limit: int


def maximum(left: int, right: int) -> int:
    return max(left, right)

def minimum(left: int, right: int) -> int:
    return min(left, right)

def half_up(numerator: int, denominator: int) -> int:
    """Configured monetary rounding: half cents round toward the customer charge."""
    return (2 * numerator + denominator) // (2 * denominator)

def calculate_account(account: PurchaseApprovalAccount) -> tuple[int, ...]:
    contract_price = (maximum(0,(account.merchandise_subtotal-account.supplier_discount))+account.shipping_charge)
    tax_charge = half_up((contract_price*account.tax_bps),10000)
    recoverable_tax = half_up((tax_charge*account.recoverable_tax_bps),10000)
    booked_expense = ((contract_price+tax_charge)-recoverable_tax)
    cash_due = maximum(0,((contract_price+tax_charge)-account.prepaid_deposit))
    supplier_credit = maximum(0,((account.prepaid_deposit-contract_price)-tax_charge))
    approval_basis = booked_expense
    approval_tier = (0 if (approval_basis<=account.manager_limit) else (1 if (approval_basis<=account.director_limit) else 2))
    within_budget = (1 if (approval_basis<=account.department_budget) else 0)
    return (booked_expense, recoverable_tax, cash_due, supplier_credit, approval_tier, within_budget)

def decode_account(values: list[int]) -> PurchaseApprovalAccount:
    return PurchaseApprovalAccount(
        merchandise_subtotal=values[0],
        supplier_discount=values[1],
        shipping_charge=values[2],
        tax_bps=values[3],
        recoverable_tax_bps=values[4],
        prepaid_deposit=values[5],
        department_budget=values[6],
        manager_limit=values[7],
        director_limit=values[8],
    )

def solve(line: str) -> str:
    serialized_fields = list(map(int, line.split()))
    account = decode_account(serialized_fields)
    receipt = calculate_account(account)
    return " ".join(str(amount) for amount in receipt)
