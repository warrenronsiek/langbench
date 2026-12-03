#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    long long settled_points;
    long long pending_points;
    long long expired_points;
    long long requested_points;
    long long eligible_merchandise;
    long long excluded_charges;
    long long coupon_credit;
    long long points_per_cent;
    long long redemption_cap_bps;
    long long minimum_cash;
} LoyaltyRedemptionAccount;

static long long maximum(long long left, long long right) { return left > right ? left : right; }
static long long minimum(long long left, long long right) { return left < right ? left : right; }
static long long half_up(long long numerator, long long denominator) {
    return (2 * numerator + denominator) / (2 * denominator);
}

static void calculate_account(LoyaltyRedemptionAccount account, char *output, size_t output_size) {
    long long usable_points = maximum(0,(account.settled_points-account.expired_points));
    long long eligible_after_coupon = maximum(0,(account.eligible_merchandise-account.coupon_credit));
    long long gross_due = (eligible_after_coupon+account.excluded_charges);
    long long ceiling_basis = eligible_after_coupon;
    long long credit_ceiling = minimum(((ceiling_basis*account.redemption_cap_bps)/10000),maximum(0,(gross_due-account.minimum_cash)));
    long long redemption_cents = minimum((minimum(account.requested_points,usable_points)/account.points_per_cent),credit_ceiling);
    long long points_reserved = (redemption_cents*account.points_per_cent);
    long long cash_due = (gross_due-redemption_cents);
    long long remaining_points = (usable_points-points_reserved);
    snprintf(output, output_size, "%lld %lld %lld %lld %lld", points_reserved, redemption_cents, cash_due, remaining_points, account.pending_points);
}

static LoyaltyRedemptionAccount decode_account(long long *values) {
    LoyaltyRedemptionAccount account;
    account.settled_points = values[0];
    account.pending_points = values[1];
    account.expired_points = values[2];
    account.requested_points = values[3];
    account.eligible_merchandise = values[4];
    account.excluded_charges = values[5];
    account.coupon_credit = values[6];
    account.points_per_cent = values[7];
    account.redemption_cap_bps = values[8];
    account.minimum_cash = values[9];
    return account;
}

char *solve(char *line) {
    static char output[256];
    long long serialized_fields[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))serialized_fields[count++]=strtoll(token,NULL,10);
    LoyaltyRedemptionAccount account = decode_account(serialized_fields);
    calculate_account(account, output, sizeof(output));
    return output;
}
