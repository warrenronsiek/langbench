import java.util.Arrays;
import java.util.StringJoiner;

class Solution {
    private record OriginalReturnInvoice(
        long purchasedQuantity,
        long returnedBefore,
        long requestedReturn,
        long originalMerchandiseCharge,
        long originalTaxCharge,
        long restockingBps,
        long defective,
        long originalShippingCharge
    ) {}

    private static long[] calculateAccount(OriginalReturnInvoice account) {
        long acceptedQuantity = Math.min(account.requestedReturn(), (account.purchasedQuantity() - account.returnedBefore()));
        long returnedAfter = (account.returnedBefore() + acceptedQuantity);
        long merchandiseCredit = (((account.originalMerchandiseCharge() * returnedAfter) / account.purchasedQuantity()) - ((account.originalMerchandiseCharge() * account.returnedBefore()) / account.purchasedQuantity()));
        long taxCredit = (((account.originalTaxCharge() * returnedAfter) / account.purchasedQuantity()) - ((account.originalTaxCharge() * account.returnedBefore()) / account.purchasedQuantity()));
        long restockingFee = ((account.defective() != 0) ? 0 : ((merchandiseCredit * account.restockingBps()) / 10000));
        long shippingCredit = (((account.defective() != 0) && (acceptedQuantity > 0) && (returnedAfter == account.purchasedQuantity())) ? account.originalShippingCharge() : 0);
        long customerRefund = (((merchandiseCredit + taxCredit) - restockingFee) + shippingCredit);
        return new long[] {acceptedQuantity, merchandiseCredit, taxCredit, restockingFee, shippingCredit, customerRefund};
    }

    private static OriginalReturnInvoice decodeAccount(long[] fields) {
        return new OriginalReturnInvoice(
            fields[0],
            fields[1],
            fields[2],
            fields[3],
            fields[4],
            fields[5],
            fields[6],
            fields[7]
        );
    }

    static String solve(String line) {
        long[] serializedFields = Arrays.stream(line.strip().split("\\s+")).mapToLong(Long::parseLong).toArray();
        OriginalReturnInvoice account = decodeAccount(serializedFields);
        StringJoiner receipt = new StringJoiner(" ");
        for (long amount : calculateAccount(account)) {
            receipt.add(Long.toString(amount));
        }
        return receipt.toString();
    }
}
