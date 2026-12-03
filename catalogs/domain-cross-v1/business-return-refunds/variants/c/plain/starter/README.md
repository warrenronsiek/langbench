# Customer return credit notes — maintained module

This is a synthetic excerpt of an existing business service, not a production incident. The implementation owns domain calculations; the fixed runner only serializes independent records. Existing callers rely on the receipt layout and legacy behavior.

## Account context

Credit notes must reconcile to the original charged invoice, not current list prices. The original merchandise and tax charges are immutable totals for the purchased quantity. Cents belong to ordered units: the first k units own the integer floor of k times each original total divided by purchased quantity. A partial return credits the newly returned units; the last return therefore releases all residual cents. Requests cannot return more than the outstanding purchased units. Restocking is a percentage of the credited merchandise only, truncated to cents; defective goods waive that fee. Original outbound shipping is refundable for defective goods only when the purchase has been completely returned, and it is refunded once on that completion receipt.

## Caller boundary

Each input line is one independent request. The adapter reads the following ordered fields; these transport positions are not business operation codes:

1. `purchased_quantity`
2. `returned_before`
3. `requested_return`
4. `original_merchandise_charge`
5. `original_tax_charge`
6. `restocking_bps`
7. `defective`
8. `original_shipping_charge`

Purchased quantity is 1..20; returned-before is 0..purchased quantity and requested quantity is 0..20. Original monetary charges are nonnegative integer cents, each at most 10,000,000. Restocking basis points are 0..10,000; defective is 0 or 1. All inputs are complete and valid. No state carries between lines. Do not change the runner or receipt order. Return these space-separated receipt fields: accepted return quantity, merchandise credit, tax credit, restocking fee, shipping credit, final refund.

The public change request identifies a defect in the existing service; this context and the existing module describe the data roles and preserved account policy. There is no external industry knowledge requirement.
