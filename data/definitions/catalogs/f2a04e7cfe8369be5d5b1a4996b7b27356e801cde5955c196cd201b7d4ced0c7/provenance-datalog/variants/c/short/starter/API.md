# Visible legacy relation API

solve(line) consumes integers: D P S R C, then S fact triples p x y, then R rules,
then C commands. SlotIDs0..S-1 are stable. Fact triple -1 0 0 means inactive.
Other fact triples use predicate0..P-1 and constants0..D-1. Each rule is head
triple p term term, body_count0..2, then that many body triples. Terms are constants
or variables -1,-2,-3; a rule universally ranges variables over0..D-1. The least
positive fixed point defines truth; recursion is allowed, and an empty body is true.
atom_id=(p*D+x)*D+y. The fixed runner calls solve once per input line.

Commands: 0 slot p x y SET replaces/activates the slot and returns W slot.
1 slot DELETE makes the slot inactive (including repeated deletion), returns D slot.
2 p x y ASK returns A 0|1. 3 SNAPSHOT returns S count sorted_atom_ids....
Kinds4/5 have the same three atom operands and are the requested extensions.
After all commands, output F count sorted_atom_ids... for the final ordinary closure.
All receipts are joined by single spaces. Read the supplied source for legacy
behavior. The public domain bounds in TASK.md apply to all commands and rules.
