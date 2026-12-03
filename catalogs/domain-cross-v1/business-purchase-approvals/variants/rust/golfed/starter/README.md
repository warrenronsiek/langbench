# Purchase approval exposure — maintained service excerpt

This synthetic account module is an excerpt of a maintained business service, not a production incident. Existing callers depend on domain distinctions and receipt fields. The fixed transport only moves records; it does not decide account policy. The change request names a business symptom rather than prescribing an algorithm.

## Account policy and domain context

The purchasing account distinguishes contractual supplier cash from the department's booked expense. Supplier discount reduces merchandise before taxable shipping is added. The account tax rate is applied to that combined contract price with half-up cent rounding. The recoverable share of that tax is separately rounded and is a tax asset, not department expense. Approval and budget policy concern the contract expense after that recovery; a deposit changes only the supplier cash still payable. Routing tier 0 means manager, 1 means director, and 2 means board; a tier's inclusive limit is the maximum booked expense it can authorize. The department budget flag is true only if booked expense fits the available budget. Overpayment becomes supplier credit rather than negative cash due. These are fictional internal account rules, not jurisdictional tax advice.

## Caller boundary

Each complete input line describes one independent account request with ordered fields:

1. `merchandise_subtotal`
2. `supplier_discount`
3. `shipping_charge`
4. `tax_bps`
5. `recoverable_tax_bps`
6. `prepaid_deposit`
7. `department_budget`
8. `manager_limit`
9. `director_limit`

All amounts are nonnegative integer cents at most 1,000,000. Supplier discount does not exceed merchandise. Rates are 0..10,000 basis points; director limit is at least manager limit. All inputs are valid and complete; no state carries between lines. Preserve the runner and receipt order. Return these space-separated receipt fields: booked expense, recoverable tax, supplier cash due, supplier overpayment credit, approval tier, within-department-budget flag.

Read the current module together with this account context before changing its policy. Do not import external industry assumptions: the configured fictional rules here are the applicable business contract.
