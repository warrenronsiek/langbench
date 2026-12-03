class HotelStayFolio {
    constructor(values) {
        this.arrival_day = values[0];
        this.reserved_departure = values[1];
        this.actual_departure = values[2];
        this.nightly_rate = values[3];
        this.guaranteed_nights = values[4];
        this.room_discount_bps = values[5];
        this.lodging_tax_bps = values[6];
        this.ancillary_charge = values[7];
        this.deposit_paid = values[8];
    }
}

function maximum(left, right) { return Math.max(left, right); }
function minimum(left, right) { return Math.min(left, right); }
function half_up(numerator, denominator) { return Math.floor((2 * numerator + denominator) / (2 * denominator)); }

function calculateAccount(account) {
    const reserved_nights = (account.reserved_departure-account.arrival_day);
    const occupied_nights = (account.actual_departure-account.arrival_day);
    const charged_nights = maximum(occupied_nights,minimum(account.guaranteed_nights,reserved_nights));
    const room_charge = half_up(((charged_nights*account.nightly_rate)*(10000-account.room_discount_bps)),10000);
    const lodging_tax = half_up((room_charge*account.lodging_tax_bps),10000);
    const gross_folio = ((room_charge+lodging_tax)+account.ancillary_charge);
    const cash_due = maximum(0,(gross_folio-account.deposit_paid));
    const deposit_refund = maximum(0,(account.deposit_paid-gross_folio));
    return [reserved_nights, charged_nights, room_charge, lodging_tax, gross_folio, cash_due, deposit_refund];
}

export function solve(line) {
    const serializedFields = line.trim().split(/\s+/).map(Number);
    const account = new HotelStayFolio(serializedFields);
    const receipt = calculateAccount(account);
    return receipt.join(" ");
}
