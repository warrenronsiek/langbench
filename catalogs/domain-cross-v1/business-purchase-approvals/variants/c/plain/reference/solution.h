#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    long long merchandise_subtotal;
    long long supplier_discount;
    long long shipping_charge;
    long long tax_bps;
    long long recoverable_tax_bps;
    long long prepaid_deposit;
    long long department_budget;
    long long manager_limit;
    long long director_limit;
} PurchaseApprovalAccount;

static long long maximum(long long left, long long right) { return left > right ? left : right; }
static long long minimum(long long left, long long right) { return left < right ? left : right; }
static long long half_up(long long numerator, long long denominator) {
    return (2 * numerator + denominator) / (2 * denominator);
}

static void calculate_account(PurchaseApprovalAccount account, char *output, size_t output_size) {
    long long contract_price = (maximum(0,(account.merchandise_subtotal-account.supplier_discount))+account.shipping_charge);
    long long tax_charge = half_up((contract_price*account.tax_bps),10000);
    long long recoverable_tax = half_up((tax_charge*account.recoverable_tax_bps),10000);
    long long booked_expense = ((contract_price+tax_charge)-recoverable_tax);
    long long cash_due = maximum(0,((contract_price+tax_charge)-account.prepaid_deposit));
    long long supplier_credit = maximum(0,((account.prepaid_deposit-contract_price)-tax_charge));
    long long approval_basis = booked_expense;
    long long approval_tier = ((approval_basis<=account.manager_limit)?0:((approval_basis<=account.director_limit)?1:2));
    long long within_budget = ((approval_basis<=account.department_budget)?1:0);
    snprintf(output, output_size, "%lld %lld %lld %lld %lld %lld", booked_expense, recoverable_tax, cash_due, supplier_credit, approval_tier, within_budget);
}

static PurchaseApprovalAccount decode_account(long long *values) {
    PurchaseApprovalAccount account;
    account.merchandise_subtotal = values[0];
    account.supplier_discount = values[1];
    account.shipping_charge = values[2];
    account.tax_bps = values[3];
    account.recoverable_tax_bps = values[4];
    account.prepaid_deposit = values[5];
    account.department_budget = values[6];
    account.manager_limit = values[7];
    account.director_limit = values[8];
    return account;
}

char *solve(char *line) {
    static char output[256];
    long long serialized_fields[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))serialized_fields[count++]=strtoll(token,NULL,10);
    PurchaseApprovalAccount account = decode_account(serialized_fields);
    calculate_account(account, output, sizeof(output));
    return output;
}
