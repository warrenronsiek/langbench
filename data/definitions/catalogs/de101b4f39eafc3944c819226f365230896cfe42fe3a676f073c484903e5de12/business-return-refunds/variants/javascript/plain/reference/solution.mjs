class OriginalReturnInvoice {
    constructor(values) {
        this.purchased_quantity = values[0];
        this.returned_before = values[1];
        this.requested_return = values[2];
        this.original_merchandise_charge = values[3];
        this.original_tax_charge = values[4];
        this.restocking_bps = values[5];
        this.defective = values[6];
        this.original_shipping_charge = values[7];
    }
}

function maximum(left, right) { return Math.max(left, right); }
function minimum(left, right) { return Math.min(left, right); }
function half_up(numerator, denominator) { return Math.floor((2 * numerator + denominator) / (2 * denominator)); }

function calculateAccount(account) {
    const accepted_quantity = minimum(account.requested_return,(account.purchased_quantity-account.returned_before));
    const returned_after = (account.returned_before+accepted_quantity);
    const merchandise_credit = (Math.trunc(((account.original_merchandise_charge*returned_after)/account.purchased_quantity))-Math.trunc(((account.original_merchandise_charge*account.returned_before)/account.purchased_quantity)));
    const tax_credit = (Math.trunc(((account.original_tax_charge*returned_after)/account.purchased_quantity))-Math.trunc(((account.original_tax_charge*account.returned_before)/account.purchased_quantity)));
    const restocking_fee = ((account.defective!=0)?0:Math.trunc(((merchandise_credit*account.restocking_bps)/10000)));
    const shipping_credit = (((account.defective!=0)&&(accepted_quantity>0)&&(returned_after==account.purchased_quantity))?account.original_shipping_charge:0);
    const customer_refund = (((merchandise_credit+tax_credit)-restocking_fee)+shipping_credit);
    return [accepted_quantity, merchandise_credit, tax_credit, restocking_fee, shipping_credit, customer_refund];
}

export function solve(line) {
    const serializedFields = line.trim().split(/\s+/).map(Number);
    const account = new OriginalReturnInvoice(serializedFields);
    const receipt = calculateAccount(account);
    return receipt.join(" ");
}
