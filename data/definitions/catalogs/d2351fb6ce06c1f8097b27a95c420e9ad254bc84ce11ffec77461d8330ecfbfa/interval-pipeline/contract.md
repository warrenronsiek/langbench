# Piecewise translation pipeline and source preimages

Extend a one-stage interval translation service to compose every supplied stage.
One line contains N S Q, N source intervals (low high), then S stages. Each stage
starts with a rule count followed by (low high shift) triples in priority order.
Finally there are Q target intervals. All intervals are half-open [low,high).
A stage translates a value x by the shift of its FIRST rule containing x; if no
rule matches, x stays unchanged. Later stages receive the previous stage's value.
Rules may overlap, shifts may be negative, and distinct sources may share an image.
Source intervals form a set: overlaps and duplicates never multiply coverage.

Return two canonical interval sets: (1) the forward image of the entire source set;
(2) ORIGINAL source values whose final mapped value belongs to the target union.
For each set emit its interval count followed by low high pairs, in ascending order,
with overlapping or adjacent intervals coalesced. Concatenate the two encodings with
single spaces. Empty sets are encoded by 0. Preserve one-stage behavior.

N is 0..4, S is 1..3, Q is 0..5. Source endpoints are integers in -1000000..1000000.
Each stage has 0..3 rules with endpoints in -5000000..5000000 and shifts in
-1000000..1000000. Target endpoints are in -5000000..5000000. Every low <= high. Integers represent continuous
interval boundaries; there are no fractional endpoints. Each line is independent,
valid, and complete. Identity gaps are mapped through every subsequent stage too.

Public examples (complete input => complete output):
- `1 2 1 -2 4 1 -2 1 4 1 2 5 -3 -1 2` => `1 -1 2 1 -2 4`
- `2 2 1 0 3 5 8 1 5 8 -5 1 0 2 7 7 9` => `2 2 3 7 9 2 0 2 5 7`
- `1 2 1 -4 5 2 -2 3 5 0 5 -2 0 3 8` => `2 -4 -2 1 8 1 -2 3`
