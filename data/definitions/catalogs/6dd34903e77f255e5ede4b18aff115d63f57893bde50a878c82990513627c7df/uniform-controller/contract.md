# Fair controller extension of the complete working baseline

This TASK contains the four public documents below. References to their
filenames identify these included sections; no other document is needed for
the callable or numeric contract. TOOLCHAIN.md gives the fixed tools.

<!-- Included public document: CONTRACT.md -->

# Controllers under environment fairness assumptions

The supplied module already implements the complete working controller and
finite-graph baseline in `LEGACY.md`. Preserve every mode 1–6 and callable API
there, including its original domains and canonical output. Add only
`synthesize_fair` and `check_fair`, the types in `API.md`, and numeric modes 7/8
in `SCHEMA.md`. The baseline `Game`, `Controller` and `ProductState` types retain
their meanings. Only the new operations use the smaller domain below.

All requirements are public. Any algorithm that implements them within the
shared execution resources is allowed. No particular graph, SAT, game-solving
or controller-enumeration algorithm is required.

## New-operation domain

A game for a fairness operation has `0 <= n <= 16` concrete states, numbered
`0..n-1`, and `1 <= o <= 4` observations. Its existing fields are:

- `observations[v]` in `0..o-1`;
- `priorities[v]` in `0..5`;
- two successor masks `actions[v][0]`, `actions[v][1]` in `0..2^n-1`.

The initial concrete-state mask is in `0..2^n-1`. A supplied controller has
`k` in `1..2`, complete `k`-by-`o` action/update tables, action cells in `0..1`
and update cells in `0..k-1`. Synthesis has a memory bound in `1..2`.
Unreachable cells and observations absent from the game remain present.

An ordered list contains `f` fairness assumptions, where `0 <= f <= 2`.
Each `FairnessAssumption(request, grant)` contains two concrete-state masks in
`0..2^n-1`. Both may be zero; they may overlap or be equal. Pairs may repeat.
No inclusion or disjointness condition is imposed. List order and duplicate
pairs do not change the conjunction they express. These are masks of concrete
states, not observations, memory states, product states, actions or edges.

## Product transitions, unchanged

Initial product states are `(v,0)` for every `v` in `initial`. There is no memory
update before the first action. At `(v,m)`, choose

`a = controller.action[m][game.observations[v]]`.

If `game.actions[v][a] == 0`, that play loses immediately. Otherwise the
environment chooses any `w` in that mask, and the successor product state is

`(w, controller.update[m][game.observations[w]])`.

The memory argument is the old memory; the lookup uses the successor's
observation. The same complete controller governs every initial state and every
environment choice. There is no separate action choice for hidden states with
the same observation and memory. A product state's priority is that of its
concrete state. Product-state order uses code `v*k+m`.

## Fair infinite plays and winning

For an infinite product-state play `q0,q1,...`, let `Inf` be the concrete states
that occur infinitely often after forgetting memory. Assumption `(R,G)` holds
on this play exactly when

`Inf intersects R  =>  Inf intersects G`.

The play is **fair** iff every listed assumption holds. Thus a request seen only
finitely often imposes no recurring grant obligation. A grant may occur without
a request. Request/grant occurrences in a finite prefix do not determine
fairness. If the same concrete state recurs in either memory state, it counts
as that concrete state's recurrence. No observation occurrence, action
enabledness, unused edge or unselected action creates a fairness event.

An infinite fair play wins exactly when the largest priority occurring
infinitely often is even. An unfair infinite play is ignored by this winning
obligation; it is not itself a losing counterexample. The environment is not
required to leave a state or use every edge except insofar as the stated
request/grant implications constrain its recurring states.

A controller wins iff both conditions hold:

1. No finite product path from any initial product state reaches a disabled
   selected action.
2. Every fair infinite product play from every initial product state has even
   maximum recurring priority.

Condition 1 is unconditional. It is not excused because the failed finite path
has no fair infinite continuation, or because no fair infinite play exists
anywhere under this controller. If no disabled selected action is reachable and
there is no fair infinite play, condition 2 holds vacuously and the controller
wins. With `f=0`, all infinite plays are fair and the winning predicate equals
the old `check` predicate on the shared smaller domain.

