#![allow(dead_code, unused_variables, unused_mut, unused_parens)]
struct PurchaseApprovalAccount {
    merchandise_subtotal: i64,
    supplier_discount: i64,
    shipping_charge: i64,
    tax_bps: i64,
    recoverable_tax_bps: i64,
    prepaid_deposit: i64,
    department_budget: i64,
    manager_limit: i64,
    director_limit: i64,
}

fn maximum(left: i64, right: i64) -> i64 { left.max(right) }
fn minimum(left: i64, right: i64) -> i64 { left.min(right) }
fn half_up(numerator: i64, denominator: i64) -> i64 {
    (2 * numerator + denominator) / (2 * denominator)
}

fn calculate_account(account: &PurchaseApprovalAccount) -> Vec<i64> {
    let contract_price = (maximum(0,(account.merchandise_subtotal-account.supplier_discount))+account.shipping_charge);
    let tax_charge = half_up((contract_price*account.tax_bps),10000);
    let recoverable_tax = half_up((tax_charge*account.recoverable_tax_bps),10000);
    let booked_expense = ((contract_price+tax_charge)-recoverable_tax);
    let cash_due = maximum(0,((contract_price+tax_charge)-account.prepaid_deposit));
    let supplier_credit = maximum(0,((account.prepaid_deposit-contract_price)-tax_charge));
    let approval_basis = booked_expense;
    let approval_tier = (if (approval_basis<=account.manager_limit){0}else{(if (approval_basis<=account.director_limit){1}else{2})});
    let within_budget = (if (approval_basis<=account.department_budget){1}else{0});
    vec![booked_expense, recoverable_tax, cash_due, supplier_credit, approval_tier, within_budget]
}

fn decode_account(values: &[i64]) -> PurchaseApprovalAccount {
    PurchaseApprovalAccount {
        merchandise_subtotal: values[0],
        supplier_discount: values[1],
        shipping_charge: values[2],
        tax_bps: values[3],
        recoverable_tax_bps: values[4],
        prepaid_deposit: values[5],
        department_budget: values[6],
        manager_limit: values[7],
        director_limit: values[8],
    }
}

pub fn solve(line: &str) -> String {
    let serialized_fields: Vec<i64> = line.split_whitespace().map(|value| value.parse().unwrap()).collect();
    let account = decode_account(&serialized_fields);
    let receipt = calculate_account(&account);
    receipt.iter().map(|amount| amount.to_string()).collect::<Vec<_>>().join(" ")
}
