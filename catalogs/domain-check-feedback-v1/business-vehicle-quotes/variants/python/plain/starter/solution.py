from dataclasses import dataclass


@dataclass(frozen=True)
class VehicleQuote:
    vehicle_price: int
    dealer_discount: int
    manufacturer_rebate: int
    trade_allowance: int
    trade_payoff: int
    customer_deposit: int
    sales_tax_bps: int
    registration_fee: int
    trade_tax_credit_enabled: int


def maximum(left: int, right: int) -> int:
    return max(left, right)

def minimum(left: int, right: int) -> int:
    return min(left, right)

def half_up(numerator: int, denominator: int) -> int:
    """Configured monetary rounding: half cents round toward the customer charge."""
    return (2 * numerator + denominator) // (2 * denominator)

def calculate_account(account: VehicleQuote) -> tuple[int, ...]:
    selling_price = (account.vehicle_price-account.dealer_discount)
    trade_equity = maximum(0,(account.trade_allowance-account.trade_payoff))
    trade_credit = (maximum(0,(account.trade_allowance-account.trade_payoff)) if account.trade_tax_credit_enabled else 0)
    taxable_value = maximum(0,(selling_price-trade_credit))
    sales_tax = half_up((taxable_value*account.sales_tax_bps),10000)
    funding_balance = (((((selling_price+sales_tax)+account.registration_fee)-account.manufacturer_rebate)-trade_equity)-account.customer_deposit)
    financed_principal = maximum(0,funding_balance)
    cash_refund = maximum(0,(-funding_balance))
    return ((-trade_equity), taxable_value, sales_tax, financed_principal, cash_refund)

def decode_account(values: list[int]) -> VehicleQuote:
    return VehicleQuote(
        vehicle_price=values[0],
        dealer_discount=values[1],
        manufacturer_rebate=values[2],
        trade_allowance=values[3],
        trade_payoff=values[4],
        customer_deposit=values[5],
        sales_tax_bps=values[6],
        registration_fee=values[7],
        trade_tax_credit_enabled=values[8],
    )

def solve(line: str) -> str:
    serialized_fields = list(map(int, line.split()))
    account = decode_account(serialized_fields)
    receipt = calculate_account(account)
    return " ".join(str(amount) for amount in receipt)
