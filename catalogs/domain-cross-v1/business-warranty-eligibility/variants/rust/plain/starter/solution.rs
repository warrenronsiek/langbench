#![allow(dead_code, unused_variables, unused_mut, unused_parens)]
struct TransferredWarrantyClaim {
    delivery_day: i64,
    transfer_day: i64,
    claim_day: i64,
    base_days: i64,
    extension_days: i64,
    delivery_odometer: i64,
    transfer_odometer: i64,
    claim_odometer: i64,
    base_distance: i64,
    extension_distance: i64,
    transfer_allowed: i64,
    claim_amount: i64,
    deductible: i64,
}

fn maximum(left: i64, right: i64) -> i64 { left.max(right) }
fn minimum(left: i64, right: i64) -> i64 { left.min(right) }
fn half_up(numerator: i64, denominator: i64) -> i64 {
    (2 * numerator + denominator) / (2 * denominator)
}

fn calculate_account(account: &TransferredWarrantyClaim) -> Vec<i64> {
    let coverage_origin_day = (if (account.transfer_day>0){account.transfer_day}else{account.delivery_day});
    let coverage_origin_odometer = (if (account.transfer_day>0){account.transfer_odometer}else{account.delivery_odometer});
    let coverage_end_day = ((coverage_origin_day+account.base_days)+account.extension_days);
    let maximum_odometer = ((coverage_origin_odometer+account.base_distance)+account.extension_distance);
    let permitted_transfer = (if ((account.transfer_day==0)||(account.transfer_allowed==1)){1}else{0});
    let eligible = (if ((account.claim_day>=account.delivery_day)&&(account.claim_day<=coverage_end_day)&&(account.claim_odometer>=account.delivery_odometer)&&(account.claim_odometer<=maximum_odometer)&&(permitted_transfer!=0)){1}else{0});
    let remaining_days = maximum(0,(coverage_end_day-account.claim_day));
    let remaining_distance = maximum(0,(maximum_odometer-account.claim_odometer));
    let payout = (if (eligible!=0){maximum(0,(account.claim_amount-account.deductible))}else{0});
    vec![eligible, remaining_days, remaining_distance, payout]
}

fn decode_account(values: &[i64]) -> TransferredWarrantyClaim {
    TransferredWarrantyClaim {
        delivery_day: values[0],
        transfer_day: values[1],
        claim_day: values[2],
        base_days: values[3],
        extension_days: values[4],
        delivery_odometer: values[5],
        transfer_odometer: values[6],
        claim_odometer: values[7],
        base_distance: values[8],
        extension_distance: values[9],
        transfer_allowed: values[10],
        claim_amount: values[11],
        deductible: values[12],
    }
}

pub fn solve(line: &str) -> String {
    let serialized_fields: Vec<i64> = line.split_whitespace().map(|value| value.parse().unwrap()).collect();
    let account = decode_account(&serialized_fields);
    let receipt = calculate_account(&account);
    receipt.iter().map(|amount| amount.to_string()).collect::<Vec<_>>().join(" ")
}
