class LoyaltyRedemptionAccount {
    constructor(values) {
        this.settled_points = values[0];
        this.pending_points = values[1];
        this.expired_points = values[2];
        this.requested_points = values[3];
        this.eligible_merchandise = values[4];
        this.excluded_charges = values[5];
        this.coupon_credit = values[6];
        this.points_per_cent = values[7];
        this.redemption_cap_bps = values[8];
        this.minimum_cash = values[9];
    }
}

function maximum(left, right) { return Math.max(left, right); }
function minimum(left, right) { return Math.min(left, right); }
function half_up(numerator, denominator) { return Math.floor((2 * numerator + denominator) / (2 * denominator)); }

function calculateAccount(account) {
    const usable_points = maximum(0,(account.settled_points-account.expired_points));
    const eligible_after_coupon = maximum(0,(account.eligible_merchandise-account.coupon_credit));
    const gross_due = (eligible_after_coupon+account.excluded_charges);
    const ceiling_basis = eligible_after_coupon;
    const credit_ceiling = minimum(Math.trunc(((ceiling_basis*account.redemption_cap_bps)/10000)),maximum(0,(gross_due-account.minimum_cash)));
    const redemption_cents = minimum(Math.trunc((minimum(account.requested_points,usable_points)/account.points_per_cent)),credit_ceiling);
    const points_reserved = (redemption_cents*account.points_per_cent);
    const cash_due = (gross_due-redemption_cents);
    const remaining_points = (usable_points-points_reserved);
    return [points_reserved, redemption_cents, cash_due, remaining_points, account.pending_points];
}

export function solve(line) {
    const serializedFields = line.trim().split(/\s+/).map(Number);
    const account = new LoyaltyRedemptionAccount(serializedFields);
    const receipt = calculateAccount(account);
    return receipt.join(" ");
}
