class CustomerOrderRelease {
    constructor(values) {
        this.open_invoices = values[0];
        this.disputed_invoices = values[1];
        this.posted_credit_memos = values[2];
        this.unapplied_cash = values[3];
        this.pending_payment = values[4];
        this.credit_limit = values[5];
        this.merchandise_charge = values[6];
        this.tax_charge = values[7];
        this.shipping_charge = values[8];
        this.captured_deposit = values[9];
        this.cancelled = values[10];
        this.manual_hold = values[11];
        this.prepaid_account = values[12];
    }
}

function maximum(left, right) { return Math.max(left, right); }
function minimum(left, right) { return Math.min(left, right); }
function half_up(numerator, denominator) { return Math.floor((2 * numerator + denominator) / (2 * denominator)); }

function calculateAccount(account) {
    const posted_exposure = maximum(0,((((account.open_invoices-account.disputed_invoices)-account.posted_credit_memos)-account.unapplied_cash)-account.pending_payment));
    const credit_headroom = maximum(0,(account.credit_limit-posted_exposure));
    const order_funding = maximum(0,(((account.merchandise_charge+account.tax_charge)+account.shipping_charge)-account.captured_deposit));
    const finance_clear = (((order_funding==0)||((account.prepaid_account==0)&&(order_funding<=credit_headroom)))?1:0);
    const release = (((account.cancelled==0)&&(account.manual_hold==0)&&(finance_clear!=0))?1:0);
    const shortfall = maximum(0,(order_funding-credit_headroom));
    return [posted_exposure, credit_headroom, order_funding, release, shortfall];
}

export function solve(line) {
    const serializedFields = line.trim().split(/\s+/).map(Number);
    const account = new CustomerOrderRelease(serializedFields);
    const receipt = calculateAccount(account);
    return receipt.join(" ");
}
