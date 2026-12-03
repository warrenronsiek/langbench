#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    long long actual_mass_grams;
    long long length_cm;
    long long width_cm;
    long long height_cm;
} Parcel;
typedef struct {
    long long cents_per_kg;
    long long minimum_charge;
    long long fuel_bps;
    long long remote_surcharge;
    long long prepaid_deposit;
} FreightAccount;
static long long dimensional_mass_grams(Parcel parcel) {
    return (parcel.length_cm * parcel.width_cm * parcel.height_cm + 4) / 5;
}
static long long billable_kilograms(Parcel parcel) {
    long long dimensional = dimensional_mass_grams(parcel);
    long long rated = parcel.actual_mass_grams > dimensional ? parcel.actual_mass_grams : dimensional;
    return (rated + 999) / 1000;
}
static long long assess_consignment(Parcel *parcels, int count) {
    long long actual_total = 0, dimensional_total = 0;
    for (int index = 0; index < count; ++index) { actual_total += parcels[index].actual_mass_grams; dimensional_total += dimensional_mass_grams(parcels[index]); }
    return ((actual_total > dimensional_total ? actual_total : dimensional_total) + 999) / 1000;
}
static void invoice_consignment(FreightAccount account, Parcel *parcels, int count, char *output) {
    long long billable_weight = assess_consignment(parcels, count);
    long long base_freight = billable_weight * account.cents_per_kg;
    if (base_freight < account.minimum_charge) base_freight = account.minimum_charge;
    long long fuel = (2 * base_freight * account.fuel_bps + 10000) / 20000;
    long long gross_invoice = base_freight + fuel + account.remote_surcharge;
    long long amount_due = gross_invoice > account.prepaid_deposit ? gross_invoice - account.prepaid_deposit : 0;
    long long deposit_refund = account.prepaid_deposit > gross_invoice ? account.prepaid_deposit - gross_invoice : 0;
    snprintf(output, 256, "%lld %lld %lld %lld %lld %lld", billable_weight, base_freight, fuel, gross_invoice, amount_due, deposit_refund);
}
char *solve(char *line) {
    static char output[256];
    long long fields[128];
    int total_fields = 0;
    for (char *token = strtok(line, " "); token; token = strtok(NULL, " ")) fields[total_fields++] = strtoll(token, NULL, 10);
    FreightAccount account = {fields[1], fields[2], fields[3], fields[4], fields[5]};
    int parcel_count = (int)fields[0];
    Parcel parcels[4];
    for (int index = 0; index < parcel_count; ++index) {
        int offset = 6 + index * 4;
        parcels[index] = (Parcel){fields[offset], fields[offset+1], fields[offset+2], fields[offset+3]};
    }
    invoice_consignment(account, parcels, parcel_count, output);
    return output;
}
