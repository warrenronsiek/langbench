class WarehousePromise {
    constructor(values) {
        this.physical_on_hand = values[0];
        this.quality_quarantine = values[1];
        this.committed_orders = values[2];
        this.confirmed_receipt = values[3];
        this.unconfirmed_receipt = values[4];
        this.requested_quantity = values[5];
        this.accepts_partial = values[6];
        this.receipt_due_day = values[7];
        this.promised_ship_day = values[8];
    }
}

function maximum(left, right) { return Math.max(left, right); }
function minimum(left, right) { return Math.min(left, right); }
function half_up(numerator, denominator) { return Math.floor((2 * numerator + denominator) / (2 * denominator)); }

function calculateAccount(account) {
    const eligible_receipt = ((account.receipt_due_day<=account.promised_ship_day)?account.confirmed_receipt:0);
    const usable_now = ((account.physical_on_hand-account.quality_quarantine)-account.committed_orders);
    const available_quantity = maximum(0,(usable_now+eligible_receipt));
    const promised_quantity = ((account.accepts_partial!=0)?minimum(account.requested_quantity,available_quantity):((account.requested_quantity<=available_quantity)?account.requested_quantity:0));
    const backordered_quantity = (account.requested_quantity-promised_quantity);
    const remaining_availability = (available_quantity-promised_quantity);
    return [available_quantity, promised_quantity, backordered_quantity, remaining_availability];
}

export function solve(line) {
    const serializedFields = line.trim().split(/\s+/).map(Number);
    const account = new WarehousePromise(serializedFields);
    const receipt = calculateAccount(account);
    return receipt.join(" ");
}
