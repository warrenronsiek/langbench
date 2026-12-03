#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    long long vehicle_price;
    long long dealer_discount;
    long long manufacturer_rebate;
    long long trade_allowance;
    long long trade_payoff;
    long long customer_deposit;
    long long sales_tax_bps;
    long long registration_fee;
    long long trade_tax_credit_enabled;
} VehicleQuote;

static long long maximum(long long left, long long right) { return left > right ? left : right; }
static long long minimum(long long left, long long right) { return left < right ? left : right; }
static long long half_up(long long numerator, long long denominator) {
    return (2 * numerator + denominator) / (2 * denominator);
}

static void calculate_account(VehicleQuote account, char *output, size_t output_size) {
    long long selling_price = (account.vehicle_price-account.dealer_discount);
    long long trade_equity = maximum(0,(account.trade_allowance-account.trade_payoff));
    long long trade_credit = ((account.trade_tax_credit_enabled!=0)?maximum(0,(account.trade_allowance-account.trade_payoff)):0);
    long long taxable_value = maximum(0,(selling_price-trade_credit));
    long long sales_tax = half_up((taxable_value*account.sales_tax_bps),10000);
    long long funding_balance = (((((selling_price+sales_tax)+account.registration_fee)-account.manufacturer_rebate)-trade_equity)-account.customer_deposit);
    long long financed_principal = maximum(0,funding_balance);
    long long cash_refund = maximum(0,(-funding_balance));
    snprintf(output, output_size, "%lld %lld %lld %lld %lld", (-trade_equity), taxable_value, sales_tax, financed_principal, cash_refund);
}

static VehicleQuote decode_account(long long *values) {
    VehicleQuote account;
    account.vehicle_price = values[0];
    account.dealer_discount = values[1];
    account.manufacturer_rebate = values[2];
    account.trade_allowance = values[3];
    account.trade_payoff = values[4];
    account.customer_deposit = values[5];
    account.sales_tax_bps = values[6];
    account.registration_fee = values[7];
    account.trade_tax_credit_enabled = values[8];
    return account;
}

char *solve(char *line) {
    static char output[256];
    long long serialized_fields[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))serialized_fields[count++]=strtoll(token,NULL,10);
    VehicleQuote account = decode_account(serialized_fields);
    calculate_account(account, output, sizeof(output));
    return output;
}
