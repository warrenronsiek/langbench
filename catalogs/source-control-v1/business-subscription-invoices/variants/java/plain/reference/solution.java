import java.util.Arrays;
import java.util.StringJoiner;

class Solution {
    private record SubscriptionAccount(
        long periodStart,
        long periodEnd,
        long serviceStart,
        long cancellationEffective,
        long noticeReceived,
        long baseCharge,
        long seatCount,
        long includedSeats,
        long extraSeatCharge,
        long taxBps,
        long creditBalance
    ) {}

    private static long halfUp(long numerator, long denominator) {
        return (2 * numerator + denominator) / (2 * denominator);
    }

    private static long[] calculateAccount(SubscriptionAccount account) {
        long periodDays = (account.periodEnd() - account.periodStart());
        long lastServiceDay = Math.min(account.periodEnd(), account.cancellationEffective());
        long firstServiceDay = Math.max(account.periodStart(), account.serviceStart());
        long serviceDays = Math.max(0, (lastServiceDay - firstServiceDay));
        long paidSeats = Math.max(0, (account.seatCount() - account.includedSeats()));
        long baseLine = halfUp((account.baseCharge() * serviceDays), periodDays);
        long seatLine = halfUp(((paidSeats * account.extraSeatCharge()) * serviceDays), periodDays);
        long invoiceTax = halfUp(((baseLine + seatLine) * account.taxBps()), 10000);
        long grossInvoice = ((baseLine + seatLine) + invoiceTax);
        long creditUsed = Math.min(account.creditBalance(), grossInvoice);
        long invoiceDue = (grossInvoice - creditUsed);
        long creditRemaining = (account.creditBalance() - creditUsed);
        return new long[] {serviceDays, baseLine, seatLine, invoiceTax, creditUsed, invoiceDue, creditRemaining};
    }

    private static SubscriptionAccount decodeAccount(long[] fields) {
        return new SubscriptionAccount(
            fields[0],
            fields[1],
            fields[2],
            fields[3],
            fields[4],
            fields[5],
            fields[6],
            fields[7],
            fields[8],
            fields[9],
            fields[10]
        );
    }

    static String solve(String line) {
        long[] serializedFields = Arrays.stream(line.strip().split("\\s+")).mapToLong(Long::parseLong).toArray();
        SubscriptionAccount account = decodeAccount(serializedFields);
        StringJoiner receipt = new StringJoiner(" ");
        for (long amount : calculateAccount(account)) {
            receipt.add(Long.toString(amount));
        }
        return receipt.toString();
    }
}
