# Multi-parcel account freight billing — maintained module

This is a synthetic excerpt of an existing business service, not a production incident. The implementation owns domain calculations; the fixed runner only serializes independent records. Existing callers rely on the receipt layout and legacy behavior.

## Account context

The carrier rates physical parcels individually. Each parcel owns both an actual mass in grams and three dimensions in centimeters. This account's dimensional divisor is 5000 cubic centimeters per kilogram. Fractional dimensional grams round upward; the larger of actual and dimensional mass is rounded upward to whole billable kilograms for that parcel. Account freight charge is subject to one shipment minimum. Fuel is a half-up rounded percentage of that base freight charge; remote surcharge is not in the fuel base. Prepaid deposit is customer funding, not a reduction of the freight or fuel bases. Surplus deposit remains a refund balance. This is a fictional carrier account policy used only by this fixture.

## Caller boundary

Each input line is one independent request. The adapter reads the following ordered fields; these transport positions are not business operation codes:

1. `parcel_count`
2. `cents_per_kg`
3. `minimum_charge`
4. `fuel_bps`
5. `remote_surcharge`
6. `prepaid_deposit`

After the six account fields come parcel records in physical manifest order: actual mass in grams, length, width, height. The first field is parcel count (1..4).

There are 1..4 physical parcels. Mass is 1..100,000 grams and dimensions are 1..100 centimeters. Account amounts are nonnegative integer cents up to 10,000,000; fuel is 0..10,000 basis points. All inputs are complete and valid. No state carries between lines. Do not change the runner or receipt order. Return these space-separated receipt fields: total billable kilograms, base freight, fuel, gross invoice, amount due, deposit refund.

The public change request identifies a defect in the existing service; this context and the existing module describe the data roles and preserved account policy. There is no external industry knowledge requirement.
