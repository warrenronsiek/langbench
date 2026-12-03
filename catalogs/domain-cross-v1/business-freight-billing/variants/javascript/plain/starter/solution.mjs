class Parcel {
    constructor(actualMassGrams, lengthCm, widthCm, heightCm) {
        this.actualMassGrams = actualMassGrams;
        this.lengthCm = lengthCm;
        this.widthCm = widthCm;
        this.heightCm = heightCm;
    }
}
class FreightAccount {
    constructor(centsPerKg, minimumCharge, fuelBps, remoteSurcharge, prepaidDeposit) {
        this.centsPerKg = centsPerKg;
        this.minimumCharge = minimumCharge;
        this.fuelBps = fuelBps;
        this.remoteSurcharge = remoteSurcharge;
        this.prepaidDeposit = prepaidDeposit;
    }
}
function dimensionalMassGrams(parcel) {
    return Math.ceil(parcel.lengthCm * parcel.widthCm * parcel.heightCm / 5);
}
function billableKilograms(parcel) {
    return Math.ceil(Math.max(parcel.actualMassGrams, dimensionalMassGrams(parcel)) / 1000);
}
function assessConsignment(parcels) {
    const actualTotal = parcels.reduce((total, parcel) => total + parcel.actualMassGrams, 0);
    const dimensionalTotal = parcels.reduce((total, parcel) => total + dimensionalMassGrams(parcel), 0);
    return Math.ceil(Math.max(actualTotal, dimensionalTotal) / 1000);
}
function invoiceConsignment(account, parcels) {
    const billableWeight = assessConsignment(parcels);
    const baseFreight = Math.max(account.minimumCharge, billableWeight * account.centsPerKg);
    const fuel = Math.floor((2 * baseFreight * account.fuelBps + 10000) / 20000);
    const grossInvoice = baseFreight + fuel + account.remoteSurcharge;
    const amountDue = Math.max(0, grossInvoice - account.prepaidDeposit);
    const depositRefund = Math.max(0, account.prepaidDeposit - grossInvoice);
    return [billableWeight, baseFreight, fuel, grossInvoice, amountDue, depositRefund];
}
export function solve(line) {
    const fields = line.trim().split(/\s+/).map(Number);
    const account = new FreightAccount(...fields.slice(1, 6));
    const parcels = [];
    for (let index = 0; index < fields[0]; index += 1) {
        parcels.push(new Parcel(...fields.slice(6 + index * 4, 10 + index * 4)));
    }
    return invoiceConsignment(account, parcels).join(" ");
}
