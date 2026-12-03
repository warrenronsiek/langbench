import java.util.Arrays;
import java.util.StringJoiner;

class Solution {
    private record WarehousePromise(
        long physicalOnHand,
        long qualityQuarantine,
        long committedOrders,
        long confirmedReceipt,
        long unconfirmedReceipt,
        long requestedQuantity,
        long acceptsPartial,
        long receiptDueDay,
        long promisedShipDay
    ) {}

    private static long[] calculateAccount(WarehousePromise account) {
        long eligibleReceipt = ((account.receiptDueDay() <= account.promisedShipDay()) ? account.confirmedReceipt() : 0);
        long usableNow = ((account.physicalOnHand() - account.qualityQuarantine()) - account.committedOrders());
        long availableQuantity = Math.max(0, (usableNow + eligibleReceipt));
        long promisedQuantity = ((account.acceptsPartial() != 0) ? Math.min(account.requestedQuantity(), availableQuantity) : ((account.requestedQuantity() <= availableQuantity) ? account.requestedQuantity() : 0));
        long backorderedQuantity = (account.requestedQuantity() - promisedQuantity);
        long remainingAvailability = (availableQuantity - promisedQuantity);
        return new long[] {availableQuantity, promisedQuantity, backorderedQuantity, remainingAvailability};
    }

    private static WarehousePromise decodeAccount(long[] fields) {
        return new WarehousePromise(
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
        WarehousePromise account = decodeAccount(serializedFields);
        StringJoiner receipt = new StringJoiner(" ");
        for (long amount : calculateAccount(account)) {
            receipt.add(Long.toString(amount));
        }
        return receipt.toString();
    }
}