There is no new unsafe-state parameter. The `unsafe` mask and finite-failure
semantics of legacy `check_policy`/mode 3 remain unchanged; fairness never alters
that operation. New fairness operations have only the disabled-action finite
failure described above.

An empty initial mask is vacuously winning, including `n=0`, for every
well-formed supplied controller. Unreachable disabled actions and unreachable
fair or unfair recurrent regions do not affect the answer. Finite prefix
priorities may exceed every recurring priority without changing parity.

## Synthesis and table ordering

`synthesize_fair(game, initial, assumptions, memory_bound)` returns `NONE` iff
there is no winning controller with `1 <= k <= memory_bound`. Otherwise:

1. Minimize `k`.
2. Minimize the full table vector lexicographically, with all action cells
   before all update cells, each memory-major then increasing observation:
   `action[0][0],...,action[k-1][o-1],update[0][0],...,update[k-1][o-1]`.

Every complete cell participates, even if unreachable or its observation is
absent. Integer order is `0 < 1`; for `k=1` every update cell is zero. Empty
initial sets therefore produce `k=1` and all-zero tables. Fairness assumptions
can affect the answer, but do not change least-memory or table-order rules.

## Complete finite counterexamples

`check_fair(game, initial, assumptions, controller)` returns `Winning` exactly
when the supplied controller wins. Otherwise it returns an `IllegalPath` or
`FairOddLasso` with these meanings. This operation checks that particular
controller; it does not synthesize or test minimality.

An `IllegalPath(path)` is nonempty, begins at `(v,0)` for an initial `v`, follows
valid product transitions between consecutive elements, and ends at a disabled
selected action. Every earlier state has an enabled selected action. No
transition is added for the final disabled action. Its path has no internal
repeated product state: all its elements are distinct. Its length is at most
`n*k <= 32`.

A `FairOddLasso(prefix, walk)` contains a nonempty prefix and an explicitly
closed nonempty-edge walk:

- The prefix begins at an initial product state and ends at `walk[0]`.
- Every consecutive prefix edge and every consecutive walk edge is a valid
  enabled product transition.
- `walk` has at least two elements and `walk[-1] == walk[0]`. The closing repeat
  is **included**, printed, and counted in its length.
- The largest priority among walk elements is odd. Mathematical witness validity
  does not require its first element to have that priority.
- For every `(R,G)`, either no concrete state in `walk` belongs to `R`, or some
  concrete state in `walk` belongs to `G`.

Repeating the edges of this walk forever is therefore a fair, odd-maximum
infinite play. The prefix's requests/grants/priorities impose no recurrence
restriction. It may intersect the walk anywhere.
The shared prefix endpoint / first walk element is identified when forming the
play; no extra transition or self-edge is required between those two printed
copies of the same anchor.

All prefix elements are distinct, and its length is at most `n*k`.
The walk may repeat **any** product state internally, including its anchor, and
has at most **1024 elements including the final closing repeat**. Fairness may
require a walk combining several cycles: neither a simple-cycle restriction nor
checking each individual simple cycle's fairness suffices. Closing only a
concrete state while its memory differs is invalid. A self-loop witness has two
equal product-state elements and requires a genuine enabled product self-edge.

These conventions differ from legacy `OddLasso`/mode 6: its cycle remains simple
with the closing repeat omitted. Legacy certificates are not reinterpreted.

## Exact checker tie rules

The exact answer is unique under the following rules:

1. If any disabled selected action is reachable, choose `IllegalPath` before
   any infinite-play certificate. Minimize `(path_length, path_codes)` over
   valid simple paths to disabled selected actions.
2. Otherwise consider every valid bounded `FairOddLasso` above. Let `p` be its
   largest walk priority. For exact selection, restrict candidates to those
   whose first walk element has priority `p`. Let `a` be that first product-state
   code. Minimize
   `(p, a, prefix_length, prefix_codes, walk_length, walk_codes)`
   lexicographically.

Here each code list is compared by ordinary lexicographic integer comparison.
In rule 2, `p` is one of `1,3,5` and the anchor has priority `p`. Lower `p` wins
before anchor, path or walk length; lower anchor wins before prefix length.
For the selected anchor the prefix is the shortest lexicographically first
path, and the walk is the shortest lexicographically first qualifying fair
closed walk. Walk comparison includes the explicit closing anchor element.
Internal repetitions are allowed throughout this minimization.

