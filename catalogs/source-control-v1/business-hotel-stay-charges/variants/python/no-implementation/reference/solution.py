from dataclasses import dataclass


@dataclass(frozen=True)
class HotelStayFolio:
    arrival_day: int
    reserved_departure: int
    actual_departure: int
    nightly_rate: int
    guaranteed_nights: int
    room_discount_bps: int
    lodging_tax_bps: int
    ancillary_charge: int
    deposit_paid: int


def maximum(left: int, right: int) -> int:
    return max(left, right)

def minimum(left: int, right: int) -> int:
    return min(left, right)

def half_up(numerator: int, denominator: int) -> int:
    """Configured monetary rounding: half cents round toward the customer charge."""
    return (2 * numerator + denominator) // (2 * denominator)

def calculate_account(account: HotelStayFolio) -> tuple[int, ...]:
    reserved_nights = (account.reserved_departure-account.arrival_day)
    occupied_nights = (account.actual_departure-account.arrival_day)
    charged_nights = maximum(occupied_nights,minimum(account.guaranteed_nights,reserved_nights))
    room_charge = half_up(((charged_nights*account.nightly_rate)*(10000-account.room_discount_bps)),10000)
    lodging_tax = half_up((room_charge*account.lodging_tax_bps),10000)
    gross_folio = ((room_charge+lodging_tax)+account.ancillary_charge)
    cash_due = maximum(0,(gross_folio-account.deposit_paid))
    deposit_refund = maximum(0,(account.deposit_paid-gross_folio))
    return (reserved_nights, charged_nights, room_charge, lodging_tax, gross_folio, cash_due, deposit_refund)

def decode_account(values: list[int]) -> HotelStayFolio:
    return HotelStayFolio(
        arrival_day=values[0],
        reserved_departure=values[1],
        actual_departure=values[2],
        nightly_rate=values[3],
        guaranteed_nights=values[4],
        room_discount_bps=values[5],
        lodging_tax_bps=values[6],
        ancillary_charge=values[7],
        deposit_paid=values[8],
    )

def solve(line: str) -> str:
    serialized_fields = list(map(int, line.split()))
    account = decode_account(serialized_fields)
    receipt = calculate_account(account)
    return " ".join(str(amount) for amount in receipt)
