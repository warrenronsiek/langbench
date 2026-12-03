# Retractable event-time join

Extend an append-only keyed equijoin with bounded lateness, event-time query
windows and retractions. A line contains `window_width allowed_lateness count`,
then six-field commands `kind side id key timestamp value`. Sides are 0 (left)
and 1 (right); IDs are independently scoped to their side. Every line resets state.

Kind 0 inserts an event. First advance that side's watermark to the maximum
timestamp of *all* its insert commands seen, including rejected and duplicate
inserts. Admit the event iff timestamp >= watermark - allowed_lateness and its
ID is not currently active on that side. An active duplicate is ignored without
replacement. Rejected events do not reserve IDs. Accepted events remain stored
until retracted, even if later watermarks or query times would exclude them.

Kind 1 retracts the active event with that side/ID; unknown/repeated retractions
do nothing. Other fields are ignored, watermarks never change on retraction, and
the released ID may be inserted again. Kind 2 queries at its timestamp q; other
fields are ignored and queries never change watermarks. Join all currently active
left/right events of equal key with *both* timestamps in `(q-width, q]`. Queries
may move backward in event time. IDs are not deduplicated across sides. Signed
values and zero are ordinary data. Each pair contributes left.value + right.value.

For each query emit `Q pair_count`, then every `left_id right_id sum` triple sorted
by left ID then right ID. Concatenate all query records with single spaces; emit
`EMPTY` if no queries. Full pair witnesses are required, including repeated sums.
Bounds: width 1..40, lateness 0..40, 0..60 commands, side 0..1, ID 0..15,
key 0..3, timestamps 0..40, values -50..50. All inputs valid and complete.
Preserve append-only equijoins when every event is admitted and in the query window.

Visible examples:
- `5 2 5 0 0 0 1 8 4 0 1 2 1 9 7 2 0 0 0 10 0 1 0 0 0 0 0 2 0 0 0 10 0` => `Q 1 0 2 11 Q 0`
- `5 1 4 0 0 0 0 10 3 0 0 1 0 8 9 0 1 0 0 10 2 2 0 0 0 10 0` => `Q 1 0 0 5`
- `3 3 3 0 0 1 2 5 0 0 1 1 2 5 -2 2 0 0 0 8 0` => `Q 0`
