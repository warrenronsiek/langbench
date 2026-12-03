# Observation-uniform finite-memory controllers

Extend the supplied finite graph and Boolean toolkit with `synthesize` and `check`.
Preserve every legacy callable API and numeric mode 1–4 exactly. The complete
legacy contract is included at the end of this document. Only new modes 5 and 6
are added; neither changes the meaning of legacy graph masks or SAT literals.

## Game and controller data

A game has `n` concrete states numbered `0..n-1`, `0 <= n <= 16`, and an explicit
observation count `o`, `1 <= o <= 5`. Every state `v` has:

- `observations[v]`, an integer in `0..o-1`;
- `priorities[v]`, an integer in `0..5`;
- `actions[v][0]` and `actions[v][1]`, successor bitmasks over the `n` states.

An action with mask zero is disabled. Every enabled action has a nonempty set of
successors. Both actions may be disabled at a state. Successor sets are unordered
and have no duplicate elements because they are masks. Observation numbers need
not all occur, and observations convey no information beyond the stated number.
Initial states are a bitmask `initial` with no bits outside `0..n-1`.

A deterministic controller has a memory count `k` of 1 or 2, and two complete
rectangular tables, each with `k` rows and `o` columns:

- `action[m][b]` is 0 or 1;
- `update[m][b]` is an integer in `0..k-1`.

Every table cell must be supplied, including unreachable memory/observation
combinations and observations absent from the game. Such cells have the same
types and bounds as reachable cells. A controller has no other state or inputs.

## Exact play and winning semantics

The initial product states are `(v,0)` for **every** state `v` in `initial`. The
controller is one shared pair of tables for that whole initial set. No observation
update is performed before the first action.

At product state `(v,m)`, the selected action is
`a = action[m][observations[v]]`. If `actions[v][a]` is zero, this play loses
immediately. Otherwise the environment chooses any state `w` in that successor
mask, and the next product state is

`(w, update[m][observations[w]])`.

In this expression the memory argument `m` is the **old** memory. The update
reads the **successor's** observation. It does not read the predecessor's
observation, chosen action, actual hidden state, or a newly updated memory. An
action must therefore be enabled at every reachable concrete state having the
same controller memory and observation.

The priority of product state `(v,m)` is `priorities[v]`. An infinite play wins
iff the largest priority that occurs infinitely often is even. A controller wins
iff it has no reachable disabled selected action and **every** infinite play
from every initial product state wins. There is no finite play horizon, eventual
stop, fairness assumption, or requirement that the environment leave a state or
use every available edge. Larger priorities in a finite prefix do not determine
the infinite-play result.

An empty initial set is vacuously winning, including when `n=0`. Unreachable
disabled actions and unreachable odd cycles do not affect winningness.

## Synthesis and complete-table ordering

`synthesize(game, initial, memory_bound)` searches controllers with
`1 <= k <= memory_bound`, where `memory_bound` is 1 or 2. Return `NONE` iff no
such controller wins. The bound means **at most**, not exactly.

When a winning controller exists, the requested exact answer is canonical:

1. Minimize `k`.
2. For that `k`, choose the lexicographically smallest full table vector
   `action[0][0], ..., action[0][o-1], action[1][0], ...,
   action[k-1][o-1], update[0][0], ..., update[k-1][o-1]`.

All action cells precede all update cells; each table is memory-major, then
increasing observation. Integer order is `0 < 1`. Unused cells participate in
this full-vector comparison. They are not omitted, assigned a special marker, or
filled by a separate convention. In the chosen canonical controller, any cell
whose value cannot affect reachable play consequently takes its least possible
value. With an empty initial set, the canonical result has `k=1` and every table
cell zero. For `k=1`, every update cell must be zero.

The exact-output request includes least memory and table ordering. A different
complete winning controller within the supplied memory bound has the same
winning behavior; a table-order or minimality discrepancy alone does not make
its actual plays losing.

