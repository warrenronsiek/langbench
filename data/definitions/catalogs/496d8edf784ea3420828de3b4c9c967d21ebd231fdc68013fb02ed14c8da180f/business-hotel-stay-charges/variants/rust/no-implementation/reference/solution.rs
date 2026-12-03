#![allow(dead_code, unused_variables, unused_mut, unused_parens)]
struct HotelStayFolio {
    arrival_day: i64,
    reserved_departure: i64,
    actual_departure: i64,
    nightly_rate: i64,
    guaranteed_nights: i64,
    room_discount_bps: i64,
    lodging_tax_bps: i64,
    ancillary_charge: i64,
    deposit_paid: i64,
}

fn maximum(left: i64, right: i64) -> i64 { left.max(right) }
fn minimum(left: i64, right: i64) -> i64 { left.min(right) }
fn half_up(numerator: i64, denominator: i64) -> i64 {
    (2 * numerator + denominator) / (2 * denominator)
}

fn calculate_account(account: &HotelStayFolio) -> Vec<i64> {
    let reserved_nights = (account.reserved_departure-account.arrival_day);
    let occupied_nights = (account.actual_departure-account.arrival_day);
    let charged_nights = maximum(occupied_nights,minimum(account.guaranteed_nights,reserved_nights));
    let room_charge = half_up(((charged_nights*account.nightly_rate)*(10000-account.room_discount_bps)),10000);
    let lodging_tax = half_up((room_charge*account.lodging_tax_bps),10000);
    let gross_folio = ((room_charge+lodging_tax)+account.ancillary_charge);
    let cash_due = maximum(0,(gross_folio-account.deposit_paid));
    let deposit_refund = maximum(0,(account.deposit_paid-gross_folio));
    vec![reserved_nights, charged_nights, room_charge, lodging_tax, gross_folio, cash_due, deposit_refund]
}

fn decode_account(values: &[i64]) -> HotelStayFolio {
    HotelStayFolio {
        arrival_day: values[0],
        reserved_departure: values[1],
        actual_departure: values[2],
        nightly_rate: values[3],
        guaranteed_nights: values[4],
        room_discount_bps: values[5],
        lodging_tax_bps: values[6],
        ancillary_charge: values[7],
        deposit_paid: values[8],
    }
}

pub fn solve(line: &str) -> String {
    let serialized_fields: Vec<i64> = line.split_whitespace().map(|value| value.parse().unwrap()).collect();
    let account = decode_account(&serialized_fields);
    let receipt = calculate_account(&account);
    receipt.iter().map(|amount| amount.to_string()).collect::<Vec<_>>().join(" ")
}
