import java.util.Arrays;
import java.util.StringJoiner;

class Solution {
    private record TransferredWarrantyClaim(
        long deliveryDay,
        long transferDay,
        long claimDay,
        long baseDays,
        long extensionDays,
        long deliveryOdometer,
        long transferOdometer,
        long claimOdometer,
        long baseDistance,
        long extensionDistance,
        long transferAllowed,
        long claimAmount,
        long deductible
    ) {}

    private static long[] calculateAccount(TransferredWarrantyClaim account) {
        long coverageOriginDay = ((account.transferDay() > 0) ? account.transferDay() : account.deliveryDay());
        long coverageOriginOdometer = ((account.transferDay() > 0) ? account.transferOdometer() : account.deliveryOdometer());
        long coverageEndDay = ((coverageOriginDay + account.baseDays()) + account.extensionDays());
        long maximumOdometer = ((coverageOriginOdometer + account.baseDistance()) + account.extensionDistance());
        long permittedTransfer = (((account.transferDay() == 0) || (account.transferAllowed() == 1)) ? 1 : 0);
        long eligible = (((account.claimDay() >= account.deliveryDay()) && (account.claimDay() <= coverageEndDay) && (account.claimOdometer() >= account.deliveryOdometer()) && (account.claimOdometer() <= maximumOdometer) && (permittedTransfer != 0)) ? 1 : 0);
        long remainingDays = Math.max(0, (coverageEndDay - account.claimDay()));
        long remainingDistance = Math.max(0, (maximumOdometer - account.claimOdometer()));
        long payout = ((eligible != 0) ? Math.max(0, (account.claimAmount() - account.deductible())) : 0);
        return new long[] {eligible, remainingDays, remainingDistance, payout};
    }

    private static TransferredWarrantyClaim decodeAccount(long[] fields) {
        return new TransferredWarrantyClaim(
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
        TransferredWarrantyClaim account = decodeAccount(serializedFields);
        StringJoiner receipt = new StringJoiner(" ");
        for (long amount : calculateAccount(account)) {
            receipt.add(Long.toString(amount));
        }
        return receipt.toString();
    }
}