## Direct checking and concrete certificates

`check(game, initial, controller)` accepts any well-formed controller with `k=1`
or `k=2`; it does not run synthesis and has no memory-bound argument. Return
`Winning` exactly when that controller wins. Otherwise return a complete finite
certificate of one of these two forms.

`IllegalPath(path)` has a nonempty sequence of product states. Its first element
is `(v,0)` with `v` initial, every consecutive pair follows the specified product
transition, and its final state has a disabled selected action. Every earlier
state in the path has an enabled selected action. The final disabled action
itself is not a transition and adds no extra state.

`OddLasso(prefix, cycle)` has two nonempty sequences of product states. The
prefix begins at an initial product state and ends at `cycle[0]`. Every prefix
edge and every cycle edge is a valid enabled product transition. The last cycle
element has a transition back to `cycle[0]`; that repeated closing element is
**omitted** from the serialized cycle. The cycle's largest priority is odd.
A length-one cycle therefore requires a genuine product-state self-loop.
Closing only the concrete state, while memory differs, is not a cycle.
Priorities occurring only in the prefix are unrestricted.

For bounded canonical output, a path/prefix and a cycle contain no repeated
product state internally. A prefix may share states with its cycle, including
its required final anchor. Each sequence has length at most `n*k <= 32`.
Every losing finite-state controller has a certificate of one of these forms.

The requested exact checker answer uses these public tie rules:

1. If any reachable disabled selected action exists, return an `IllegalPath`.
   Minimize path length, then the lexicographic product-state sequence.
2. Otherwise return an `OddLasso`. For comparison, product state `(v,m)` has
   code `v*k+m`, so state number precedes memory number. Restrict lasso candidates
   to those whose first cycle state has the largest cycle priority `p`, with
   `p` odd. Minimize the tuple
   `(p, anchor_code, prefix_length, prefix_codes, cycle_length, cycle_codes)`
   lexicographically, where `anchor_code` is the code of `cycle[0]`.

Sequence comparison is ordinary lexicographic comparison of the code lists.
The selected prefix is thus a shortest, lexicographically first path to the
selected anchor, and the selected cycle is a shortest, lexicographically first
cycle at that anchor with odd maximum `p`. The prefix may pass through priorities
larger than `p`. These rules choose a unique finite certificate. A different
valid complete losing certificate proves the same losing behavior, even if it
does not follow these exact tie or certificate-kind precedence rules.

## Callable APIs

The supplied legacy `solution` module remains the submission module. Inputs to
callable APIs are domain-valid, including rectangular table sizes and mask bounds.
All new operations are deterministic and total on this finite domain. They do
not mutate caller-owned game, table, mask, or list arguments. Returned records
and active list/array contents are owned by the caller.

Python 3.13 exports these dataclass records and functions:

- `Game(observation_count: int, observations: list[int], priorities: list[int], actions: list[list[int]])`.
  The three state-indexed lists have the same length `n`; every action row has
  exactly two entries.
- `Controller(memory_count: int, action: list[list[int]], update: list[list[int]])`.
- `ProductState(state: int, memory: int)`.
- `Winning()`; `IllegalPath(path: list[ProductState])`;
  `OddLasso(prefix: list[ProductState], cycle: list[ProductState])`.
- `synthesize(game: Game, initial: int, memory_bound: int) -> Controller | None`.
- `check(game: Game, initial: int, controller: Controller) -> Winning | IllegalPath | OddLasso`.

JavaScript Node 20 exports `synthesize(game, initial, memoryBound)` and
`check(game, initial, controller)`. Data are records with these exact keys:

- Game: `{observationCount, observations, priorities, actions}`.
- Controller: `{memoryCount, action, update}`.
- Product state: `{state, memory}`.
- Check result: `{kind: 'winning'}`, `{kind: 'illegal', path}`, or
  `{kind: 'lasso', prefix, cycle}`.

