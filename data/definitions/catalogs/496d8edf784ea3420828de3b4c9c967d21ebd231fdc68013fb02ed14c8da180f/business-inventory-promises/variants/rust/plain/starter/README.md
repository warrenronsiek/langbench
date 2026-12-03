# Customer inventory promises — maintained module

This is a synthetic excerpt of an existing business service, not a production incident. The implementation owns domain calculations; the fixed runner only serializes independent records. Existing callers rely on the receipt layout and legacy behavior.

## Account context

Warehouse physical stock, quality quarantine and committed customer orders are different ledger quantities. Quarantined units are physically present but unavailable to a new customer. Existing commitments have already been promised elsewhere. Confirmed receipts can support the new promise only if their due day is no later than its promised ship day. Unconfirmed supplier quantities never support a promise. Negative available-to-promise balances are exposed as zero; the service must not invent stock. An all-or-none request is rejected if it cannot be fully promised; a partial-accepting customer can receive available units. Backorder is the unsatisfied request, and remaining availability is after this customer's promised quantity.

## Caller boundary

Each input line is one independent request. The adapter reads the following ordered fields; these transport positions are not business operation codes:

1. `physical_on_hand`
2. `quality_quarantine`
3. `committed_orders`
4. `confirmed_receipt`
5. `unconfirmed_receipt`
6. `requested_quantity`
7. `accepts_partial`
8. `receipt_due_day`
9. `promised_ship_day`

Quantities are nonnegative integers at most 10,000. Quarantine cannot exceed physical stock, but quarantine and commitments together may exceed it. Day numbers are 0..10,000. Partial acceptance is 0 or 1. All inputs are complete and valid. No state carries between lines. Do not change the runner or receipt order. Return these space-separated receipt fields: available to promise, promised quantity, backordered quantity, remaining availability.

The public change request identifies a defect in the existing service; this context and the existing module describe the data roles and preserved account policy. There is no external industry knowledge requirement.
