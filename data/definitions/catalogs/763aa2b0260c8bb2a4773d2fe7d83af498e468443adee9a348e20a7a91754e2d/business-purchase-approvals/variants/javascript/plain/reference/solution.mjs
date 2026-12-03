class PurchaseApprovalAccount {
    constructor(values) {
        this.merchandise_subtotal = values[0];
        this.supplier_discount = values[1];
        this.shipping_charge = values[2];
        this.tax_bps = values[3];
        this.recoverable_tax_bps = values[4];
        this.prepaid_deposit = values[5];
        this.department_budget = values[6];
        this.manager_limit = values[7];
        this.director_limit = values[8];
    }
}

function maximum(left, right) { return Math.max(left, right); }
function minimum(left, right) { return Math.min(left, right); }
function half_up(numerator, denominator) { return Math.floor((2 * numerator + denominator) / (2 * denominator)); }

function calculateAccount(account) {
    const contract_price = (maximum(0,(account.merchandise_subtotal-account.supplier_discount))+account.shipping_charge);
    const tax_charge = half_up((contract_price*account.tax_bps),10000);
    const recoverable_tax = half_up((tax_charge*account.recoverable_tax_bps),10000);
    const booked_expense = ((contract_price+tax_charge)-recoverable_tax);
    const cash_due = maximum(0,((contract_price+tax_charge)-account.prepaid_deposit));
    const supplier_credit = maximum(0,((account.prepaid_deposit-contract_price)-tax_charge));
    const approval_basis = booked_expense;
    const approval_tier = ((approval_basis<=account.manager_limit)?0:((approval_basis<=account.director_limit)?1:2));
    const within_budget = ((approval_basis<=account.department_budget)?1:0);
    return [booked_expense, recoverable_tax, cash_due, supplier_credit, approval_tier, within_budget];
}

export function solve(line) {
    const serializedFields = line.trim().split(/\s+/).map(Number);
    const account = new PurchaseApprovalAccount(serializedFields);
    const receipt = calculateAccount(account);
    return receipt.join(" ");
}
