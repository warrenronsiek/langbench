import java.util.Arrays;
import java.util.StringJoiner;

class Solution {
    private record PurchaseApprovalAccount(
        long merchandiseSubtotal,
        long supplierDiscount,
        long shippingCharge,
        long taxBps,
        long recoverableTaxBps,
        long prepaidDeposit,
        long departmentBudget,
        long managerLimit,
        long directorLimit
    ) {}

    private static long halfUp(long numerator, long denominator) {
        return (2 * numerator + denominator) / (2 * denominator);
    }

    private static long[] calculateAccount(PurchaseApprovalAccount account) {
        long contractPrice = (Math.max(0, (account.merchandiseSubtotal() - account.supplierDiscount())) + account.shippingCharge());
        long taxCharge = halfUp((contractPrice * account.taxBps()), 10000);
        long recoverableTax = halfUp((taxCharge * account.recoverableTaxBps()), 10000);
        long bookedExpense = ((contractPrice + taxCharge) - recoverableTax);
        long cashDue = Math.max(0, ((contractPrice + taxCharge) - account.prepaidDeposit()));
        long supplierCredit = Math.max(0, ((account.prepaidDeposit() - contractPrice) - taxCharge));
        long approvalBasis = bookedExpense;
        long approvalTier = ((approvalBasis <= account.managerLimit()) ? 0 : ((approvalBasis <= account.directorLimit()) ? 1 : 2));
        long withinBudget = ((approvalBasis <= account.departmentBudget()) ? 1 : 0);
        return new long[] {bookedExpense, recoverableTax, cashDue, supplierCredit, approvalTier, withinBudget};
    }

    private static PurchaseApprovalAccount decodeAccount(long[] fields) {
        return new PurchaseApprovalAccount(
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
        PurchaseApprovalAccount account = decodeAccount(serializedFields);
        StringJoiner receipt = new StringJoiner(" ");
        for (long amount : calculateAccount(account)) {
            receipt.add(Long.toString(amount));
        }
        return receipt.toString();
    }
}
