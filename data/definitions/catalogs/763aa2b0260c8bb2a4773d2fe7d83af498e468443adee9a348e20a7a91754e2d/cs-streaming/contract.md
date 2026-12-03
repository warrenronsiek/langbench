# Event-time telemetry windows

Extend the telemetry accumulator with sliding windows and bounded late arrivals.
A line starts `window_width allowed_lateness operation_count`, then triples
`kind timestamp amount`. Kind 0 appends an event. Kind 1 queries a time window;
its amount is ignored. Keep a watermark equal to the maximum timestamp of all
kind-0 events seen, including rejected events. Admit an event exactly when its
 timestamp is at least `watermark - allowed_lateness` (equality is accepted).
For each query at q, return the sum of admitted events seen before that query with
`q-window_width < timestamp <= q`. Events with the same timestamp all contribute;
signed amounts are allowed. Query times do not change the watermark. Queries may
ask about any time; do not discard an admitted event merely because a prior query
was later. Emit every query answer in order, separated by single spaces, or `EMPTY`
if there were no queries. Each line resets all state. Preserve cumulative queries
whose window covers every event and whose lateness admits every event.
Width is 1..100, lateness 0..100, 0..100 operations, timestamps 0..100,
amounts -100..100. All inputs are valid and complete.

Visible examples:
- `5 0 2 0 0 5 1 5 0` => `0`
- `5 2 4 0 10 4 0 8 3 0 7 90 1 10 0` => `7`
- `5 0 3 0 10 4 1 9 0 1 10 0` => `0 4`
