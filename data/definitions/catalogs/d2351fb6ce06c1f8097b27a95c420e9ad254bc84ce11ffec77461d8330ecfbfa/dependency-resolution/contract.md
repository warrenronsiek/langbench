# Versioned dependencies with exclusions and canonical build witness

Extend a single-version package resolver to choose among versions 1..3 with backtracking.
A line begins P B C, then P availability masks. Bit (version-1) indicates that version
is available; 0 means no available versions. Then B root constraints package low high,
then C conditional rules: source source_version kind target low high. Kind 0 requires
target to be installed in the inclusive version interval; kind 1 excludes target
versions in that interval (an absent target is allowed). A rule applies only when its
source is installed at exactly source_version. Multiple root/rule constraints combine.

Assignment entries are 0 absent or 1..3 installed. All roots must be installed within
every root interval. Every installed package must be reachable from a root by following
active kind-0 dependency edges; unrelated extras are forbidden. Active dependency edges
must be acyclic, including no self-dependency. Cycles in inactive versions do not matter.
Repeated constraints/edges do not change meaning. Exclusions create no dependency edges.

Choose the lexicographically SMALLEST complete assignment vector in package-ID order
under 0<1<2<3. This is not minimum version sum or minimum package count. If impossible,
emit 0. Otherwise emit 1, all P assignment entries, installed_count, then the
lexicographically smallest topological build order of installed package IDs: dependencies
before dependents, choosing the smallest currently buildable ID each step. Empty roots
produce the all-absent assignment and empty order. Preserve single-version behavior.

P is 1..6, B 0..8, C 0..30. Availability masks 0..7, IDs 0..P-1, versions and interval
bounds 1..3 with low<=high. All input is independent, valid, and complete. This contract
requires an exact satisfiability/optimality decision; a locally greedy choice may fail.

Public examples (complete input => complete output):
- `2 1 1 3 1 0 1 2 0 1 0 1 2 2` => `1 2 0 1 0`
- `2 1 2 3 3 0 1 2 0 1 0 1 1 1 1 1 0 0 1 1` => `1 2 0 1 0`
- `3 2 2 7 7 1 0 1 3 2 1 1 0 1 1 2 1 1 0 2 0 1 2 3` => `1 2 2 1 3 1 0 2`
