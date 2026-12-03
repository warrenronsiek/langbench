import java.util.Arrays;
import java.util.StringJoiner;

class Solution {
    private record Parcel(long actualMassGrams, long lengthCm, long widthCm, long heightCm) {}

    private record FreightAccount(
        long centsPerKg,
        long minimumCharge,
        long fuelBps,
        long remoteSurcharge,
        long prepaidDeposit
    ) {}

    private static long dimensionalMassGrams(Parcel parcel) {
        return (parcel.lengthCm() * parcel.widthCm() * parcel.heightCm() + 4) / 5;
    }

    private static long billableKilograms(Parcel parcel) {
        return (Math.max(parcel.actualMassGrams(), dimensionalMassGrams(parcel)) + 999) / 1000;
    }

    private static long assessConsignment(Parcel[] parcels) {
        long actualTotal = 0;
        long dimensionalTotal = 0;
        for (Parcel parcel : parcels) {
            actualTotal += parcel.actualMassGrams();
            dimensionalTotal += dimensionalMassGrams(parcel);
        }
        return (Math.max(actualTotal, dimensionalTotal) + 999) / 1000;
    }

    private static long[] invoiceConsignment(FreightAccount account, Parcel[] parcels) {
        long billableWeight = assessConsignment(parcels);
        long baseFreight = Math.max(account.minimumCharge(), billableWeight * account.centsPerKg());
        long fuel = (2 * baseFreight * account.fuelBps() + 10000) / 20000;
        long grossInvoice = baseFreight + fuel + account.remoteSurcharge();
        long amountDue = Math.max(0, grossInvoice - account.prepaidDeposit());
        long depositRefund = Math.max(0, account.prepaidDeposit() - grossInvoice);
        return new long[] {billableWeight, baseFreight, fuel, grossInvoice, amountDue, depositRefund};
    }

    static String solve(String line) {
        long[] fields = Arrays.stream(line.strip().split("\\s+")).mapToLong(Long::parseLong).toArray();
        FreightAccount account = new FreightAccount(fields[1], fields[2], fields[3], fields[4], fields[5]);
        Parcel[] parcels = new Parcel[Math.toIntExact(fields[0])];
        for (int index = 0; index < parcels.length; index++) {
            int offset = 6 + index * 4;
            parcels[index] = new Parcel(fields[offset], fields[offset + 1], fields[offset + 2], fields[offset + 3]);
        }
        StringJoiner receipt = new StringJoiner(" ");
        for (long amount : invoiceConsignment(account, parcels)) {
            receipt.add(Long.toString(amount));
        }
        return receipt.toString();
    }
}
