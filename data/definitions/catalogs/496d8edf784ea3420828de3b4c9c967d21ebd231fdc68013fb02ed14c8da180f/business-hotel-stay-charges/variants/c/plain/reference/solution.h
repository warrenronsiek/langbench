#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    long long arrival_day;
    long long reserved_departure;
    long long actual_departure;
    long long nightly_rate;
    long long guaranteed_nights;
    long long room_discount_bps;
    long long lodging_tax_bps;
    long long ancillary_charge;
    long long deposit_paid;
} HotelStayFolio;

static long long maximum(long long left, long long right) { return left > right ? left : right; }
static long long minimum(long long left, long long right) { return left < right ? left : right; }
static long long half_up(long long numerator, long long denominator) {
    return (2 * numerator + denominator) / (2 * denominator);
}

static void calculate_account(HotelStayFolio account, char *output, size_t output_size) {
    long long reserved_nights = (account.reserved_departure-account.arrival_day);
    long long occupied_nights = (account.actual_departure-account.arrival_day);
    long long charged_nights = maximum(occupied_nights,minimum(account.guaranteed_nights,reserved_nights));
    long long room_charge = half_up(((charged_nights*account.nightly_rate)*(10000-account.room_discount_bps)),10000);
    long long lodging_tax = half_up((room_charge*account.lodging_tax_bps),10000);
    long long gross_folio = ((room_charge+lodging_tax)+account.ancillary_charge);
    long long cash_due = maximum(0,(gross_folio-account.deposit_paid));
    long long deposit_refund = maximum(0,(account.deposit_paid-gross_folio));
    snprintf(output, output_size, "%lld %lld %lld %lld %lld %lld %lld", reserved_nights, charged_nights, room_charge, lodging_tax, gross_folio, cash_due, deposit_refund);
}

static HotelStayFolio decode_account(long long *values) {
    HotelStayFolio account;
    account.arrival_day = values[0];
    account.reserved_departure = values[1];
    account.actual_departure = values[2];
    account.nightly_rate = values[3];
    account.guaranteed_nights = values[4];
    account.room_discount_bps = values[5];
    account.lodging_tax_bps = values[6];
    account.ancillary_charge = values[7];
    account.deposit_paid = values[8];
    return account;
}

char *solve(char *line) {
    static char output[256];
    long long serialized_fields[128];int count=0;for(char *token=strtok(line," ");token;token=strtok(NULL," "))serialized_fields[count++]=strtoll(token,NULL,10);
    HotelStayFolio account = decode_account(serialized_fields);
    calculate_account(account, output, sizeof(output));
    return output;
}
