#![allow(dead_code, unused_variables, unused_mut, unused_parens)]
struct SubscriptionAccount {
    period_start: i64,
    period_end: i64,
    service_start: i64,
    cancellation_effective: i64,
    notice_received: i64,
    base_charge: i64,
    seat_count: i64,
    included_seats: i64,
    extra_seat_charge: i64,
    tax_bps: i64,
    credit_balance: i64,
}

fn maximum(left: i64, right: i64) -> i64 { left.max(right) }
fn minimum(left: i64, right: i64) -> i64 { left.min(right) }
fn half_up(numerator: i64, denominator: i64) -> i64 {
    (2 * numerator + denominator) / (2 * denominator)
}

fn calculate_account(account: &SubscriptionAccount) -> Vec<i64> {
    let period_days = (account.period_end-account.period_start);
    let last_service_day = minimum(account.period_end,account.cancellation_effective);
    let first_service_day = maximum(account.period_start,account.service_start);
    let service_days = maximum(0,(last_service_day-first_service_day));
    let paid_seats = maximum(0,(account.seat_count-account.included_seats));
    let base_line = half_up((account.base_charge*service_days),period_days);
    let seat_line = half_up(((paid_seats*account.extra_seat_charge)*service_days),period_days);
    let invoice_tax = half_up(((base_line+seat_line)*account.tax_bps),10000);
    let gross_invoice = ((base_line+seat_line)+invoice_tax);
    let credit_used = minimum(account.credit_balance,gross_invoice);
    let invoice_due = (gross_invoice-credit_used);
    let credit_remaining = (account.credit_balance-credit_used);
    vec![service_days, base_line, seat_line, invoice_tax, credit_used, invoice_due, credit_remaining]
}

fn decode_account(values: &[i64]) -> SubscriptionAccount {
    SubscriptionAccount {
        period_start: values[0],
        period_end: values[1],
        service_start: values[2],
        cancellation_effective: values[3],
        notice_received: values[4],
        base_charge: values[5],
        seat_count: values[6],
        included_seats: values[7],
        extra_seat_charge: values[8],
        tax_bps: values[9],
        credit_balance: values[10],
    }
}

pub fn solve(line: &str) -> String {
    let serialized_fields: Vec<i64> = line.split_whitespace().map(|value| value.parse().unwrap()).collect();
    let account = decode_account(&serialized_fields);
    let receipt = calculate_account(&account);
    receipt.iter().map(|amount| amount.to_string()).collect::<Vec<_>>().join(" ")
}
