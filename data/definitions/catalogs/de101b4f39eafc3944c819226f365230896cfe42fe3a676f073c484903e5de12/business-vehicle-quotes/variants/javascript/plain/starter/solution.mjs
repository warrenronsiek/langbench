class VehicleQuote {
    constructor(values) {
        this.vehicle_price = values[0];
        this.dealer_discount = values[1];
        this.manufacturer_rebate = values[2];
        this.trade_allowance = values[3];
        this.trade_payoff = values[4];
        this.customer_deposit = values[5];
        this.sales_tax_bps = values[6];
        this.registration_fee = values[7];
        this.trade_tax_credit_enabled = values[8];
    }
}

function maximum(left, right) { return Math.max(left, right); }
function minimum(left, right) { return Math.min(left, right); }
function half_up(numerator, denominator) { return Math.floor((2 * numerator + denominator) / (2 * denominator)); }

function calculateAccount(account) {
    const selling_price = (account.vehicle_price-account.dealer_discount);
    const trade_equity = maximum(0,(account.trade_allowance-account.trade_payoff));
    const trade_credit = ((account.trade_tax_credit_enabled!=0)?maximum(0,(account.trade_allowance-account.trade_payoff)):0);
    const taxable_value = maximum(0,(selling_price-trade_credit));
    const sales_tax = half_up((taxable_value*account.sales_tax_bps),10000);
    const funding_balance = (((((selling_price+sales_tax)+account.registration_fee)-account.manufacturer_rebate)-trade_equity)-account.customer_deposit);
    const financed_principal = maximum(0,funding_balance);
    const cash_refund = maximum(0,(-funding_balance));
    return [(-trade_equity), taxable_value, sales_tax, financed_principal, cash_refund];
}

export function solve(line) {
    const serializedFields = line.trim().split(/\s+/).map(Number);
    const account = new VehicleQuote(serializedFields);
    const receipt = calculateAccount(account);
    return receipt.join(" ");
}
