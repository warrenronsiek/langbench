# Actual-stay hotel closing folios — maintained service excerpt

This synthetic account module is an excerpt of a maintained business service, not a production incident. Existing callers depend on domain distinctions and receipt fields. The fixed transport only moves records; it does not decide account policy. The change request names a business symptom rather than prescribing an algorithm.

## Account policy and domain context

The reservation carries an inclusive arrival day and exclusive reserved departure. The folio also records the actual exclusive departure; actual occupied nights may be shorter or longer than reserved. Guaranteed nights are a prepaid room commitment, capped at the original reserved stay. Charge the larger of actual occupied nights and that capped guarantee. A room discount applies to the whole charged room line with half-up cent rounding, and lodging tax applies to that discounted room line with the same rounding. Ancillary charges are already assessed separately and are not discounted, prorated or taxed again. Deposits settle the gross folio after these charges; excess deposit is refundable. All rates are fictional configured account policy, with no dependency on real hotel or tax regulations.

## Caller boundary

Each complete input line describes one independent account request with ordered fields:

1. `arrival_day`
2. `reserved_departure`
3. `actual_departure`
4. `nightly_rate`
5. `guaranteed_nights`
6. `room_discount_bps`
7. `lodging_tax_bps`
8. `ancillary_charge`
9. `deposit_paid`

Day numbers are 0..10,000; reserved departure is after arrival, actual departure is at or after arrival. Reserved and actual stays are at most 30 nights. Guaranteed nights are 0..30. Rates are 0..10,000 basis points and monetary fields are nonnegative integer cents at most 1,000,000. All inputs are valid and complete; no state carries between lines. Preserve the runner and receipt order. Return these space-separated receipt fields: reserved nights, charged nights, discounted room line, lodging tax, gross folio, cash due, deposit refund.

Read the current module together with this account context before changing its policy. Do not import external industry assumptions: the configured fictional rules here are the applicable business contract.
