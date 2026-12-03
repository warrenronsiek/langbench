#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    long long purchased_quantity;
    long long returned_before;
    long long requested_return;
    long long original_merchandise_charge;
    long long original_tax_charge;
    long long restocking_bps;
    long long defective;
    long long original_shipping_charge;
} OriginalReturnInvoice;

static long long maximum(long long left, long long right) { return left > right ? left : right; }
static long long minimum(long long left, long long right) { return left < right ? left : right; }
static long long half_up(long long numerator, long long denominator) {
    return (2 * numerator + denominator) / (2 * denominator);
}

static void calculate_account(OriginalReturnInvoice account, char *output, size_t output_size) {
    long long accepted_quantity = minimum(account.requested_return,(account.purchased_quantity-account.returned_before));
    long long returned_after = (account.returned_before+accepted_quantity);
    long long merchandise_credit = (((account.original_merchandise_charge*returned_after)/account.purchased_quantity)-((account.original_merchandise_charge*account.returned_before)/account.purchased_quantity));
    long long tax_credit = (((account.original_tax_charge*returned_after)/account.purchased_quantity)-((account.original_tax_charge*account.returned_before)/account.purchased_quantity));
    long long restocking_fee = ((account.defective!=0)?0:((merchandise_credit*account.restocking_bps)/10000));
    long long shipping_credit = (((account.defective!=0)&&(accepted_quantity>0)&&(returned_after==account.purchased_quantity))?account.original_shipping_charge:0);
    long long customer_refund = (((merchandise_credit+tax_credit)-restocking_fee)+shipping_credit);
    snprintf(output, output_size, "%lld %lld %lld %lld %lld %lld", accepted_quantity, merchandise_credit, tax_credit, restocking_fee, shipping_credit, customer_refund);
}

static OriginalReturnInvoice decode_account(long long *values) {
    OriginalReturnInvoice account;
    account.purchased_quantity = values[0];
    account.returned_before = values[1];
    account.requested_return = values[2];
    account.original_merchandise_charge = values[3];
    account.original_tax_charge = values[4];
    account.restocking_bps = values[5];
    account.defective = values[6];
    account.original_shipping_charge = values[7];
    return account;
}

char *solve(char *line) {
    static char output[256];
    long long serialized_fields[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))serialized_fields[count++]=strtoll(token,NULL,10);
    OriginalReturnInvoice account = decode_account(serialized_fields);
    calculate_account(account, output, sizeof(output));
    return output;
}