## Why the certificate bounds are complete

Write `V=n*k<=32`. A reachable finite disabled failure has a simple path of at
most `V` elements. For an infinite fair odd-maximum play, its infinitely
recurring product states form a nonempty strongly connected set `S`. Beyond
some finite prefix, no other product state occurs. This set has odd maximum
priority and satisfies every concrete-state request/grant implication.

If `s=|S|>=2`, order its vertices beginning at an odd-maximum anchor and connect
successive vertices, including the last back to the first, by shortest paths
within `S`. Each has at most `s-1` edges. Their concatenation is a closed walk
visiting every vertex of `S`, so it preserves fairness and odd maximum. It has
at most `s*(s-1)` edges and `s*(s-1)+1` explicitly written elements including the
closing repeat. At `s<=32`, this is at most `993`. If `s=1`, recurrence supplies
a self-edge and the explicitly closed walk has two elements. A simple prefix
to its anchor has at most `V` elements.

Thus every losing controller has a required certificate and the 1024-element
walk capacity includes the final repeated start with margin. A shorter walk
may visit only part of `S`; the canonical minimization is over all valid fair
walks, not over one chosen decomposition or a whole maximal SCC. Conversely,
every valid certificate above proves an actual losing finite or fair infinite
play. A reachable even-priority vertex outside a recurrent walk does not make
that particular play winning.

## Exactness and conservative behavioral equivalence

Exact synthesis compares the prescribed least-memory/full-vector controller;
exact checking compares the prescribed certificate and numeric spelling.
Behavioral interpretation may accept a different complete winning controller
within the supplied bound, or a different valid bounded complete losing
certificate for the supplied controller. A table-order/minimality or valid
certificate-order discrepancy alone is not a losing-play disagreement.

Behavioral validity still checks every transition, memory update, finite
failure, parity maximum and request/grant implication. In particular an unfair
odd walk cannot prove losing, an even walk cannot prove losing, and a concrete
cycle that does not close in memory cannot prove losing. A valid fair odd
certificate may demonstrate losing even if a disabled path also exists; its
kind-precedence discrepancy is then exact-only. A malformed, partial,
out-of-domain or over-cap certificate is not accepted as a semantic witness.
Rotating a valid closed walk to a lower-priority anchor is also behaviorally
valid when its prefix reaches that actual anchor; it misses the exact anchor
rule. Its odd maximum is still computed over the entire walk, never from its
first element alone.
Neither an unvalidated positive `Winning` claim nor an incorrect `NONE` is made
equivalent by formatting or by the presence of unfair paths.

## Ownership, arithmetic and execution

APIs accept domain-valid arguments, are deterministic and total, do not mutate
caller-owned inputs, and return caller-owned active arrays/records. Numeric
transport validates shapes and bounds as specified in `SCHEMA.md`. No native
integer wider than 32 bits or external arithmetic package is needed: concrete
masks use at most sixteen bits, product codes are at most 31, and capacities are
finite counts. New outputs fit the unchanged legacy line limit.

The fixed transport/build interface, source-size cap, pinned runtime and shared
execution resources remain those in `TOOLCHAIN.md`. All finite inputs in this
full domain remain legal;
the contract imposes no preferred solver or case-specific shortcuts.

<!-- Included public document: API.md -->

# Fairness API additions

`CONTRACT.md` defines semantics and canonical ordering. `LEGACY.md` defines every
existing API; they remain implemented and unchanged. These additions use the
existing `Game`, `Controller`, `ProductState`, `Winning`, `IllegalPath` and C
`SynthesisResult` representations. There is no new game or unsafe-state field.

All four languages receive the same full domain: `n` in `0..16`, `o` in `1..4`,
`f` in `0..2`, and controller memory count/bound in `1..2`. An assumption's
`request` and `grant` are concrete-state bitmasks with no bits outside `0..n-1`.
Assumption order is preserved as input data but has no semantic effect beyond
the conjunction. Zero, overlapping, identical and duplicate pairs are legal.

