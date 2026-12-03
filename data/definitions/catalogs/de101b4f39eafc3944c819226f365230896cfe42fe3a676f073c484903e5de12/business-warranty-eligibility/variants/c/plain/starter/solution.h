#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    long long delivery_day;
    long long transfer_day;
    long long claim_day;
    long long base_days;
    long long extension_days;
    long long delivery_odometer;
    long long transfer_odometer;
    long long claim_odometer;
    long long base_distance;
    long long extension_distance;
    long long transfer_allowed;
    long long claim_amount;
    long long deductible;
} TransferredWarrantyClaim;

static long long maximum(long long left, long long right) { return left > right ? left : right; }
static long long minimum(long long left, long long right) { return left < right ? left : right; }
static long long half_up(long long numerator, long long denominator) {
    return (2 * numerator + denominator) / (2 * denominator);
}

static void calculate_account(TransferredWarrantyClaim account, char *output, size_t output_size) {
    long long coverage_origin_day = ((account.transfer_day>0)?account.transfer_day:account.delivery_day);
    long long coverage_origin_odometer = ((account.transfer_day>0)?account.transfer_odometer:account.delivery_odometer);
    long long coverage_end_day = ((coverage_origin_day+account.base_days)+account.extension_days);
    long long maximum_odometer = ((coverage_origin_odometer+account.base_distance)+account.extension_distance);
    long long permitted_transfer = (((account.transfer_day==0)||(account.transfer_allowed==1))?1:0);
    long long eligible = (((account.claim_day>=account.delivery_day)&&(account.claim_day<=coverage_end_day)&&(account.claim_odometer>=account.delivery_odometer)&&(account.claim_odometer<=maximum_odometer)&&(permitted_transfer!=0))?1:0);
    long long remaining_days = maximum(0,(coverage_end_day-account.claim_day));
    long long remaining_distance = maximum(0,(maximum_odometer-account.claim_odometer));
    long long payout = ((eligible!=0)?maximum(0,(account.claim_amount-account.deductible)):0);
    snprintf(output, output_size, "%lld %lld %lld %lld", eligible, remaining_days, remaining_distance, payout);
}

static TransferredWarrantyClaim decode_account(long long *values) {
    TransferredWarrantyClaim account;
    account.delivery_day = values[0];
    account.transfer_day = values[1];
    account.claim_day = values[2];
    account.base_days = values[3];
    account.extension_days = values[4];
    account.delivery_odometer = values[5];
    account.transfer_odometer = values[6];
    account.claim_odometer = values[7];
    account.base_distance = values[8];
    account.extension_distance = values[9];
    account.transfer_allowed = values[10];
    account.claim_amount = values[11];
    account.deductible = values[12];
    return account;
}

char *solve(char *line) {
    static char output[256];
    long long serialized_fields[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))serialized_fields[count++]=strtoll(token,NULL,10);
    TransferredWarrantyClaim account = decode_account(serialized_fields);
    calculate_account(account, output, sizeof(output));
    return output;
}
