class SubscriptionAccount {
    constructor(values) {
        this.period_start = values[0];
        this.period_end = values[1];
        this.service_start = values[2];
        this.cancellation_effective = values[3];
        this.notice_received = values[4];
        this.base_charge = values[5];
        this.seat_count = values[6];
        this.included_seats = values[7];
        this.extra_seat_charge = values[8];
        this.tax_bps = values[9];
        this.credit_balance = values[10];
    }
}

function maximum(left, right) { return Math.max(left, right); }
function minimum(left, right) { return Math.min(left, right); }
function half_up(numerator, denominator) { return Math.floor((2 * numerator + denominator) / (2 * denominator)); }

function calculateAccount(account) {
    const period_days = (account.period_end-account.period_start);
    const last_service_day = minimum(account.period_end,account.cancellation_effective);
    const first_service_day = maximum(account.period_start,account.service_start);
    const service_days = maximum(0,(last_service_day-first_service_day));
    const paid_seats = maximum(0,(account.seat_count-account.included_seats));
    const base_line = half_up((account.base_charge*service_days),period_days);
    const seat_line = half_up(((paid_seats*account.extra_seat_charge)*service_days),period_days);
    const invoice_tax = half_up(((base_line+seat_line)*account.tax_bps),10000);
    const gross_invoice = ((base_line+seat_line)+invoice_tax);
    const credit_used = minimum(account.credit_balance,gross_invoice);
    const invoice_due = (gross_invoice-credit_used);
    const credit_remaining = (account.credit_balance-credit_used);
    return [service_days, base_line, seat_line, invoice_tax, credit_used, invoice_due, credit_remaining];
}

export function solve(line) {
    const serializedFields = line.trim().split(/\s+/).map(Number);
    const account = new SubscriptionAccount(serializedFields);
    const receipt = calculateAccount(account);
    return receipt.join(" ");
}