The two new functions do not mutate inputs. Each returned active array/list is
caller-owned. Inputs to callable APIs are already well-formed; the fixed runner
performs numeric transport validation. New APIs are total on this finite domain.

## Python

Add these frozen dataclass records and alias:

```python
@dataclass(frozen=True)
class FairnessAssumption:
    request: int
    grant: int

@dataclass(frozen=True)
class FairOddLasso:
    prefix: list[ProductState]
    walk: list[ProductState]

FairCheck = Winning | IllegalPath | FairOddLasso
```

Export:

```python
def synthesize_fair(
    game: Game,
    initial: int,
    assumptions: list[FairnessAssumption],
    memory_bound: int,
) -> Controller | None: ...

def check_fair(
    game: Game,
    initial: int,
    assumptions: list[FairnessAssumption],
    controller: Controller,
) -> FairCheck: ...
```

The shown ellipses specify signatures, not supplied implementation bodies.
`None` means no winning controller within the bound. `FairOddLasso.walk`
includes both its first anchor and the final equal closing anchor, unlike the
existing `OddLasso.cycle` field. A winning result is the existing `Winning()`;
an illegal result is the existing `IllegalPath(path)`.

## JavaScript

Add named exports:

```javascript
synthesizeFair(game, initial, assumptions, memoryBound)
checkFair(game, initial, assumptions, controller)
```

Existing Game/Controller/ProductState keys remain those in `LEGACY.md`.
Each assumption is exactly `{request, grant}`. Synthesis returns an ordinary
Controller record or `null`. A FairCheck result is one of:

```javascript
{kind: 'winning'}
{kind: 'illegal', path: [/* ProductState records */]}
{kind: 'fair_lasso', prefix: [/* ProductState records */],
                     walk: [/* ProductState records including closing anchor */]}
```

All arrays are ordinary arrays with the complete active sizes in the contract.
No assumption is attached by mutating the caller's Game record.

## Rust

Add public types and functions, using the same standard-library toolchain and
existing public Game/Controller/ProductState records:

```rust
pub struct FairnessAssumption {
    pub request: u32,
    pub grant: u32,
}

pub enum FairCheck {
    Winning,
    IllegalPath { path: Vec<ProductState> },
    FairOddLasso { prefix: Vec<ProductState>, walk: Vec<ProductState> },
}

pub fn synthesize_fair(
    game: &Game,
    initial: u32,
    assumptions: &[FairnessAssumption],
    memory_bound: usize,
) -> Option<Controller>;

pub fn check_fair(
    game: &Game,
    initial: u32,
    assumptions: &[FairnessAssumption],
    controller: &Controller,
) -> FairCheck;
```

Every returned vector is owned. The API does not require changing or replacing
the existing `CheckResult` enum or its old `OddLasso` variant. Deriving traits or
using internal helper types is optional and cannot change these public fields.

## C11

Retain the complete existing header interface. Add:

```c
typedef struct {
    uint32_t request, grant;
} FairnessAssumption;

typedef struct {
    int kind;
    int path_length;
    ProductState path[32];
    int walk_length;
    ProductState walk[1024];
} FairCheck;

SynthesisResult synthesize_fair(
    const Game *game,
    uint32_t initial,
    const FairnessAssumption assumptions[2],
    int fairness_count,
    int memory_bound);

FairCheck check_fair(
    const Game *game,
    uint32_t initial,
    const FairnessAssumption assumptions[2],
    int fairness_count,
    const Controller *controller);
```

These are header-only callable functions, as in the baseline. A fairness array
has two physical slots; only its first `fairness_count` slots are active. For
`fairness_count=0`, no slot may be read and a null pointer is permitted. With
positive count the pointer addresses that many initialized active records.

The existing Game still has physical state capacity 16 and observation capacity
5 in Controller; fairness calls use at most 16 states and 4 observations. Inactive
physical cells impose no initialization requirement and do not participate in
results, ordering, comparison or fairness. Existing `SynthesisResult.found` is
0 or 1; its controller is ignored when 0.

