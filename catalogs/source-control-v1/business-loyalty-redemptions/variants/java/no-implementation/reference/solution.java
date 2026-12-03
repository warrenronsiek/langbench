import java.util.Arrays;
import java.util.StringJoiner;

class Solution {
    private record LoyaltyRedemptionAccount(
        long settledPoints,
        long pendingPoints,
        long expiredPoints,
        long requestedPoints,
        long eligibleMerchandise,
        long excludedCharges,
        long couponCredit,
        long pointsPerCent,
        long redemptionCapBps,
        long minimumCash
    ) {}

    private static long[] calculateAccount(LoyaltyRedemptionAccount account) {
        long usablePoints = Math.max(0, (account.settledPoints() - account.expiredPoints()));
        long eligibleAfterCoupon = Math.max(0, (account.eligibleMerchandise() - account.couponCredit()));
        long grossDue = (eligibleAfterCoupon + account.excludedCharges());
        long ceilingBasis = eligibleAfterCoupon;
        long creditCeiling = Math.min(((ceilingBasis * account.redemptionCapBps()) / 10000), Math.max(0, (grossDue - account.minimumCash())));
        long redemptionCents = Math.min((Math.min(account.requestedPoints(), usablePoints) / account.pointsPerCent()), creditCeiling);
        long pointsReserved = (redemptionCents * account.pointsPerCent());
        long cashDue = (grossDue - redemptionCents);
        long remainingPoints = (usablePoints - pointsReserved);
        return new long[] {pointsReserved, redemptionCents, cashDue, remainingPoints, account.pendingPoints()};
    }

    private static LoyaltyRedemptionAccount decodeAccount(long[] fields) {
        return new LoyaltyRedemptionAccount(
            fields[0],
            fields[1],
            fields[2],
            fields[3],
            fields[4],
            fields[5],
            fields[6],
            fields[7],
            fields[8],
            fields[9]
        );
    }

    static String solve(String line) {
        long[] serializedFields = Arrays.stream(line.strip().split("\\s+")).mapToLong(Long::parseLong).toArray();
        LoyaltyRedemptionAccount account = decodeAccount(serializedFields);
        StringJoiner receipt = new StringJoiner(" ");
        for (long amount : calculateAccount(account)) {
            receipt.add(Long.toString(amount));
        }
        return receipt.toString();
    }
}
