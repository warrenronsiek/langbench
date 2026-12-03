# Observed-remove set with causal delivery and state merge

Extend an ordered single-replica observed-remove set to robust replicated delivery.
A line begins R N then N variable records. A dot is (actor,counter), actor 0..2,
counter 1..8. Its item is 0..5. Every delivery of the same dot has the SAME item.
Each replica starts with an empty map of known additions and an empty tombstone set.

0 replica actor counter item: deliver an add, retaining its dot/item even if tombstoned.
1 replica D (actor counter)*D: deliver a removal context; tombstone EVERY listed dot,
including unknown dots whose additions may arrive later. Duplicates are idempotent.
2 replica item: local observed removal; tombstone all currently known visible dots
for that item, but not unseen/concurrent dots. No new dot is created by a removal.
3 destination source: state merge; union BOTH addition maps and tombstone sets into
destination only. Source is unchanged; self-merge and repeated merge are idempotent.
4 replica: query without mutation. Delivery order may be arbitrary and tags sparse.
A visible item has at least one known add dot not in that replica's tombstones.

Return query_count, followed by each query's full snapshot, then R followed by final
snapshots for replicas 0..R-1. Snapshot format: replica, known_count, sorted known
triples actor counter item, tombstone_count, sorted tombstone pairs actor counter,
visible_count, sorted unique visible items. Sort dots by actor then counter. Retain
known tombstoned additions and tombstones without known additions in the snapshot.
Use single spaces. Preserve ordered single-replica behavior when each removed context
contains only already known dots and no state merges occur.

R is 1..3, N 0..60, D 0..24; replica IDs are in range. Records may duplicate existing
deliveries and removal dots. All input is valid and complete; each line resets state.

Public examples (complete input => complete output):
- `2 4 1 0 1 0 1 0 1 0 1 3 3 1 0 4 1` => `1 1 1 0 1 3 1 0 1 0 2 0 0 1 0 1 0 1 1 0 1 3 1 0 1 0`
- `2 5 0 0 0 1 2 0 1 1 1 2 2 0 2 3 0 1 4 0` => `1 0 2 0 1 2 1 1 2 1 0 1 1 2 2 0 2 0 1 2 1 1 2 1 0 1 1 2 1 1 1 1 2 0 1 2`
- `1 5 0 0 0 1 4 0 0 0 1 4 2 0 4 0 0 0 1 4 4 0` => `1 0 1 0 1 4 1 0 1 0 1 0 1 0 1 4 1 0 1 0`
