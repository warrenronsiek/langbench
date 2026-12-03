import java.util.Arrays;
import java.util.StringJoiner;

class Solution {
    private record CustomerOrderRelease(
        long openInvoices,
        long disputedInvoices,
        long postedCreditMemos,
        long unappliedCash,
        long pendingPayment,
        long creditLimit,
        long merchandiseCharge,
        long taxCharge,
        long shippingCharge,
        long capturedDeposit,
        long cancelled,
        long manualHold,
        long prepaidAccount
    ) {}

    private static long[] calculateAccount(CustomerOrderRelease account) {
        long postedExposure = Math.max(0, ((((account.openInvoices() - account.disputedInvoices()) - account.postedCreditMemos()) - account.unappliedCash()) - account.pendingPayment()));
        long creditHeadroom = Math.max(0, (account.creditLimit() - postedExposure));
        long orderFunding = Math.max(0, (((account.merchandiseCharge() + account.taxCharge()) + account.shippingCharge()) - account.capturedDeposit()));
        long financeClear = (((orderFunding == 0) || ((account.prepaidAccount() == 0) && (orderFunding <= creditHeadroom))) ? 1 : 0);
        long release = (((account.cancelled() == 0) && (account.manualHold() == 0) && (financeClear != 0)) ? 1 : 0);
        long shortfall = Math.max(0, (orderFunding - creditHeadroom));
        return new long[] {postedExposure, creditHeadroom, orderFunding, release, shortfall};
    }

    private static CustomerOrderRelease decodeAccount(long[] fields) {
        return new CustomerOrderRelease(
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
            fields[10],
            fields[11],
            fields[12]
        );
    }

    static String solve(String line) {
        long[] serializedFields = Arrays.stream(line.strip().split("\\s+")).mapToLong(Long::parseLong).toArray();
        CustomerOrderRelease account = decodeAccount(serializedFields);
        StringJoiner receipt = new StringJoiner(" ");
        for (long amount : calculateAccount(account)) {
            receipt.add(Long.toString(amount));
        }
        return receipt.toString();
    }
}
