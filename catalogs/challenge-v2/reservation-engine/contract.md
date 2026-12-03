# Atomic reservations with priorities, expiry, and command identity

Extend a FIFO multiasset reservation engine with priorities, absolute expiry, and
idempotent commands. A line begins A R N, then A initial available stock values,
then N records: kind time command_id reservation_id priority expiry q0 ... q(A-1).
Kinds are 0 restock, 1 submit, 2 cancel, 3 commit, 4 observe. Times never decrease.
Before EACH record, expire pending/allocated reservations with expiry <= time.
An allocated expiry returns every reserved asset; pending expiry returns nothing.
Then apply only the FIRST occurrence of command_id (even an ineffective command
consumes its ID). Duplicates still advance expiry and scheduling and produce a snapshot.

Restock adds the q vector. Submit accepts only a never-before-used reservation ID,
stores its q vector/priority/expiry, and makes it pending. Cancel changes pending or
allocated to cancelled, restoring assets only if allocated. Commit changes allocated
to committed and permanently consumes its reserved assets. Other state/action pairs
are ignored. Reservation IDs are never reused, including after expiry/cancel/commit.
Observe performs no command mutation. For nonsubmit/nonrestock operations the q vector
is ignored; priority/expiry are ignored except on the first accepted submit.

AFTER the command, scan pending reservations by ascending priority (0 highest), then
original accepted-submit order. Allocate each atomically if ALL assets fit; otherwise
leave it pending and continue to lower-priority requests. No partial consumption or
preemption is allowed. Zero-quantity requests may allocate. Expiry precedes a commit
at the same time. Command duplicates do not reset priority, expiry, or submit order.

Emit N+1 then N+1 snapshots: initial state, followed by state after each record's
scheduling. A snapshot is A available stocks followed by R states in ascending ID.
State codes: 0 unseen, 1 pending, 2 allocated, 3 expired, 4 cancelled, 5 committed.
Use decimal integers and single spaces. Preserve FIFO behavior when all priorities
are equal, no command IDs repeat, and no reservation has expired.

A is 1..3, R 1..8, N 0..80. Stocks and quantities are 0..15. Times are 0..200,
command IDs 0..127, reservation IDs 0..R-1, priorities 0..3, expiry 0..240.
Every submit record has expiry > its time. All input is valid, independent, complete.

Public examples (complete input => complete output):
- `2 2 3 1 1 1 0 0 0 2 3 1 1 1 0 1 1 0 8 1 0 4 3 2 0 0 0 0 0` => `4 1 1 0 0 0 0 2 0 0 0 2 1 0 1 3 2`
- `1 2 3 0 1 0 0 0 3 8 1 1 0 1 1 0 8 1 0 1 2 0 0 0 1` => `4 0 0 0 0 1 0 0 1 1 0 1 2`
- `1 1 4 0 0 0 5 0 0 0 2 0 1 5 0 0 0 9 1 1 6 0 0 5 2 3 5 7 0 0 0 0` => `5 0 0 2 0 2 0 0 2 2 3`
