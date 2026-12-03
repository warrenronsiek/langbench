# Subscription cancellation invoices — maintained module

This is a synthetic excerpt of an existing business service, not a production incident. The implementation owns domain calculations; the fixed runner only serializes independent records. Existing callers rely on the receipt layout and legacy behavior.

## Account context

Billing periods and service intervals use inclusive start and exclusive end day numbers. A cancellation notice is administrative correspondence; the effective cancellation date is when paid service stops. A customer may start or stop within a billing period. Base-plan and paid-seat charges are separate invoice lines and are each prorated with half-up cent rounding. Included seats are an allowance, not extra paid seats. Tax applies to the prorated charge lines before account credit. Credit is already-held money: it can settle at most the gross invoice and unused credit stays on the account. The system uses fictional configured rates, not jurisdictional tax rules.

## Caller boundary

Each input line is one independent request. The adapter reads the following ordered fields; these transport positions are not business operation codes:

1. `period_start`
2. `period_end`
3. `service_start`
4. `cancellation_effective`
5. `notice_received`
6. `base_charge`
7. `seat_count`
8. `included_seats`
9. `extra_seat_charge`
10. `tax_bps`
11. `credit_balance`

Day numbers are 0..10,000; period end is strictly after period start, with at most 366 days. Service and cancellation may lie outside the billing period. Monetary fields are nonnegative integer cents up to 10,000,000; seat counts and included allowances are 0..100; tax is 0..10,000 basis points. All inputs are complete and valid. No state carries between lines. Do not change the runner or receipt order. Return these space-separated receipt fields: service days, prorated base line, prorated paid-seat line, tax, account credit used, invoice amount due, unused account credit.

The public change request identifies a defect in the existing service; this context and the existing module describe the data roles and preserved account policy. There is no external industry knowledge requirement.
