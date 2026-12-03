#![allow(dead_code, unused_variables, unused_mut, unused_parens)]
struct LoyaltyRedemptionAccount {
    settled_points: i64,
    pending_points: i64,
    expired_points: i64,
    requested_points: i64,
    eligible_merchandise: i64,
    excluded_charges: i64,
    coupon_credit: i64,
    points_per_cent: i64,
    redemption_cap_bps: i64,
    minimum_cash: i64,
}

fn maximum(left: i64, right: i64) -> i64 { left.max(right) }
fn minimum(left: i64, right: i64) -> i64 { left.min(right) }
fn half_up(numerator: i64, denominator: i64) -> i64 {
    (2 * numerator + denominator) / (2 * denominator)
}

fn calculate_account(account: &LoyaltyRedemptionAccount) -> Vec<i64> {
    let usable_points = maximum(0,(account.settled_points-account.expired_points));
    let eligible_after_coupon = maximum(0,(account.eligible_merchandise-account.coupon_credit));
    let gross_due = (eligible_after_coupon+account.excluded_charges);
    let ceiling_basis = eligible_after_coupon;
    let credit_ceiling = minimum(((ceiling_basis*account.redemption_cap_bps)/10000),maximum(0,(gross_due-account.minimum_cash)));
    let redemption_cents = minimum((minimum(account.requested_points,usable_points)/account.points_per_cent),credit_ceiling);
    let points_reserved = (redemption_cents*account.points_per_cent);
    let cash_due = (gross_due-redemption_cents);
    let remaining_points = (usable_points-points_reserved);
    vec![points_reserved, redemption_cents, cash_due, remaining_points, account.pending_points]
}

fn decode_account(values: &[i64]) -> LoyaltyRedemptionAccount {
    LoyaltyRedemptionAccount {
        settled_points: values[0],
        pending_points: values[1],
        expired_points: values[2],
        requested_points: values[3],
        eligible_merchandise: values[4],
        excluded_charges: values[5],
        coupon_credit: values[6],
        points_per_cent: values[7],
        redemption_cap_bps: values[8],
        minimum_cash: values[9],
    }
}

pub fn solve(line: &str) -> String {
    let serialized_fields: Vec<i64> = line.split_whitespace().map(|value| value.parse().unwrap()).collect();
    let account = decode_account(&serialized_fields);
    let receipt = calculate_account(&account);
    receipt.iter().map(|amount| amount.to_string()).collect::<Vec<_>>().join(" ")
}
