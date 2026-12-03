# Checkout loyalty reservations — maintained service excerpt

This synthetic account module is an excerpt of a maintained business service, not a production incident. Existing callers depend on domain distinctions and receipt fields. The fixed transport only moves records; it does not decide account policy. The change request names a business symptom rather than prescribing an algorithm.

## Account policy and domain context

Loyalty separates settled, pending and expired points. Settled points include expired entries still present in the ledger; pending points have not vested. Only unexpired settled points may fund a redemption. A coupon reduces eligible merchandise first. Shipping and other excluded charges remain payable but do not enlarge the merchandise redemption ceiling. The ceiling is a floor-rounded percentage of the remaining eligible merchandise, also constrained by the order's minimum cash payment. A whole cent requires points_per_cent points: fractional-cent point fragments stay in the customer's usable balance instead of being burned. Reserve no more points than requested or usable. The pending balance remains unchanged. Receipt remaining_points means unexpired settled points after this reservation, not a forecast of future points.

## Caller boundary

Each complete input line describes one independent account request with ordered fields:

1. `settled_points`
2. `pending_points`
3. `expired_points`
4. `requested_points`
5. `eligible_merchandise`
6. `excluded_charges`
7. `coupon_credit`
8. `points_per_cent`
9. `redemption_cap_bps`
10. `minimum_cash`

Points are nonnegative integers at most 1,000,000; expired points do not exceed settled points. Money is integer cents at most 1,000,000; points_per_cent is 1..100, redemption cap is 0..10,000 basis points. Coupons may exceed merchandise. All inputs are valid and complete; no state carries between lines. Preserve the runner and receipt order. Return these space-separated receipt fields: points reserved, redemption cents, cash due, remaining usable points, unchanged pending points.

Read the current module together with this account context before changing its policy. Do not import external industry assumptions: the configured fictional rules here are the applicable business contract.
