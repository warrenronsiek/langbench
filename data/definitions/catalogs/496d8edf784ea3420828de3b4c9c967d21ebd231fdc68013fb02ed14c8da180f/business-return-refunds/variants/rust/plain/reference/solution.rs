#![allow(dead_code, unused_variables, unused_mut, unused_parens)]
struct OriginalReturnInvoice {
    purchased_quantity: i64,
    returned_before: i64,
    requested_return: i64,
    original_merchandise_charge: i64,
    original_tax_charge: i64,
    restocking_bps: i64,
    defective: i64,
    original_shipping_charge: i64,
}

fn maximum(left: i64, right: i64) -> i64 { left.max(right) }
fn minimum(left: i64, right: i64) -> i64 { left.min(right) }
fn half_up(numerator: i64, denominator: i64) -> i64 {
    (2 * numerator + denominator) / (2 * denominator)
}

fn calculate_account(account: &OriginalReturnInvoice) -> Vec<i64> {
    let accepted_quantity = minimum(account.requested_return,(account.purchased_quantity-account.returned_before));
    let returned_after = (account.returned_before+accepted_quantity);
    let merchandise_credit = (((account.original_merchandise_charge*returned_after)/account.purchased_quantity)-((account.original_merchandise_charge*account.returned_before)/account.purchased_quantity));
    let tax_credit = (((account.original_tax_charge*returned_after)/account.purchased_quantity)-((account.original_tax_charge*account.returned_before)/account.purchased_quantity));
    let restocking_fee = (if (account.defective!=0){0}else{((merchandise_credit*account.restocking_bps)/10000)});
    let shipping_credit = (if ((account.defective!=0)&&(accepted_quantity>0)&&(returned_after==account.purchased_quantity)){account.original_shipping_charge}else{0});
    let customer_refund = (((merchandise_credit+tax_credit)-restocking_fee)+shipping_credit);
    vec![accepted_quantity, merchandise_credit, tax_credit, restocking_fee, shipping_credit, customer_refund]
}

fn decode_account(values: &[i64]) -> OriginalReturnInvoice {
    OriginalReturnInvoice {
        purchased_quantity: values[0],
        returned_before: values[1],
        requested_return: values[2],
        original_merchandise_charge: values[3],
        original_tax_charge: values[4],
        restocking_bps: values[5],
        defective: values[6],
        original_shipping_charge: values[7],
    }
}

pub fn solve(line: &str) -> String {
    let serialized_fields: Vec<i64> = line.split_whitespace().map(|value| value.parse().unwrap()).collect();
    let account = decode_account(&serialized_fields);
    let receipt = calculate_account(&account);
    receipt.iter().map(|amount| amount.to_string()).collect::<Vec<_>>().join(" ")
}
