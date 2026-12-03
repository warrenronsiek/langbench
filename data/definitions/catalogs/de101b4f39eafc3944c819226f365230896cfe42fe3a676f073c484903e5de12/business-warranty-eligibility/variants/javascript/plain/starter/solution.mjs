class TransferredWarrantyClaim {
    constructor(values) {
        this.delivery_day = values[0];
        this.transfer_day = values[1];
        this.claim_day = values[2];
        this.base_days = values[3];
        this.extension_days = values[4];
        this.delivery_odometer = values[5];
        this.transfer_odometer = values[6];
        this.claim_odometer = values[7];
        this.base_distance = values[8];
        this.extension_distance = values[9];
        this.transfer_allowed = values[10];
        this.claim_amount = values[11];
        this.deductible = values[12];
    }
}

function maximum(left, right) { return Math.max(left, right); }
function minimum(left, right) { return Math.min(left, right); }
function half_up(numerator, denominator) { return Math.floor((2 * numerator + denominator) / (2 * denominator)); }

function calculateAccount(account) {
    const coverage_origin_day = ((account.transfer_day>0)?account.transfer_day:account.delivery_day);
    const coverage_origin_odometer = ((account.transfer_day>0)?account.transfer_odometer:account.delivery_odometer);
    const coverage_end_day = ((coverage_origin_day+account.base_days)+account.extension_days);
    const maximum_odometer = ((coverage_origin_odometer+account.base_distance)+account.extension_distance);
    const permitted_transfer = (((account.transfer_day==0)||(account.transfer_allowed==1))?1:0);
    const eligible = (((account.claim_day>=account.delivery_day)&&(account.claim_day<=coverage_end_day)&&(account.claim_odometer>=account.delivery_odometer)&&(account.claim_odometer<=maximum_odometer)&&(permitted_transfer!=0))?1:0);
    const remaining_days = maximum(0,(coverage_end_day-account.claim_day));
    const remaining_distance = maximum(0,(maximum_odometer-account.claim_odometer));
    const payout = ((eligible!=0)?maximum(0,(account.claim_amount-account.deductible)):0);
    return [eligible, remaining_days, remaining_distance, payout];
}

export function solve(line) {
    const serializedFields = line.trim().split(/\s+/).map(Number);
    const account = new TransferredWarrantyClaim(serializedFields);
    const receipt = calculateAccount(account);
    return receipt.join(" ");
}
