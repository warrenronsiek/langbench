# Prioritized captures, backreferences and atomic lookahead

Maintain the supplied native regex compiler/backtracking engine. Its public source
defines the legacy core. Add captures, backreferences, positive/negative lookahead
and lazy bounded repetition while preserving existing core matching and search.
Only the designated solution source is editable. Correct rewrites are allowed.

Input is an integer AST, so no textual regex parsing or library dialect is implied.
Each line is `mode text_length text_symbols... node_count node_records...`.
Every node record is five integers `kind a b c d`; root is the final node.
All child references are strictly earlier indices. Unused fields are zero.

| kind | fields | meaning |
|---|---|---|
|0|all zero|empty match|
|1|a=symbol|match that symbol|
|2|all zero|match one arbitrary symbol|
|3|a=left,b=right|concatenation|
|4|a=left,b=right|ordered alternation, left before right|
|5|a=child,b=min,c=max,d=greedy|bounded repetition; greedy=1, lazy=0|
|6|a=child,b=group|capture child's match as group0..2|
|7|a=group|match the already captured symbol sequence|
|8|a=child,b=positive|lookahead; positive=1, negative=0|
|9|all zero|assert absolute beginning of text|
|10|all zero|assert absolute end of text|

Mode0 searches starts 0..text_length in ascending order and returns the first
successful ordered result. Mode1 considers start0 only and requires final cursor
text_length; an earlier partial alternative must be backtracked if needed.

Ordered semantics: concat enumerates each left result in priority order, then each
right result for that state. Alternation exhausts the left before the right.
Repetition recursively considers another child iteration before stopping when
greedy, and stopping before another iteration when lazy. Stop is legal only after
min iterations; at max it must stop. Each child result is itself considered in
priority order before the next iteration branch. Empty iterations count normally;
the finite max bound applies even if the cursor does not advance. Consequently
priority is not a global longest/shortest-match sort.

All three capture pairs initially are (-1,-1). Entering a capture sets its pair
to (current_cursor,-1); successful exit sets its end to the resulting cursor.
Captures retain the latest successful iteration's value, including an empty
iteration. A backreference with unset or currently open capture fails; otherwise
it matches exactly that text slice (possibly empty). All failed paths restore
their incoming capture state. Each group has at most one capture declaration in
the AST, though repetition may execute that declaration several times.

Positive lookahead runs its child at the current cursor, selects its first ordered
success, and commits that success's captures without consuming input. The assertion
is atomic: later failure cannot revisit another successful child alternative.
Negative lookahead succeeds exactly when no child result exists, consumes nothing,
and preserves incoming captures. Any failed assertion restores incoming captures.
Nested assertions obey the same rules. Full-string mode's end requirement applies
only to the outer root, never to an assertion's child.

Additionally retain each group's complete capture history, in successful-close
order, including repeated and empty captures. Every successful capture close
appends one (start,end) pair to that group's history. On backtracking restore the
whole incoming history, not just the last pair. Positive lookahead commits its
first success's history; negative lookahead preserves incoming history. Captures
on abandoned paths and abandoned search starts never appear in the result.

Output `0` when no match exists. Otherwise begin with these nine integers:
`1 match_start match_end g0_start g0_end g1_start g1_end g2_start g2_end`,
then, for group0, group1 and group2 in order, append `count start end ...` for
that group's complete history. An unused group has count0. All spans are zero-based
half-open text indices. Lookahead captures can extend beyond the consumed match.
Exact histories and last pairs are required; a count or checksum is insufficient.

Domain: mode0..1; symbols0..3; text_length0..16; nodes1..32; min/max0..3;
child-before-parent references; every declared group0..2 is unique. All input is
valid. The following structural envelope holds for EVERY node, not merely root.
Define S=bytecode size, P=upper bound on ordered result paths, W=work envelope,
and D=nested assertion depth. At leaves S=0 for EMPTY else1, P=W=1,D=0.
CONCAT: S=Sa+Sb,P=Pa*Pb,W=Wa+Pa*Wb,D=max(Da,Db).
ALT: S=Sa+Sb+2,P=Pa+Pb,W=Wa+Wb,D=max(Da,Db).
REPEAT: S=max*Sa+max-min,P=sum(Pa**k,k=min..max),
W=(Wa+1)*sum(Pa**k,k=0..max),D=Da.
CAPTURE: S=Sa+2,P=Pa,W=Wa+2*Pa,D=Da.
LOOK: S=1,P=1,W=Wa+2,D=Da+1.
The envelope requires S<=512,P<=256,W<=8192,D<=2.
It bounds finite backtracking; there are no unbounded loops or resource puzzles.
Reset all match/compiler state between input lines. Preserve exact witnesses.

Public examples (input => output):
- `1 4 0 1 0 1 8 1 0 0 0 0 1 0 0 0 0 1 1 0 0 0 3 1 2 0 0 4 0 3 0 0 6 4 0 0 0 7 0 0 0 0 3 5 6 0 0` => `1 0 4 0 2 -1 -1 -1 -1 1 0 2 0 0`
- `1 3 0 1 2 6 2 0 0 0 0 5 0 0 3 1 6 1 0 0 0 8 2 1 0 0 7 0 0 0 0 3 3 4 0 0` => `1 0 3 0 3 -1 -1 -1 -1 1 0 3 0 0`
- `1 3 0 1 1 5 2 0 0 0 0 6 0 0 0 0 5 1 1 3 0 7 0 0 0 0 3 2 3 0 0` => `1 0 3 1 2 -1 -1 -1 -1 2 0 1 1 2 0 0`
