import java.util.Arrays;
import java.util.StringJoiner;

class Solution {
    private record VehicleQuote(
        long vehiclePrice,
        long dealerDiscount,
        long manufacturerRebate,
        long tradeAllowance,
        long tradePayoff,
        long customerDeposit,
        long salesTaxBps,
        long registrationFee,
        long tradeTaxCreditEnabled
    ) {}

    private static long halfUp(long numerator, long denominator) {
        return (2 * numerator + denominator) / (2 * denominator);
    }

    private static long[] calculateAccount(VehicleQuote account) {
        long sellingPrice = (account.vehiclePrice() - account.dealerDiscount());
        long tradeEquity = Math.max(0, (account.tradeAllowance() - account.tradePayoff()));
        long tradeCredit = ((account.tradeTaxCreditEnabled() != 0) ? Math.max(0, (account.tradeAllowance() - account.tradePayoff())) : 0);
        long taxableValue = Math.max(0, (sellingPrice - tradeCredit));
        long salesTax = halfUp((taxableValue * account.salesTaxBps()), 10000);
        long fundingBalance = (((((sellingPrice + salesTax) + account.registrationFee()) - account.manufacturerRebate()) - tradeEquity) - account.customerDeposit());
        long financedPrincipal = Math.max(0, fundingBalance);
        long cashRefund = Math.max(0, (-fundingBalance));
        return new long[] {(-tradeEquity), taxableValue, salesTax, financedPrincipal, cashRefund};
    }

    private static VehicleQuote decodeAccount(long[] fields) {
        return new VehicleQuote(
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
        VehicleQuote account = decodeAccount(serializedFields);
        StringJoiner receipt = new StringJoiner(" ");
        for (long amount : calculateAccount(account)) {
            receipt.add(Long.toString(amount));
        }
        return receipt.toString();
    }
}
