#![allow(dead_code, unused_variables, unused_mut, unused_parens)]
struct VehicleQuote {
    vehicle_price: i64,
    dealer_discount: i64,
    manufacturer_rebate: i64,
    trade_allowance: i64,
    trade_payoff: i64,
    customer_deposit: i64,
    sales_tax_bps: i64,
    registration_fee: i64,
    trade_tax_credit_enabled: i64,
}

fn maximum(left: i64, right: i64) -> i64 { left.max(right) }
fn minimum(left: i64, right: i64) -> i64 { left.min(right) }
fn half_up(numerator: i64, denominator: i64) -> i64 {
    (2 * numerator + denominator) / (2 * denominator)
}

fn calculate_account(account: &VehicleQuote) -> Vec<i64> {
    let selling_price = (account.vehicle_price-account.dealer_discount);
    let trade_equity = maximum(0,(account.trade_allowance-account.trade_payoff));
    let trade_credit = (if (account.trade_tax_credit_enabled!=0){maximum(0,(account.trade_allowance-account.trade_payoff))}else{0});
    let taxable_value = maximum(0,(selling_price-trade_credit));
    let sales_tax = half_up((taxable_value*account.sales_tax_bps),10000);
    let funding_balance = (((((selling_price+sales_tax)+account.registration_fee)-account.manufacturer_rebate)-trade_equity)-account.customer_deposit);
    let financed_principal = maximum(0,funding_balance);
    let cash_refund = maximum(0,(-funding_balance));
    vec![(-trade_equity), taxable_value, sales_tax, financed_principal, cash_refund]
}

fn decode_account(values: &[i64]) -> VehicleQuote {
    VehicleQuote {
        vehicle_price: values[0],
        dealer_discount: values[1],
        manufacturer_rebate: values[2],
        trade_allowance: values[3],
        trade_payoff: values[4],
        customer_deposit: values[5],
        sales_tax_bps: values[6],
        registration_fee: values[7],
        trade_tax_credit_enabled: values[8],
    }
}

pub fn solve(line: &str) -> String {
    let serialized_fields: Vec<i64> = line.split_whitespace().map(|value| value.parse().unwrap()).collect();
    let account = decode_account(&serialized_fields);
    let receipt = calculate_account(&account);
    receipt.iter().map(|amount| amount.to_string()).collect::<Vec<_>>().join(" ")
}