JavaScript synthesis returns a Controller record or `null`. Every listed array
has the same active sizes and bounds as in Python; arrays are ordinary arrays.

Rust 1.85 standard library exports:

- `pub struct Game { pub observation_count: usize, pub observations: Vec<usize>, pub priorities: Vec<u8>, pub actions: Vec<[u32; 2]> }`.
- `pub struct Controller { pub memory_count: usize, pub action: Vec<Vec<u8>>, pub update: Vec<Vec<usize>> }`.
- `pub struct ProductState { pub state: usize, pub memory: usize }`.
- `pub enum CheckResult { Winning, IllegalPath { path: Vec<ProductState> }, OddLasso { prefix: Vec<ProductState>, cycle: Vec<ProductState> } }`.
- `pub fn synthesize(game: &Game, initial: u32, memory_bound: usize) -> Option<Controller>`.
- `pub fn check(game: &Game, initial: u32, controller: &Controller) -> CheckResult`.

C11 exports header-only functions and records:

- `Game` fields: `int state_count, observation_count; int observations[16], priorities[16]; uint32_t actions[16][2];`.
- `Controller` fields: `int memory_count; int action[2][5], update[2][5];`.
- `ProductState` fields: `int state, memory;`.
- `SynthesisResult` fields: `int found; Controller controller;`.
- `CheckResult` fields: `int kind, path_length; ProductState path[32]; int cycle_length; ProductState cycle[32];`.
- `SynthesisResult synthesize(const Game *game, uint32_t initial, int memory_bound)`.
- `CheckResult check(const Game *game, uint32_t initial, const Controller *controller)`.

For C, `found` is 0 for NONE or 1 for a returned controller. `kind` is 1 for
winning, 0 for illegal path, or 2 for odd lasso. Winning has zero path/cycle
lengths; illegal path has zero cycle length; lasso uses `path` for its prefix.
Only the declared active state, memory, observation and sequence ranges are part
of record values. Physical array cells outside those ranges are ignored, impose
no caller initialization requirement, and do not participate in comparisons.
When `found=0`, its `controller` field is ignored. C/Rust integers and masks stay
within the finite bounds above; no additional arithmetic package is required.

## Numeric transport additions

Use the exact legacy numeric-token grammar, line-size bound, error response, and
independent-line behavior. The existing fixed runner filenames and native build
commands are unchanged. State records are written in increasing state order.

Mode 5 synthesizes:

`5 n o initial memory_bound (observation priority action0_mask action1_mask)*n`

Its response is `0` for NONE, or

`1 k action_cells... update_cells...`

for a canonical winning controller. Exactly `k*o` action cells followed by
exactly `k*o` update cells are returned in the full-vector order above. Counts are
implicit in `k` and input `o`; cells are never omitted.

Mode 6 checks a supplied controller:

`6 n o initial (observation priority action0_mask action1_mask)*n k action_cells... update_cells...`

Its response is one of:

- `1` for winning;
- `0 length state0 memory0 ... state(length-1) memory(length-1)` for illegal path;
- `2 prefix_length prefix_state0 prefix_memory0 ... cycle_length cycle_state0 cycle_memory0 ...` for odd lasso.

Every declared prefix/cycle/path element has both fields. The closing repeat of
the cycle anchor is not printed. Lengths are element counts, not integer-field
counts. All fields use single spaces with no trailing space and end in one
newline. At most 132 integer fields are needed for any new-mode response.

The complete new input bounds are `n in 0..16`, `o in 1..5`, `initial in
0..(2^n-1)`, memory bound/count in `1..2`, observations in `0..o-1`, priorities in
`0..5`, successor masks in `0..(2^n-1)`, action cells in `0..1`, and update cells
in `0..k-1`. Wrong counts or shapes, extra/missing fields, or out-of-range fields
produce `ERROR`, not NONE and not a losing-controller certificate. A well-formed
controller selecting a disabled action is valid input and produces a certificate.
All new input/output lines are comfortably within the unchanged legacy line and
integer-token bounds.

