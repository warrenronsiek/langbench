# Transferred vehicle warranty claims — maintained service excerpt

This synthetic account module is an excerpt of a maintained business service, not a production incident. Existing callers depend on domain distinctions and receipt fields. The fixed transport only moves records; it does not decide account policy. The change request names a business symptom rather than prescribing an algorithm.

## Account policy and domain context

Delivery establishes the warranty's original calendar start and odometer reading. Purchased extension days and distance are added to the original allowances. Ownership transfer is administrative and must not reset either origin. Both the calendar end and the total permitted odometer are inclusive; exceeding either ends coverage. A claim before delivery or below the delivery odometer is ineligible. A recorded transfer also requires the transfer_allowed flag. Remaining days and distance are nonnegative informational balances, even for an ineligible claim. An eligible claim pays only the amount above the customer's deductible; an ineligible claim pays zero. The company policy and synthetic day numbers here are complete; no external warranty law or vehicle-industry convention is needed.

## Caller boundary

Each complete input line describes one independent account request with ordered fields:

1. `delivery_day`
2. `transfer_day`
3. `claim_day`
4. `base_days`
5. `extension_days`
6. `delivery_odometer`
7. `transfer_odometer`
8. `claim_odometer`
9. `base_distance`
10. `extension_distance`
11. `transfer_allowed`
12. `claim_amount`
13. `deductible`

Day numbers are 0..10,000, with positive base duration and nonnegative extension. A transfer is zero (none) or later than delivery and no later than claim. Distance readings/allowances are nonnegative integers up to 1,000,000; transferred odometer is at least delivery odometer, and claim odometer is at least the latest recorded odometer. Transfer permission is 0 or 1. Claim/deductible amounts are nonnegative integer cents up to 1,000,000. All inputs are valid and complete; no state carries between lines. Preserve the runner and receipt order. Return these space-separated receipt fields: eligible flag, remaining calendar days, remaining covered distance, claim payout.

Read the current module together with this account context before changing its policy. Do not import external industry assumptions: the configured fictional rules here are the applicable business contract.
