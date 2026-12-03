# Vehicle quote funding reconciliation — maintained module

This is a synthetic excerpt of an existing business service, not a production incident. The implementation owns domain calculations; the fixed runner only serializes independent records. Existing callers rely on the receipt layout and legacy behavior.

## Account context

A vehicle quote separates the agreed selling price from customer funding. Dealer discount changes the selling price. Manufacturer rebate is customer funding after tax. A trade allowance is the vehicle valuation; the lender payoff is a separate obligation and may exceed that valuation. The account's trade-tax-credit flag concerns the gross trade valuation, not the customer's equity. The deposit is money already held, never a price reduction. Registration is non-taxable. Negative net funding becomes a customer cash refund; otherwise it becomes financed principal. Sales tax uses basis points and rounds half up to cents. The public record fields retain these distinctions throughout the module.

## Caller boundary

Each input line is one independent request. The adapter reads the following ordered fields; these transport positions are not business operation codes:

1. `vehicle_price`
2. `dealer_discount`
3. `manufacturer_rebate`
4. `trade_allowance`
5. `trade_payoff`
6. `customer_deposit`
7. `sales_tax_bps`
8. `registration_fee`
9. `trade_tax_credit_enabled`

Money fields are nonnegative integer cents, at most 10,000,000. Dealer discount does not exceed vehicle price. Basis points are 0..10,000. The credit flag is 0 or 1. All inputs are complete and valid. No state carries between lines. Do not change the runner or receipt order. Return these space-separated receipt fields: lender shortfall (payoff minus allowance, possibly negative), taxable vehicle value, sales tax, financed principal, customer cash refund.

The public change request identifies a defect in the existing service; this context and the existing module describe the data roles and preserved account policy. There is no external industry knowledge requirement.
