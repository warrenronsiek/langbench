#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    long long open_invoices;
    long long disputed_invoices;
    long long posted_credit_memos;
    long long unapplied_cash;
    long long pending_payment;
    long long credit_limit;
    long long merchandise_charge;
    long long tax_charge;
    long long shipping_charge;
    long long captured_deposit;
    long long cancelled;
    long long manual_hold;
    long long prepaid_account;
} CustomerOrderRelease;

static long long maximum(long long left, long long right) { return left > right ? left : right; }
static long long minimum(long long left, long long right) { return left < right ? left : right; }
static long long half_up(long long numerator, long long denominator) {
    return (2 * numerator + denominator) / (2 * denominator);
}

static void calculate_account(CustomerOrderRelease account, char *output, size_t output_size) {
    long long posted_exposure = maximum(0,((((account.open_invoices-account.disputed_invoices)-account.posted_credit_memos)-account.unapplied_cash)-account.pending_payment));
    long long credit_headroom = maximum(0,(account.credit_limit-posted_exposure));
    long long order_funding = maximum(0,(((account.merchandise_charge+account.tax_charge)+account.shipping_charge)-account.captured_deposit));
    long long finance_clear = (((order_funding==0)||((account.prepaid_account==0)&&(order_funding<=credit_headroom)))?1:0);
    long long release = (((account.cancelled==0)&&(account.manual_hold==0)&&(finance_clear!=0))?1:0);
    long long shortfall = maximum(0,(order_funding-credit_headroom));
    snprintf(output, output_size, "%lld %lld %lld %lld %lld", posted_exposure, credit_headroom, order_funding, release, shortfall);
}

static CustomerOrderRelease decode_account(long long *values) {
    CustomerOrderRelease account;
    account.open_invoices = values[0];
    account.disputed_invoices = values[1];
    account.posted_credit_memos = values[2];
    account.unapplied_cash = values[3];
    account.pending_payment = values[4];
    account.credit_limit = values[5];
    account.merchandise_charge = values[6];
    account.tax_charge = values[7];
    account.shipping_charge = values[8];
    account.captured_deposit = values[9];
    account.cancelled = values[10];
    account.manual_hold = values[11];
    account.prepaid_account = values[12];
    return account;
}

char *solve(char *line) {
    static char output[256];
    long long serialized_fields[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))serialized_fields[count++]=strtoll(token,NULL,10);
    CustomerOrderRelease account = decode_account(serialized_fields);
    calculate_account(account, output, sizeof(output));
    return output;
}
