# Revocable inherited policies with anchored segment globs

Extend the direct-role policy service with transitive inheritance and ** globs.
A line begins R E K N, then E child parent edges, then K rule definitions in ID order.
A rule is role effect action L followed by L pattern segments. Rule IDs are 0..K-1;
all rules start enabled. Effects are 0 deny, 1 allow. Actions 0..2 are literal, 3 any.
Pattern segments 0..3 are literal, 4 is * (exactly one segment), 5 is ** (zero or more).
Matching is anchored to the WHOLE path. An empty pattern matches only an empty path;
** can match empty; consecutive ** are legal. No wildcard is a substring matcher.

Then N operations are kind left right L followed by L path segments (each 0..3).
Kind 0 attaches child=left to parent=right; kind 1 removes that edge. Duplicate attach
and absent detach are no-ops. Kind 2 enables rule left; kind 3 disables rule left.
For kinds 0..3 L=0 and unused right is 0 for rule toggles. Kind 4 queries role=left,
action=right, and the following path. A role inherits itself and every reachable
parent at query time. Cycles/self-edges are legal and must terminate. Edge and rule
changes take effect on subsequent queries; an alternative inheritance path survives
removal of another edge. Disabled deny rules have no effect.

For each query find ALL enabled rules on inherited roles with matching action/path.
Any matching deny wins; else any allow grants; otherwise deny. Return query_count,
then for each query: decision (0/1), witness_count, and every matching rule ID sorted
ascending, including overridden allow/deny rules. No queries returns 0. Preserve
direct-role literal/* behavior when the inheritance graph is empty and no ** occurs.

R is 1..6, E 0..12, K 0..12, N 0..60. Patterns have 0..5 segments; query paths 0..6.
Roles/actions/IDs are in range; toggle operations exist only when K>0. Each line is
independent, valid, complete. A query does not modify the graph or rule activation.

Public examples (complete input => complete output):
- `2 2 1 2 0 1 1 0 1 1 3 1 5 4 0 1 0 4 0 0 2 1 2` => `2 1 1 0 1 1 0`
- `1 0 2 3 0 1 0 1 5 0 0 3 2 1 5 4 0 0 1 1 3 1 0 0 4 0 0 1 1` => `2 0 2 0 1 1 1 0`
- `3 3 1 4 0 1 0 2 2 1 1 1 1 3 4 5 2 1 0 1 0 4 0 1 2 0 2 1 2 1 0 4 0 1 2 0 2` => `2 1 1 0 0 0`
