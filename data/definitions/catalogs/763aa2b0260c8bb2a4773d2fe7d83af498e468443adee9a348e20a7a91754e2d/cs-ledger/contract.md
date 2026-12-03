# Event ledger: reversals and idempotency

Extend the existing balance calculation to process reversal events and duplicate event IDs.
Input is one independent ledger per line: an event count followed by that many triples.
An `A event_id amount` triple adds a signed integer amount. An `R event_id target_id`
triple reverses an earlier accepted A event once. IDs are nonempty lowercase ASCII words.
Process events in input order. Only the first occurrence of ANY event ID has an effect;
subsequent occurrences are ignored, including conflicting payloads and event kinds.
An unknown target, a reversal target, and an already reversed addition have no effect.
A reversal seen before its target stays ineffective; it is never applied retroactively.
Even ineffective reversals consume their own event ID. Negative amounts reverse normally.
Return the final signed balance as a decimal integer. Each input line resets all state.
There are 0..100 events, each amount is in -1000..1000. Input is valid and complete.
Preserve the existing behavior for ledgers of uniquely identified additions.

Visible examples:
- `2 A one 10 A two -3` => `7`
- `3 A one 10 R undo one R again one` => `0`
- `2 A one 10 A one 99` => `10`
