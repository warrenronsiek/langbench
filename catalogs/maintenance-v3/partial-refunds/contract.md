# Add partial item refunds to the invoice service

Implement command kind10 (command_id, item, amount): refund `amount` units of that
item, but only for a committed order and 1 <= amount <= its current remaining units.
Otherwise ignore the command, consuming its ID exactly like existing commands.
Preserve ALL existing visible legacy behavior and fixed receipt/caller interfaces;
the supplied service source defines old pricing, rounding, coupon allocation,
shipping, service fees, quotes, tenders, edits, void/full-refund and idempotency.

Use original committed charges, never reprice the remaining basket. Let r be the
item's current remaining units before this refund. Refund floor(remaining_net *
amount / r) and separately floor(remaining_tax * amount / r); deduct those exact
amounts and the units. Divide using CURRENT remaining amounts/units each time,
not original quantities or a separately rounded per-unit price. This conserves
all residual pennies when the last units are returned, including coupon/tax rounding.

Let U be total remaining units across every item BEFORE this refund. Refund
floor(remaining_service_fee * amount / U), and deduct it. Zero-priced units count.
Refund remaining shipping AND its tax only when this removes the final units of
the entire order; then set state3. A partial refund otherwise leaves state1.
Refund original remaining wallet-paid credit first, then card; update wallet,
cumulative refunded tenders and remaining_total consistently. Never refund more
than charged. Existing full refund after partial refunds returns only residual
charges; later commit/void/edit/refund operations follow the existing state guards.
Duplicate command IDs replay the ORIGINAL cached receipt, including duplicates
whose different payload requests more units. Public examples are not exhaustive.

Input bounds: 1..6 items, 0..64 commands, initial quantities 0..6, unit prices 0..20000,
discount 0..10000 bps, tax 0..2500 bps, coupon 0..10000, shipping 0..999, threshold 0..100000,
shipping tax 0..10000 bps, service 0..1500 bps, minimum fee 0..999, wallet 0..10000000.
Command kinds are 0..10, IDs 0..127, items 0..item_count-1, and amount 0..100000,
including fields unused by that command. Every raw input integer is in 0..10000000
and additionally obeys its narrower field bound above. Draft edit amounts outside
the accepted field range are ignored exactly as visible in the legacy source.
Each input is complete, independent and resets state. Do not change transport.

Public examples (complete input => complete output):
- `1 3 11 5 1000 5000 150 7 100 3 101 1000 1000 6 0 0 0 10 1 0 1 8 2 0 0` => `3 1 1 303 0 100 203 0 0 303 303 3 262 26 3 3 262 26 1 1 303 97 100 203 97 0 206 303 3 262 26 3 2 175 18 1 3 303 100 100 203 100 203 0 303 3 262 26 3 0 0 0`
- `1 5 11 5 1000 5000 150 7 100 3 101 1000 1000 6 3 0 0 10 4 0 1 10 5 0 1 10 6 0 1 6 7 0 0` => `5 1 1 303 0 100 203 0 0 303 303 3 262 26 3 3 262 26 1 1 303 97 100 203 97 0 206 303 3 262 26 3 2 175 18 1 1 303 100 100 203 100 95 108 303 3 262 26 3 1 88 9 1 3 303 100 100 203 100 203 0 303 3 262 26 3 0 0 0 0 3 303 100 100 203 100 203 0 303 3 262 26 3 0 0 0`
- `2 4 11 5 1000 5000 150 7 100 2 71 1250 500 1 0 0 2500 7 8 0 0 6 9 0 0 10 10 0 1 5 8 1 99` => `4 1 2 134 100 0 0 0 0 0 0 2 113 6 0 0 0 0 1 0 0 0 0 0 0 0 2 134 100 0 0 0 0 0 0 2 113 6 0 0 0 0 1 0 0 0 0 0 0 0 2 134 100 0 0 0 0 0 0 2 113 6 0 0 0 0 1 0 0 0 0 0 0 1 2 134 100 0 0 0 0 0 0 2 113 6 0 0 0 0 1 0 0 0 0 0 0`
