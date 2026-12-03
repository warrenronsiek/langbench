#![allow(dead_code, unused_variables, unused_mut, unused_parens)]
struct CustomerOrderRelease {
    open_invoices: i64,
    disputed_invoices: i64,
    posted_credit_memos: i64,
    unapplied_cash: i64,
    pending_payment: i64,
    credit_limit: i64,
    merchandise_charge: i64,
    tax_charge: i64,
    shipping_charge: i64,
    captured_deposit: i64,
    cancelled: i64,
    manual_hold: i64,
    prepaid_account: i64,
}

fn maximum(left: i64, right: i64) -> i64 { left.max(right) }
fn minimum(left: i64, right: i64) -> i64 { left.min(right) }
fn half_up(numerator: i64, denominator: i64) -> i64 {
    (2 * numerator + denominator) / (2 * denominator)
}

fn calculate_account(account: &CustomerOrderRelease) -> Vec<i64> {
    let posted_exposure = maximum(0,((((account.open_invoices-account.disputed_invoices)-account.posted_credit_memos)-account.unapplied_cash)-account.pending_payment));
    let credit_headroom = maximum(0,(account.credit_limit-posted_exposure));
    let order_funding = maximum(0,(((account.merchandise_charge+account.tax_charge)+account.shipping_charge)-account.captured_deposit));
    let finance_clear = (if ((order_funding==0)||((account.prepaid_account==0)&&(order_funding<=credit_headroom))){1}else{0});
    let release = (if ((account.cancelled==0)&&(account.manual_hold==0)&&(finance_clear!=0)){1}else{0});
    let shortfall = maximum(0,(order_funding-credit_headroom));
    vec![posted_exposure, credit_headroom, order_funding, release, shortfall]
}

fn decode_account(values: &[i64]) -> CustomerOrderRelease {
    CustomerOrderRelease {
        open_invoices: values[0],
        disputed_invoices: values[1],
        posted_credit_memos: values[2],
        unapplied_cash: values[3],
        pending_payment: values[4],
        credit_limit: values[5],
        merchandise_charge: values[6],
        tax_charge: values[7],
        shipping_charge: values[8],
        captured_deposit: values[9],
        cancelled: values[10],
        manual_hold: values[11],
        prepaid_account: values[12],
    }
}

pub fn solve(line: &str) -> String {
    let serialized_fields: Vec<i64> = line.split_whitespace().map(|value| value.parse().unwrap()).collect();
    let account = decode_account(&serialized_fields);
    let receipt = calculate_account(&account);
    receipt.iter().map(|amount| amount.to_string()).collect::<Vec<_>>().join(" ")
}