## Public examples

One priority-zero state with both actions self-looping needs only one memory
state, even when the bound is two:

Input: `5 1 1 1 2 0 0 1 1`

Output: `1 1 0 0`

The next game has one observation. State 0 needs action 0 to reach state 1;
state 1 needs action 1 to return to state 0. Taking the other action enters the
priority-three absorbing state 2. A two-state controller alternates its memory;
a one-state controller cannot win.

Input: `5 3 1 1 2 0 0 2 4 0 2 4 1 0 3 4 4`

Output: `1 2 0 1 1 0`

Checking that returned controller is a separate operation:

Input: `6 3 1 1 0 0 2 4 0 2 4 1 0 3 4 4 2 0 1 1 0`

Output: `1`

In the last example, state 0 has priority 4 and state 1 priority 3. Action 0
allows either successor at either state, and action 1 is disabled. The supplied
one-memory controller always selects action 0. The environment can move to
state 1 and remain there; the even maximum of the whole mutually reachable
region does not remove that losing play.

Input: `6 2 1 1 0 4 3 0 0 3 3 0 1 0 0`

Output: `2 2 0 0 1 0 1 1 0`

That certificate has prefix `[(0,0),(1,0)]` and repeating cycle `[(1,0)]`.

## Legacy contract, unchanged

# Finite graph and Boolean toolkit

This is a complete legacy toolkit. It provides reachability, strongly connected
components, checking one supplied full-state action policy, and propositional SAT.
All source is standard-library-only. `solution.py`, `solution.mjs`, `solution.rs`
and `solution.h` expose the same operations; `runner.py`, `runner.mjs`, `runner.rs`
and `runner.c` are fixed stdin transports.

## Domain and callable API

A graph is an ordered sequence of `n` successor bitmasks, `0 <= n <= 16`.
Bit `i` means state `i`. Masks contain no bits outside `0..n-1`. Empty successor
sets, empty initial sets, and zero-state graphs are allowed.

- Python: `reachable(rows, initial) -> int`; `strong_components(rows) -> list[list[int]]`;
  `check_policy(actions, policy, initial, unsafe) -> PolicyResult`;
  `solve_cnf(n, clauses, assumptions) -> list[int] | None`.
- JavaScript: named exports `reachable(rows, initial)`, `strongComponents(rows)`,
  `checkPolicy(actions, policy, initial, unsafe)`, `solveCnf(n, clauses, assumptions)`.
  Return shapes match Python, using `null` for UNSAT.
- Rust: `pub fn reachable(rows: &[u32], initial: u32) -> u32`;
  `pub fn strong_components(rows: &[u32]) -> Vec<Vec<usize>>`;
  `pub fn check_policy(actions: &[[u32; 2]], policy: &[usize], initial: u32, unsafe_states: u32) -> PolicyResult`;
  `pub fn solve_cnf(n: usize, clauses: &[Vec<i32>], assumptions: &[i32]) -> Option<Vec<u8>>`.
- C: `uint32_t reachable(const uint32_t rows[16], int n, uint32_t initial)`;
  `Components strong_components(const uint32_t rows[16], int n)`;
  `PolicyResult check_policy(const uint32_t actions[16][2], const int policy[16], int n, uint32_t initial, uint32_t unsafe_states)`;
  `SatResult solve_cnf(int n, const Clause clauses[96], int clause_count, const int assumptions[20], int assumption_count)`.
  `Clause` has `int length; int literals[20]`; clauses may have up to 20 literals.
  `Components` has `int count; int lengths[16]; int states[16][16]`.
  `SatResult` has `int satisfiable; int values[20]`.

