# Recursive provenance and minimal retractions in the existing relation engine

Preserve every behavior of the supplied positive Horn-rule engine. The public
source and API.md define its existing updates, truth queries, closure snapshots,
and final witness. Implement two new query commands using that same rule semantics:

4 EXPLAIN p x y: consider subsets of the CURRENTLY ACTIVE fact-slot IDs. A support
is a subset whose facts, together with the unchanged rules, derive (p,x,y). Return
EVERY inclusion-minimal support. A support is minimal by set inclusion, not size:
larger supports remain required when no smaller support is their subset. Encode a
support as the integer bitmask sum(1<<slot), sorted numerically. Output
`E atom_id count mask...`. A currently false atom has zero supports. A fact derived
without any base facts has the single support0, even when redundant active facts
also derive it. Duplicate equal base tuples in distinct slots are distinct evidence.

5 BLOCKERS p x y: consider subsets of CURRENTLY ACTIVE fact-slot IDs to DELETE,
keeping every other current fact and ALL rules. Return EVERY inclusion-minimal
deletion set that makes this atom false. Output `B atom_id count mask...`, masks
sorted numerically. If the atom is already false, the sole minimal blocker is0.
If it follows from rules alone, no deletion set can falsify it: count0. Inactive
slots never occur in any returned mask. These are minimal hitting sets of the full
support family, not complements of individual supports, nor minimum-size cuts.

SET may replace a slot's old tuple: its bit then denotes the NEW tuple only.
DELETE removes that evidence even if another slot holds the same tuple. Recompute
the correct effects of replacements/retractions through arbitrary rule recursion.
Cycles without a finite derivation from facts or empty-body rules prove nothing.
Repeated variables impose equality within/between atoms. Shared evidence across
conjuncts is counted once by set union. Output complete canonical witnesses, never
only a count, smallest mask, shortest proof, traversal path, or hash.

Bounds: domain size1..3, predicate count1..4, fact-slot count1..14, rule count0..8,
command count0..30. Every predicate is binary. Atom terms are constants0..domain-1
or variables -1,-2,-3. Rules have0..2 body atoms. All variables range over the whole
domain, including a variable used only in the head; empty bodies are true. Input
contains at most THREE commands of kinds4/5 per line. Values are exact integers;
all inputs are valid and complete, all state resets between input lines. The bound
allows at most36 ground atoms and216 ground rules. The largest antichain on14
slots has3432 masks, and every output mask is0..16383.

Visible examples:
- `3 2 4 2 4 0 0 1 0 1 2 0 0 2 -1 0 0 1 -1 -2 1 0 -1 -2 1 -1 -3 2 1 -1 -2 0 -2 -3 4 1 0 2 5 1 0 2 1 2 4 1 0 2` => `E 11 2 3 4 B 11 2 5 6 D 2 E 11 1 3 F 5 1 5 10 11 14`
- `2 2 2 2 3 0 0 1 0 0 1 1 -1 -1 0 1 -1 -2 1 0 -1 -2 4 1 0 0 5 1 0 0 5 1 1 0` => `E 4 1 0 B 4 0 B 6 1 0 F 4 1 4 5 7`
- `2 2 3 2 4 0 0 1 0 1 0 -1 0 0 1 -1 -2 1 0 -1 -2 1 -1 -3 2 1 -1 -2 0 -2 -3 4 1 0 0 0 1 0 1 1 4 1 0 0 5 1 0 1` => `E 4 1 3 W 1 E 4 0 B 5 1 1 F 4 1 3 5 7`