For FairCheck, `kind=1` is winning, `kind=0` is illegal path, and `kind=2` is a
fair odd lasso. Winning has both lengths zero. Illegal has active `path` and
`walk_length=0`. Fair lasso uses `path` for the prefix and active `walk`, including
its closing repeat. Only active elements are result values. Other physical
elements are ignored. No heap ownership or free function is introduced for
these by-value C records. The old `CheckResult` layout remains unchanged.

## Shared sizes

A new-operation product graph has at most 32 states. Illegal paths/prefixes have
at most 32 elements. New lasso walks have 2..1024 elements including the final
repeated start. The existence proof in `CONTRACT.md` gives at most 993 elements
for some witness whenever any fair losing infinite play exists. Full tables
contain exactly `k*o` action cells followed by exactly `k*o` update cells.

No result omits unreachable table cells, uses a hash/count in place of a path,
or represents a recurring region without its complete concrete walk. Alternate
internal algorithms and storage choices are allowed; only the public active
values and specified behavior are required.

<!-- Included public document: SCHEMA.md -->

# Numeric fairness modes 7 and 8

The old modes 1–6, including their domains, exact results and malformed-input
behavior, remain those in `LEGACY.md`. The fixed runner dispatches new modes 7
and 8 to the API in `API.md`. Each line is independent, including a last line
without newline. No new endpoint is implicit in these packets.

## Tokens and framing, unchanged

Input is ASCII. Tokens match `-?[0-9]+` without a plus sign, are separated only
by ASCII space, tab or carriage return, have at most seven characters, and have
integer value in `[-65535,65535]`. Leading zeroes and `-0` are accepted. Input
lines have at most 16384 bytes excluding a terminal newline. Leading/trailing
permitted whitespace is accepted. A terminal carriage return is permitted
whitespace; an internal carriage return remains an ordinary separator.

Empty lines, wrong counts/shapes, malformed tokens, missing/extra fields and
out-of-domain values produce exactly `ERROR\n`, then processing continues.
There is no new unsupported-mode result. Well-formed games with no winning
controller return NONE; well-formed controllers selecting disabled actions
return a finite certificate. Neither situation is malformed input.

All exact output fields use one ASCII space, no leading/trailing space and one
terminal LF. No diagnostics go to stdout. Counts below are element counts,
never counts of scalar integer fields. All arrays are complete.

## Mode 7: synthesize under fairness

```text
7 n o initial memory_bound f
  (observation priority action0_mask action1_mask) repeated n times
  (request_mask grant_mask) repeated f times
```

The displayed line breaks are explanatory only; a packet is one input line.
State records are in increasing concrete-state order. Assumptions are in their
supplied list order. No controller tables follow a mode-7 input.

Response:

```text
0
```

for NONE, or:

```text
1 k action_cells... update_cells...
```

for the least-memory, lexicographically first complete winning controller.
There are exactly `k*o` action fields, then exactly `k*o` update fields, both
memory-major then observation-major. Update fields for `k=1` are present and
all zero. The output does not repeat `o` or the assumptions.

## Mode 8: check a supplied controller under fairness

```text
8 n o initial f
  (observation priority action0_mask action1_mask) repeated n times
  (request_mask grant_mask) repeated f times
  k action_cells... update_cells...
```

Exactly `k*o` action fields and exactly `k*o` update fields follow `k`.
There is no synthesis bound or certificate in this input.

Winning response:

```text
1
```

Disabled selected action response:

```text
0 path_length state0 memory0 ... state(path_length-1) memory(path_length-1)
```

Fair odd infinite-play response:

```text
2 prefix_length prefix_state0 prefix_memory0 ...
  walk_length walk_state0 walk_memory0 ... walk_state(walk_length-1) walk_memory(walk_length-1)
```

Again the response is one line. Every product-state element has both fields.
The prefix ends at the first walk element. The final walk element equals the
first walk element and is **printed and included in `walk_length`**. Internal
repetitions, including additional occurrences of the anchor, are permitted.
This is a nonempty-edge closed walk, not a simple cycle.

The exact kind/ordering rules are those in `CONTRACT.md`: disabled paths first;
otherwise minimize `(odd_maximum_priority, anchor_code, prefix_length,
prefix_codes, walk_length, walk_codes)` with `code=state*k+memory`. For exact
selection the walk's first element must have its largest odd priority. The same fields are used for
noncanonical but behaviorally valid alternate certificates; validators still
check the entire walk and all fairness implications. A valid rotation starting
at a lower-priority element remains behaviorally valid when the prefix ends at
that actual anchor.

