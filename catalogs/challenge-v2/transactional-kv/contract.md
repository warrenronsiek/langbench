# Snapshot transaction store

Extend a single-level key/value transaction store with nested transactions,
savepoints and optimistic conflict detection. All state resets for each line.
Input: `key_count operation_count`, initial values in key order, then command
triples `kind argument value`. Keys are 0..key_count-1; unused fields are ignored.
Commands: 0 GET key; 1 SET key value; 2 BEGIN; 3 COMMIT; 4 ROLLBACK;
5 SAVE name; 6 RESTORE name; 7 EXTERNAL_SET key value. Save names are 0..3.

GET returns `G value`. SET changes the innermost transaction view, or committed
state outside a transaction, and returns `W`. EXTERNAL_SET always changes committed
state and returns `W`, even during a transaction. Every committed write increments
that key's version, even when the value is unchanged. BEGIN copies the current
view and returns `B`; at depth four it returns `LIMIT` without changing anything.
Transactions retain their snapshot despite external writes.

An inner COMMIT merges its entire view and union of read/write sets into its
parent, returning `C`. Its savepoints do not merge. Outermost COMMIT checks every
key read or written since outer BEGIN against that BEGIN's committed versions.
Any changed version returns `CONFLICT` and discards the transaction; otherwise
apply only its written keys atomically and return `C`. Unrelated external writes
must survive. An outer transaction with no reads/writes never conflicts.
ROLLBACK discards only the current level and returns `R`. COMMIT/ROLLBACK without
a transaction return `NONE`. GET records a read; SET records a write.

SAVE replaces a named savepoint in the current level with its view and read/write
sets, returning `S`. RESTORE restores all three, returns `R`, and invalidates every
savepoint created/replaced later than the restored one; the named savepoint remains
usable. Restored-away reads/writes cannot cause conflicts. Missing names return
`MISS`; SAVE/RESTORE without a transaction return `NONE`. Parent savepoints survive
child commit/rollback. Open transactions at end are discarded, never auto-committed.

Output every receipt in command order, then `|` and all committed values in key
order, single-space separated. Bounds: 1..6 keys, 0..80 commands, values -50..50.
Inputs are valid and complete. Preserve ordinary single-level transactions.

Visible examples:
- `2 6 3 4 2 0 0 1 0 8 2 0 0 1 1 9 4 0 0 3 0 0` => `B W B W R C | 8 4`
- `1 4 5 2 0 0 0 0 0 7 0 5 3 0 0` => `B G 5 W CONFLICT | 5`
- `1 5 1 2 0 0 5 0 0 1 0 7 6 0 0 3 0 0` => `B S W R C | 1`
