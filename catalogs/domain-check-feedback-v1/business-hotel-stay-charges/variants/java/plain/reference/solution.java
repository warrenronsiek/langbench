import java.util.Arrays;
import java.util.StringJoiner;

class Solution {
    private record HotelStayFolio(
        long arrivalDay,
        long reservedDeparture,
        long actualDeparture,
        long nightlyRate,
        long guaranteedNights,
        long roomDiscountBps,
        long lodgingTaxBps,
        long ancillaryCharge,
        long depositPaid
    ) {}

    private static long halfUp(long numerator, long denominator) {
        return (2 * numerator + denominator) / (2 * denominator);
    }

    private static long[] calculateAccount(HotelStayFolio account) {
        long reservedNights = (account.reservedDeparture() - account.arrivalDay());
        long occupiedNights = (account.actualDeparture() - account.arrivalDay());
        long chargedNights = Math.max(occupiedNights, Math.min(account.guaranteedNights(), reservedNights));
        long roomCharge = halfUp(((chargedNights * account.nightlyRate()) * (10000 - account.roomDiscountBps())), 10000);
        long lodgingTax = halfUp((roomCharge * account.lodgingTaxBps()), 10000);
        long grossFolio = ((roomCharge + lodgingTax) + account.ancillaryCharge());
        long cashDue = Math.max(0, (grossFolio - account.depositPaid()));
        long depositRefund = Math.max(0, (account.depositPaid() - grossFolio));
        return new long[] {reservedNights, chargedNights, roomCharge, lodgingTax, grossFolio, cashDue, depositRefund};
    }

    private static HotelStayFolio decodeAccount(long[] fields) {
        return new HotelStayFolio(
            fields[0],
            fields[1],
            fields[2],
            fields[3],
            fields[4],
            fields[5],
            fields[6],
            fields[7],
            fields[8]
        );
    }

    static String solve(String line) {
        long[] serializedFields = Arrays.stream(line.strip().split("\\s+")).mapToLong(Long::parseLong).toArray();
        HotelStayFolio account = decodeAccount(serializedFields);
        StringJoiner receipt = new StringJoiner(" ");
        for (long amount : calculateAccount(account)) {
            receipt.add(Long.toString(amount));
        }
        return receipt.toString();
    }
}