## Complete new field bounds

| Field | Bound |
|---|---|
| `n` | `0..16` |
| `o` | `1..4` |
| `initial`, every action/request/grant mask | `0..2^n-1` |
| `memory_bound`, `k` | `1..2` |
| `f` | `0..2` |
| observation | `0..o-1` |
| priority | `0..5` |
| action table cell | `0..1` |
| update table cell | `0..k-1` |
| output product-state concrete field | `0..n-1` |
| output product-state memory field | `0..k-1` |
| illegal path / lasso prefix length | `1..n*k` |
| lasso walk length | `2..1024`, including closing repeat |

The two active tables retain all cells when the game has zero states or absent
observations. A zero initial set does not waive any input shape or bound. With
`n=0`, all masks must be zero; direct checking returns winning, and synthesis
returns the canonical one-memory all-zero full tables. No zero-state output
contains a product-state field. With `f=0`, no request/grant fields occur.

Numeric counts make the input unambiguous. Mode 7 contains exactly
`6+4*n+2*f` integers; mode 8 contains exactly `6+4*n+2*f+2*k*o` integers.
These maxima are 74 and 90. Every new input integer is at most 65535. With
minimally spelled integers and one space between fields, even a conservative
five-characters-per-token estimate needs at most 539 bytes excluding newline.
Using seven characters for every token and one space between tokens requires
at most 719 bytes. Additional permitted separator padding is legal up to the unchanged
16384-byte line bound; leading zeroes do not create a smaller line-size cap.

## Witness storage and maximum output

At most `V=n*k=32` product states exist. As proved in `CONTRACT.md`, a fair
losing recurrent set with `s>=2` vertices yields a closed walk with at most
`s*(s-1)` edges and `s*(s-1)+1<=993` positions **including the final repeat**.
A one-vertex recurrent set supplies a self-loop written as two equal positions.
Capacity 1024 therefore contains a complete witness for every legal losing
controller. Exact canonical minimization still examines all valid walks rather
than requiring that particular constructive decomposition.

A maximum-cap new lasso response contains
`1+1+2*32+1+2*1024 = 2115` integer fields. Its product-state scalar fields are
at most two digits for states (`state<=15`) and one for memory (`memory<=1`);
the two counts need at most two and four digits. It therefore uses at most
5290 bytes including spaces and LF.
The bound covers a closing repeat and all interior repetitions. A synthesis
response has at most eighteen integer fields. No output is truncated, summarized,
hashed or split over lines.

The C FairCheck record declares 32 prefix/path and 1024 walk ProductState slots,
plus three integer fields (`kind`, `path_length`, `walk_length`). With the pinned
runtime's 32-bit `int` and the existing two-int ProductState, this is 8460 bytes.
Its inactive slots remain ignored. These are fixed result-storage capacities,
not limits on which legal internal algorithm or storage representation is used.

## Legacy distinction

Modes 1–6 remain accepted over their original larger domains. In particular,
mode 6's old simple `OddLasso.cycle` still omits its closing repeat and has
maximum length 32. A mode-8 `FairOddLasso.walk` includes that repeat and may
revisit product states internally. These two formats must not be silently
converted by dropping or inventing an endpoint. Fairness has no effect on any
legacy mode, including mode 3's unsafe mask.

<!-- Included public document: LEGACY.md -->

# Working controller and finite-toolkit baseline: modes 1–6

All APIs and numeric modes in this companion are already implemented in the
supplied working module. Preserve their complete existing behavior and larger
original domains. The extension request is only the two fairness operations
and modes 7/8 in CONTRACT.md, API.md and SCHEMA.md. Statements below referring
to controller operations as "new" describe their introduction relative to the
finite toolkit; they do not request reimplementation or expose placeholders.

The text below preserves the existing normative modes 1–6 contract. Historical
opening instructions to add modes 5/6 and the final placeholder description have
been removed because these operations are now the working baseline. Native
commands use the fixed filenames and pinned environment in TOOLCHAIN.md.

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


