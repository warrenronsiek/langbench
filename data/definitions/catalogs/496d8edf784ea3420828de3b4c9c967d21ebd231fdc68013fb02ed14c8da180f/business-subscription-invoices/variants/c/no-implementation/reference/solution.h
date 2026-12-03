#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    long long period_start;
    long long period_end;
    long long service_start;
    long long cancellation_effective;
    long long notice_received;
    long long base_charge;
    long long seat_count;
    long long included_seats;
    long long extra_seat_charge;
    long long tax_bps;
    long long credit_balance;
} SubscriptionAccount;

static long long maximum(long long left, long long right) { return left > right ? left : right; }
static long long minimum(long long left, long long right) { return left < right ? left : right; }
static long long half_up(long long numerator, long long denominator) {
    return (2 * numerator + denominator) / (2 * denominator);
}

static void calculate_account(SubscriptionAccount account, char *output, size_t output_size) {
    long long period_days = (account.period_end-account.period_start);
    long long last_service_day = minimum(account.period_end,account.cancellation_effective);
    long long first_service_day = maximum(account.period_start,account.service_start);
    long long service_days = maximum(0,(last_service_day-first_service_day));
    long long paid_seats = maximum(0,(account.seat_count-account.included_seats));
    long long base_line = half_up((account.base_charge*service_days),period_days);
    long long seat_line = half_up(((paid_seats*account.extra_seat_charge)*service_days),period_days);
    long long invoice_tax = half_up(((base_line+seat_line)*account.tax_bps),10000);
    long long gross_invoice = ((base_line+seat_line)+invoice_tax);
    long long credit_used = minimum(account.credit_balance,gross_invoice);
    long long invoice_due = (gross_invoice-credit_used);
    long long credit_remaining = (account.credit_balance-credit_used);
    snprintf(output, output_size, "%lld %lld %lld %lld %lld %lld %lld", service_days, base_line, seat_line, invoice_tax, credit_used, invoice_due, credit_remaining);
}

static SubscriptionAccount decode_account(long long *values) {
    SubscriptionAccount account;
    account.period_start = values[0];
    account.period_end = values[1];
    account.service_start = values[2];
    account.cancellation_effective = values[3];
    account.notice_received = values[4];
    account.base_charge = values[5];
    account.seat_count = values[6];
    account.included_seats = values[7];
    account.extra_seat_charge = values[8];
    account.tax_bps = values[9];
    account.credit_balance = values[10];
    return account;
}

char *solve(char *line) {
    static char output[256];
    long long serialized_fields[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))serialized_fields[count++]=strtoll(token,NULL,10);
    SubscriptionAccount account = decode_account(serialized_fields);
    calculate_account(account, output, sizeof(output));
    return output;
}
