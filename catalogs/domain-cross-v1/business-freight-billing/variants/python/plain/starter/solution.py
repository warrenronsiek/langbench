from dataclasses import dataclass

@dataclass(frozen=True)
class Parcel:
    actual_mass_grams: int
    length_cm: int
    width_cm: int
    height_cm: int

@dataclass(frozen=True)
class FreightAccount:
    cents_per_kg: int
    minimum_charge: int
    fuel_bps: int
    remote_surcharge: int
    prepaid_deposit: int

def dimensional_mass_grams(parcel: Parcel) -> int:
    cubic_centimeters = parcel.length_cm * parcel.width_cm * parcel.height_cm
    return (cubic_centimeters + 4) // 5

def billable_kilograms(parcel: Parcel) -> int:
    rated_mass = max(parcel.actual_mass_grams, dimensional_mass_grams(parcel))
    return (rated_mass + 999) // 1000

def assess_consignment(parcels: list[Parcel]) -> int:
    actual_total = sum(parcel.actual_mass_grams for parcel in parcels)
    dimensional_total = sum(dimensional_mass_grams(parcel) for parcel in parcels)
    return (max(actual_total, dimensional_total) + 999) // 1000

def invoice_consignment(account: FreightAccount, parcels: list[Parcel]) -> list[int]:
    billable_weight = assess_consignment(parcels)
    base_freight = max(account.minimum_charge, billable_weight * account.cents_per_kg)
    fuel = (2 * base_freight * account.fuel_bps + 10000) // 20000
    gross_invoice = base_freight + fuel + account.remote_surcharge
    amount_due = max(0, gross_invoice - account.prepaid_deposit)
    deposit_refund = max(0, account.prepaid_deposit - gross_invoice)
    return [billable_weight, base_freight, fuel, gross_invoice, amount_due, deposit_refund]

def solve(line: str) -> str:
    fields = list(map(int, line.split()))
    parcel_count = fields[0]
    account = FreightAccount(*fields[1:6])
    parcels = [Parcel(*fields[6 + index * 4:10 + index * 4]) for index in range(parcel_count)]
    return " ".join(map(str, invoice_consignment(account, parcels)))
