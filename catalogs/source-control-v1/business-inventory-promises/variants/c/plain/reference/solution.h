#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    long long physical_on_hand;
    long long quality_quarantine;
    long long committed_orders;
    long long confirmed_receipt;
    long long unconfirmed_receipt;
    long long requested_quantity;
    long long accepts_partial;
    long long receipt_due_day;
    long long promised_ship_day;
} WarehousePromise;

static long long maximum(long long left, long long right) { return left > right ? left : right; }
static long long minimum(long long left, long long right) { return left < right ? left : right; }
static long long half_up(long long numerator, long long denominator) {
    return (2 * numerator + denominator) / (2 * denominator);
}

static void calculate_account(WarehousePromise account, char *output, size_t output_size) {
    long long eligible_receipt = ((account.receipt_due_day<=account.promised_ship_day)?account.confirmed_receipt:0);
    long long usable_now = ((account.physical_on_hand-account.quality_quarantine)-account.committed_orders);
    long long available_quantity = maximum(0,(usable_now+eligible_receipt));
    long long promised_quantity = ((account.accepts_partial!=0)?minimum(account.requested_quantity,available_quantity):((account.requested_quantity<=available_quantity)?account.requested_quantity:0));
    long long backordered_quantity = (account.requested_quantity-promised_quantity);
    long long remaining_availability = (available_quantity-promised_quantity);
    snprintf(output, output_size, "%lld %lld %lld %lld", available_quantity, promised_quantity, backordered_quantity, remaining_availability);
}

static WarehousePromise decode_account(long long *values) {
    WarehousePromise account;
    account.physical_on_hand = values[0];
    account.quality_quarantine = values[1];
    account.committed_orders = values[2];
    account.confirmed_receipt = values[3];
    account.unconfirmed_receipt = values[4];
    account.requested_quantity = values[5];
    account.accepts_partial = values[6];
    account.receipt_due_day = values[7];
    account.promised_ship_day = values[8];
    return account;
}

char *solve(char *line) {
    static char output[256];
    long long serialized_fields[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))serialized_fields[count++]=strtoll(token,NULL,10);
    WarehousePromise account = decode_account(serialized_fields);
    calculate_account(account, output, sizeof(output));
    return output;
}
