# Warehouse order credit clearance — maintained service excerpt

This synthetic account module is an excerpt of a maintained business service, not a production incident. Existing callers depend on domain distinctions and receipt fields. The fixed transport only moves records; it does not decide account policy. The change request names a business symptom rather than prescribing an algorithm.

## Account policy and domain context

Finance measures posted customer exposure. Open invoices include disputed invoices; the disputed portion is set aside for credit clearance. Posted credit memos and unapplied cash then reduce that exposure, floored at zero. A pending payment is a promise, not a posted settlement. Credit headroom is the nonnegative credit limit remaining after posted exposure. The current order needs funding for merchandise, tax and shipping after its own captured deposit. That deposit belongs to this order and is not a general reduction of old customer invoices. Cancelled orders and manually held orders never release. A fully funded order can otherwise release; an unfunded prepaid-account order cannot use credit, while a credit-account order releases if its remaining funding fits headroom. The shortfall receipt compares required order funding with available headroom even when another hold independently prevents release.

## Caller boundary

Each complete input line describes one independent account request with ordered fields:

1. `open_invoices`
2. `disputed_invoices`
3. `posted_credit_memos`
4. `unapplied_cash`
5. `pending_payment`
6. `credit_limit`
7. `merchandise_charge`
8. `tax_charge`
9. `shipping_charge`
10. `captured_deposit`
11. `cancelled`
12. `manual_hold`
13. `prepaid_account`

All monetary fields are nonnegative integer cents up to 1,000,000. Disputed invoices do not exceed open invoices. Cancelled, manual hold and prepaid account are 0/1 flags. Credits, deposits and available cash may exceed the obligations they settle. All inputs are valid and complete; no state carries between lines. Preserve the runner and receipt order. Return these space-separated receipt fields: posted customer exposure, credit headroom, order funding required, release flag, credit shortfall.

Read the current module together with this account context before changing its policy. Do not import external industry assumptions: the configured fictional rules here are the applicable business contract.
