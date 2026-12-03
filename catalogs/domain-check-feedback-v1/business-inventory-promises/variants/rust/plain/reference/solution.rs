#![allow(dead_code, unused_variables, unused_mut, unused_parens)]
struct WarehousePromise {
    physical_on_hand: i64,
    quality_quarantine: i64,
    committed_orders: i64,
    confirmed_receipt: i64,
    unconfirmed_receipt: i64,
    requested_quantity: i64,
    accepts_partial: i64,
    receipt_due_day: i64,
    promised_ship_day: i64,
}

fn maximum(left: i64, right: i64) -> i64 { left.max(right) }
fn minimum(left: i64, right: i64) -> i64 { left.min(right) }
fn half_up(numerator: i64, denominator: i64) -> i64 {
    (2 * numerator + denominator) / (2 * denominator)
}

fn calculate_account(account: &WarehousePromise) -> Vec<i64> {
    let eligible_receipt = (if (account.receipt_due_day<=account.promised_ship_day){account.confirmed_receipt}else{0});
    let usable_now = ((account.physical_on_hand-account.quality_quarantine)-account.committed_orders);
    let available_quantity = maximum(0,(usable_now+eligible_receipt));
    let promised_quantity = (if (account.accepts_partial!=0){minimum(account.requested_quantity,available_quantity)}else{(if (account.requested_quantity<=available_quantity){account.requested_quantity}else{0})});
    let backordered_quantity = (account.requested_quantity-promised_quantity);
    let remaining_availability = (available_quantity-promised_quantity);
    vec![available_quantity, promised_quantity, backordered_quantity, remaining_availability]
}

fn decode_account(values: &[i64]) -> WarehousePromise {
    WarehousePromise {
        physical_on_hand: values[0],
        quality_quarantine: values[1],
        committed_orders: values[2],
        confirmed_receipt: values[3],
        unconfirmed_receipt: values[4],
        requested_quantity: values[5],
        accepts_partial: values[6],
        receipt_due_day: values[7],
        promised_ship_day: values[8],
    }
}

pub fn solve(line: &str) -> String {
    let serialized_fields: Vec<i64> = line.split_whitespace().map(|value| value.parse().unwrap()).collect();
    let account = decode_account(&serialized_fields);
    let receipt = calculate_account(&account);
    receipt.iter().map(|amount| amount.to_string()).collect::<Vec<_>>().join(" ")
}
