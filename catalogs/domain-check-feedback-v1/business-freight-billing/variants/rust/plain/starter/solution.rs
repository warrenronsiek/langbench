#![allow(dead_code, unused_variables, unused_mut, unused_parens)]
struct Parcel {
    actual_mass_grams: i64,
    length_cm: i64,
    width_cm: i64,
    height_cm: i64,
}
struct FreightAccount {
    cents_per_kg: i64,
    minimum_charge: i64,
    fuel_bps: i64,
    remote_surcharge: i64,
    prepaid_deposit: i64,
}
fn dimensional_mass_grams(parcel: &Parcel) -> i64 {
    (parcel.length_cm * parcel.width_cm * parcel.height_cm + 4) / 5
}
fn billable_kilograms(parcel: &Parcel) -> i64 {
    (parcel.actual_mass_grams.max(dimensional_mass_grams(parcel)) + 999) / 1000
}
fn assess_consignment(parcels: &[Parcel]) -> i64 {
    let actual_total: i64 = parcels.iter().map(|parcel| parcel.actual_mass_grams).sum();
    let dimensional_total: i64 = parcels.iter().map(dimensional_mass_grams).sum();
    (actual_total.max(dimensional_total) + 999) / 1000
}
fn invoice_consignment(account: &FreightAccount, parcels: &[Parcel]) -> Vec<i64> {
    let billable_weight = assess_consignment(parcels);
    let base_freight = account.minimum_charge.max(billable_weight * account.cents_per_kg);
    let fuel = (2 * base_freight * account.fuel_bps + 10000) / 20000;
    let gross_invoice = base_freight + fuel + account.remote_surcharge;
    let amount_due = 0.max(gross_invoice - account.prepaid_deposit);
    let deposit_refund = 0.max(account.prepaid_deposit - gross_invoice);
    vec![billable_weight, base_freight, fuel, gross_invoice, amount_due, deposit_refund]
}
pub fn solve(line: &str) -> String {
    let fields: Vec<i64> = line.split_whitespace().map(|value| value.parse().unwrap()).collect();
    let account = FreightAccount { cents_per_kg: fields[1], minimum_charge: fields[2], fuel_bps: fields[3], remote_surcharge: fields[4], prepaid_deposit: fields[5] };
    let parcels: Vec<Parcel> = (0..fields[0] as usize).map(|index| {
        let offset = 6 + index * 4;
        Parcel { actual_mass_grams: fields[offset], length_cm: fields[offset+1], width_cm: fields[offset+2], height_cm: fields[offset+3] }
    }).collect();
    invoice_consignment(&account, &parcels).iter().map(|amount| amount.to_string()).collect::<Vec<_>>().join(" ")
}