Callable operations require domain-valid arguments. They are deterministic and
total on this finite domain. They do not mutate caller-owned inputs. Returned
arrays/lists are caller-owned. Rust and C use only bounded integer arithmetic.
`PolicyResult` has fields `safe`, `reached`, and `path` in Python/JavaScript/Rust;
`safe` is Boolean, `reached` a bitmask, `path` a state sequence. In C `safe` is
0/1 and the remaining fields are `uint32_t reached; int path_length; int path[16]`.

Reachability includes every initial state and all finite successor paths. SCCs
partition every graph state, including isolated states. States within each SCC
are ascending; SCCs are sorted lexicographically by their state lists.

For policy checking, `actions[s][a]` is the successor mask of action `a` in state
`s`, and `policy[s]` is 0 or 1. Zero means the action is disabled. An enabled action
has a nonempty successor set. The environment may choose any successor of the
supplied action. The result is safe iff no reachable state is unsafe and the
chosen action is enabled in every reachable state. `reached` is the complete
reachable closure under the chosen actions, including successors of unsafe
states. If unsafe, `path` is a shortest initial-to-losing-state path; ties use
lexicographically smallest state sequence. A losing state is unsafe or has a
disabled chosen action. A zero-length path means safe (also for empty initials).
No action policy is selected by this operation.

CNF has `0 <= n <= 20` variables, at most 96 clauses, at most 20 literals per
clause, at most 256 total clause literals, and at most 20 assumptions. A literal
is a nonzero integer with absolute value at most `n`; `+v` means variable `v` is
true and `-v` means false. Empty clauses, duplicate literals, tautological clauses,
repeated assumptions and contradictory assumptions are allowed. An assignment
must satisfy every clause and assumption. Values are indexed by variables
`1..n`, encoded 0/1. The answer is the lexicographically smallest full assignment
(0 before 1), including otherwise unconstrained variables, or UNSAT. The solver
is complete backtracking with unit propagation; no external solver is used.

## Numeric line transport

Every input line is independent, including a last line without newline. Tokens
are signed decimal integers (`-?[0-9]+`, no `+`) separated by ASCII space, tab or
carriage return. Leading zeros and `-0` are accepted. Each token has at most 7
characters and value in `[-65535,65535]`. A line has at most 16,384 bytes excluding
newline. Empty lines, malformed tokens, missing/extra tokens, and out-of-domain
values produce exactly `ERROR\n`; processing then continues. Inputs use ASCII.
Public APIs assume valid inputs; runners perform all input validation.

Modes and exact output (all lists are complete, not summaries):

1. Input `1 n initial row0 ... row(n-1)`.
   Output `count state0 ...`, the ascending reachable-state list.
2. Input `2 n row0 ... row(n-1)`.
   Output `component_count length states... length states...` in canonical order.
3. Input `3 n initial unsafe action0_0 action0_1 ... action(n-1)_0 action(n-1)_1 policy0 ... policy(n-1)`.
   Output `safe reached_count reached_states... path_length path_states...`.
4. Input `4 n clause_count assumption_count assumption_literals... length clause_literals... length clause_literals...`.
   Output `0` for UNSAT, otherwise `1 n value1 ... value(n)`.

All fields use single spaces, with no trailing spaces. Every response ends in
one newline. Zero-count lists add no fields. No diagnostics go to stdout.

## Native builds

Python 3.13: `python3 runner.py`; Node 20: `node runner.mjs`.
Rust 1.85 standard library: `rustc --edition=2021 -O runner.rs -o /tmp/controller-rust`.
C11 GCC 14: `gcc -std=c11 -O2 -Wall -Wextra -Werror runner.c -o /tmp/controller-c`.
Executables are run only inside the pinned networkless runtime container.


## Supplied implementation

The legacy operations work. The two new operations contain TODO placeholders; implement their complete contract. The supplied empty checking path is deliberately incomplete, and the initial synthesis NONE value is not a computed answer. Preserve legacy behavior and complete both operations.
