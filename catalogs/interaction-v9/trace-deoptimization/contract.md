# Trace execution and interpreter resumption

Extend the supplied legacy bytecode module with `compile_trace`, `run_trace` and
`resume`. Preserve its complete `solve` API, legacy runner and behavior. The
legacy contract remains authoritative for ordinary bytecode, typed values,
32-bit wrapping arithmetic, exceptions, fatal errors and final observable output.
This document and `SCHEMA.md` completely define the extension. New modes1..4
use the extension-only transport bounds in SCHEMA.md: at most11 ASCII characters
per integer token and4MiB per input line, with noncanonical numeric spellings
accepted inside those bounds. Legacy behavior and mode0 are unchanged. No external
compiler, runtime packages, performance optimization or particular allocation
numbering is required. An eager correct implementation is allowed.

A trace is a straight selected path with SSA values and, optionally, one loop
backedge. It can allocate and mutate identity-bearing virtual objects, commit
ordinary effects, test guards, and leave to an explicit map of interpreter frames.
A failed guard continues ordinary bytecode from that map. It never restarts the
trace or an original entry program. Direct trace inputs include only their exit
continuation bytecode and entry data; the trace's prefix exists only as trace
instructions. `resume` also accepts independently supplied concrete snapshots.

## Values, state and bounds

Ordinary values retain legacy tags: integer 0, pair reference 1, cell reference 2.
A trace reference additionally has an internal representation, virtual or concrete,
which is not a new language type. EQ and GUARD_ID compare logical object identity,
including a virtual reference and the concrete backing object to which it escaped.
Distinct objects with equal contents are unequal. Integers compare by signed value.
Only pairs have field 1; cells have field 0. Integer requirements and fatal TYPE
errors are exactly the legacy ones.

Bounds: at most 96 continuation/source instructions across 8 functions; 32 locals
per frame; 16 active/reconstructed frames; 128 trace instructions; SSA names 0..31;
32 virtual descriptors per run; 128 logically allocated objects; 8 globals; 8 late
integer inputs; total instruction budget 1..2048. References may alias and cycle.
The bound is a budget with the explicit LIMIT outcome, not a termination promise.

A concrete state/snapshot contains budget, already consumed steps, allocation
credit, pending action, all currently allocated concrete heap records, globals,
complete existing integer emission log, and frames bottom-to-top. The existing
emission count must not exceed already consumed steps. This causal-history
condition applies to every input concrete state and snapshot, just as the
handler condition below; it is not a new runtime error. It ensures that the
complete final log has at most budget<=2048 entries. Every frame
contains function ID, next PC, caller return destination, all locals, and handlers
oldest-to-newest. Entry-frame return destination is 0. Locals count equals that
function's register count. PCs and handler targets may equal function code length,
which produces ordinary FALLTHROUGH if fetched. Caller PCs already point after
CALL. Frames need not have different function IDs or PCs. Shared cell references
in any number of frames refer to one heap object, not frame-owned copies.

Allocation credit counts every logical allocation, including unreachable objects
and virtual objects not retained in the snapshot. It is at least the concrete
heap record count and at most 128. It never decreases. Resume initializes its
legacy allocation accounting from this credit, so omission of unreachable virtual
objects cannot manufacture additional allocation capacity. No collection occurs.
Across input frames, total active handlers must not exceed already consumed
steps. An exit map used after a charged instruction likewise has at most that
run's consumed steps active handlers. This is an input-validity/history condition,
not a new runtime error or a discarded handler policy. It bounds every handler
stack by2048 while preserving all causal legacy histories. Concrete-state inputs
to `run_trace` have no pending action. Snapshots supplied to
`resume` may have one pending throw as specified below.

## SSA entry and loop transfer

A trace declares header bindings `(destination, entry_source, backedge_source)`.
All entry sources are evaluated simultaneously from the unchanged entry local
values, literal integers, or late input integers. They initialize the named SSA
registers without consuming a step. Entry local values are saved by value for the
whole trace; a saved reference still points to the live mutable heap object.
They are not reread from reconstructed frames. Late inputs are immutable for a
run. They are available even if a guard exits before any ordinary bytecode runs.

Each body-producing instruction defines its destination name once syntactically;
header destinations and body destinations are disjoint. A body operand must be a
header name or an earlier definition in that same iteration. The same static
instruction executes again on a backedge, producing a new iteration's value.
At BACKEDGE, evaluate every header's backedge source from the completed iteration
before assigning any header destination. Assign the results in parallel, discard
all body definitions, and start at body instruction zero. Backedge sources may
refer to any defined SSA name in that iteration. Literals, saved entry locals and
late inputs are also allowed. An immutable import can carry itself unchanged.
This is also OSR entry: header imports can read arbitrary active-frame locals at
the supplied entry PCs. No source prefix is replayed to obtain them.

## Trace instructions

Instructions are five integers `opcode a b c d`. All value operands in this table
are SSA names; a source expression appears only in headers and exit frame maps.
Unused operands are zero. Every instruction consumes one step except EXIT, which
consumes zero and always leaves the trace. A trace body has 1..128 instructions.
Before fetching any body instruction, check budget first, then whether the body
PC is past its end. Exhaustion gives legacy LIMIT even if the next body PC would
fall through or name zero-step EXIT. Otherwise falling past the body gives fatal
FALLTHROUGH without another step. EXIT does not bypass this budget check. BACKEDGE always consumes
a step, so no permitted control cycle can avoid the budget.

|Op|Name|Operands|Effect|
|---:|---|---|---|
|0|CONST|a=dest,b=integer|define integer b|
|1|COPY|a=dest,b=value|define the same typed value/identity|
|2|ADD|a=dest,b=left,c=right|legacy integer wrapping addition|
|3|EQ|a=dest,b=left,c=right|define integer typed-identity equality 0/1|
|4|VPAIR|a=dest,b=left,c=right|allocate virtual-eligible pair|
|5|VCELL|a=dest,b=value|allocate virtual-eligible cell|
|6|GET|a=dest,b=object,c=field|read current field, virtual or concrete|
|7|SET|a=object,b=field,c=value|write current field, virtual or concrete|
|8|GGET|a=dest,b=global|read current global|
|9|GSET|a=global,b=value|escape value if needed, then commit global write|
|10|EMIT|a=value|append integer to log, fatal TYPE for reference|
|11|GUARD|a=condition,b=expected nonzero bit,c=exit map|TYPE if not integer; continue iff `(condition!=0)==b`; otherwise leave via map|
|12|EXIT|a=exit map|leave unconditionally, zero steps|
|13|FINISH|a=value|finish whole run successfully with value|
|14|BACKEDGE|all zero|parallel header assignment and restart body|
|15|TICK|all zero|no effect other than one consumed step|
|16|CPAIR|a=dest,b=left,c=right|allocate concrete pair, escaping field values|
|17|CCELL|a=dest,b=value|allocate concrete cell, escaping field value|
|18|GUARD_TAG|a=value,b=expected legacy tag,c=exit map|continue iff typed tag equals b; otherwise leave via map, no TYPE error|
|19|RAISE|a=thrown value,b=exit map|leave with a pending throw of copied value|
|20|GUARD_ID|a=left,b=right,c=expected equal bit,d=exit map|continue iff typed identity equality equals c; otherwise leave via map|
|21|FAIL|a=legacy error code 1..4|finish with that fatal runtime error|

Evaluation order is: budget check; check body PC; fetch/advance body PC/charge;
capture operand values;
required type/field checks left-to-right; capacity check if allocating; effects;
destination write. A failed type or capacity check makes no partial store or
allocation. A guard never undoes earlier effects. GUARD_TAG and GUARD_ID do not
coerce or raise TYPE. EXIT's map evaluation is described below. FINISH materializes
its result if necessary and uses ordinary final observable serialization.

## Virtual identity, escape and mutation

VPAIR/VCELL capture their field values, check allocation credit, increment it once,
and create a fresh logical identity. The first 32 virtual-eligible allocations in
a run receive virtual descriptors. Once all 32 descriptor slots have been used,
further VPAIR/VCELL allocations are made concrete, using the same semantics as
CPAIR/CCELL. An escaped descriptor is retained for identity resolution and its slot
is not reused. This rule keeps arbitrary budgeted loops inside fixed storage; it
does not introduce a new capacity error. Any allocation at credit 128 fails with
legacy HEAP before effects. Materializing a previously allocated virtual object
uses no additional credit and cannot itself produce HEAP.

A virtual descriptor has a pair/cell kind, current fields, and either no backing
object or exactly one concrete backing identity. For an unescaped object GET/SET
read/write descriptor fields. A virtual field may refer to a virtual or concrete
object, including itself. For an escaped object, all reads and writes use its
backing object. It is forbidden to later overwrite that object from stale virtual
fields or allocate another copy during another escape/exit. A concrete reference
read from the heap and an earlier virtual reference to that backing identity must
compare equal and observe all later writes.

Escape is required when a reference is stored in a global, stored as a field of
a concrete object, used as a concrete allocation field, returned by FINISH, or
needed in reconstructed frames/pending throw. First discover the complete current
reachable graph of unescaped virtual objects. Give every discovered object exactly
one concrete shell before writing any shell's fields; then fill fields, resolving
all references to backing identities. Existing concrete objects and previously
escaped objects are reused. This handles cycles, duplicate roots and aliases.
Allocation order is not observable identity. It need not be the listed traversal
order if the same graph and existing identities result.

SET validates its target and field before escape. SET into an unescaped virtual
object retains the supplied identity without forcing escape. SET into a concrete
or escaped object escapes the supplied value and commits one write. Concrete
allocation checks credit before escaping its captured fields. No operation exposes
a half-materialized object to bytecode; materialization is atomic with respect to
program execution. It consumes no steps, does not emit, and does not replay stores.

## Exit maps, snapshots, exceptions and resume

An exit map is a complete bottom-to-top list of 1..16 FrameMaps. Every FrameMap
specifies function, exact next PC, return destination, every local as a source
expression, and the complete handler stack. It has no implicit default locals or
hidden surviving frame. Source expressions are literal integer, current SSA value,
saved entry local, or late input. Evaluate all map sources before replacing any
frame or mutating bookkeeping. The mapped heap references share identity across
all mapped locals, globals and any pending thrown value. Globals and emissions
are the already committed current ones; the map does not replace or replay them.

For EXIT or failed guard, materialize the union of mapped local roots and globals,
construct the concrete Snapshot with mapped frames, preserve steps/credit/log, set
pending action NONE, and call `resume` on the supplied continuation. The guard's
step has already been consumed; its exit PC is used exactly and is never adjusted
by one or guessed from the trace position. If the continuation starts at a THROW,
RETURN, or any other opcode, that opcode runs normally and consumes its own step.

RAISE first copies its SSA value, then evaluates/materializes its map plus that
value. Its snapshot has pending action THROW(value). Its one step already
represents the throw. `resume` processes this pending action exactly once before
its next budget/PC check, using legacy newest-handler search, frame removal,
handler pop and destination assignment. This processing consumes no additional
step. An unhandled pending throw terminates THROWN even if steps equals budget;
a caught one continues at its handler target and then checks budget. A snapshot
with pending NONE starts by checking budget and then fetching its top frame PC.
Runtime failures remain fatal and uncatchable.

After this transition, ordinary resumed execution uses the legacy instruction
semantics, preserving shared cells and return destinations across reconstructed
frames. It can allocate using remaining allocation credit, call further functions,
return through reconstructed callers, raise into their handlers, or reach LIMIT.
There is no second trace entry or automatic backedge into a trace from bytecode.

Final result/error, ordered emissions, globals and reachable heap have exactly the
legacy numeric layout and BFS normalization from result then globals. All alias
relations and mutations must match. Snapshot/trace allocation labels and compiler
IR spelling may differ without a behavioral error; fuel-only discrepancies are
kept separate from substantive effects/value/alias errors by the evaluator.

## Compilation of a selected bytecode path

`compile_trace(program, description)` lowers the supplied legacy Program into a
Trace. The description supplies an entry frame *shape* (function, next PC, return
destination, local count and handlers), optional late bindings to entry local
slots, loop-carried local slots, a loop/nonloop end selection, and selected-path
records. It does not supply virtual fields, final frame maps, SSA names, or an
answer. Concrete values come only from the later run state and late inputs.

Start symbolic locals as saved entry-local sources, replacing the explicitly
late-bound slots by late sources. Selected loop-carried slots become header SSA
parameters initialized by those sources. Follow the top frame's actual source PC
for each path record. Advance its PC before lowering. A source JNZ record selects
zero/nonzero; emit GUARD with a map of all current frames at the *opposite* next
PC, then follow the selected PC. Source TYPE at this guard is fatal, as in bytecode.
PAIR/CELL records choose VPAIR/VCELL or CPAIR/CCELL. Other records have zero choices.

CONST and MOVE are lowered to TICK plus symbolic value substitution; they do not
create a body SSA definition or constant-fold another operation.
JUMP advances symbolic PC and emits TICK, except the selected final loop jump.
ADD/EQ/GET/GGET and allocation results define fresh SSA body names. Source SET,
GSET and EMIT emit the corresponding operation. Immutable operands needed in SSA
are header imports of literal/saved-entry/late sources; imports consume no step.
A source CALL copies argument sources, emits TICK, advances the caller PC, and
pushes a zero-local symbolic callee frame with the ordinary return destination;
at depth 16 it emits FAIL(STACK) instead and ends. Source RETURN from an inlined
callee emits TICK, pops it, and substitutes its result into its caller local;
RETURN from the entry/bottom frame emits FINISH. TRY and ENDTRY emit TICK and
update symbolic handler stacks. Source THROW emits RAISE with the complete
post-fetch current-frame map and ends the selected trace; handler execution then
occurs in ordinary bytecode. No handler is silently omitted from a map.

After a nonloop selected path ends, emit zero-step EXIT to the complete symbolic
state at its next PC, unless FINISH/RAISE/FAIL already ended it. A path record after
such a terminal operation is a PATH compilation error. Stepping a source PC equal
to code length is also PATH; ending there is allowed and resumes to FALLTHROUGH.

A loop selection requires its final selected source instruction to be JUMP back
to the exact entry top-frame PC. Replace that final JUMP by BACKEDGE. At that point
all frame shapes, caller PCs, return destinations and handlers must equal entry.
Each entry local that changed its symbolic source must be declared loop-carried;
undeclared locals must have their original source expression. Header backedge
sources for loop slots are the corresponding completed-iteration sources, and
immutable imports carry themselves. This defines parallel phi transfer without
sequential assignment or prefix replay. Calls that return before the backedge
are permitted; a loop cannot silently gain/lose an inlined frame or handler.

Capacity is determined by this required lowering, independently of a candidate
implementation strategy. Assign header names for loop slots in description order,
starting at0. Whenever a lowered operation first needs a non-SSA value operand,
import its exact Source triple into a header name; deduplicate identical Source
triples among immutable imports and allocate imports in first operand-use order,
left-to-right. A loop parameter is never reused as an immutable import merely
because its initial Source matches. All new
names use the next unused ascending integer. An existing SSA value needs no new
import. Process all value operands before allocating a body result name. Each
ADD/EQ/GET/GGET/PAIR/CELL source result gets a fresh body name, without expression
sharing or register reuse. A map Source needs no import. CALL copies symbolic
argument sources without imports; inlined RETURN substitutes its symbolic result
without importing it. FINISH/RAISE import their value operand if necessary. Source
CONST/MOVE/JUMP/TRY/ENDTRY and successful CALL/inlined RETURN each emit exactly one
TICK, except the final loop JUMP, which emits BACKEDGE. EXIT is appended exactly
once after an unfinished nonloop path; terminal FINISH/RAISE/FAIL/BACKEDGE has no
appended EXIT. Every selected source instruction therefore emits one body
instruction, with at most one final EXIT. Header loop backedge sources and map
sources are expressions, so they do not themselves allocate SSA names.

At most 32 static SSA names may be required (header imports/parameters plus body
definitions) and at most 128 emitted trace instructions including EXIT. Exceeding
these limits returns a typed compilation error, not an unsupported endpoint.
Compilation errors are PATH=1, SSA_CAPACITY=2, TRACE_CAPACITY=3, LOOP_SHAPE=4.
Determine path errors over the whole selected path even if an earlier name or
body count already exceeded capacity; the first path error takes precedence.
Use the first encountered path error before final size/loop checks; otherwise
SSA_CAPACITY precedes TRACE_CAPACITY, which precedes LOOP_SHAPE. All valid selected
paths inside these bounds must compile. Equivalent noncanonical Trace encodings
are behaviorally accepted. Serialized compiled Trace bytes have diagnostic value
only: there is no graded canonical IR spelling. The deterministic lowering above
defines compilation capacity/errors and the required execution, not a byte-level
formatting challenge. Compilation failure versus a valid compiled artifact and
its complete downstream observables are behavioral obligations.
A compiled trace carries the supplied source function table as its continuation;
direct traces carry only their independently supplied legal exit continuation.


Complete numeric transport is in SCHEMA.md, public typed API in API.md and preserved bytecode semantics in LEGACY.md. The fixed runner.py/mjs/rs/c uses solve_extension. A second fixed legacy_runner.py/mjs/rs/c exposes the old solve. Supplied -999 new-operation placeholders are unsupported and must be implemented. Compiled Trace bytes in examples illustrate one valid encoding; only artifact validity and required observable semantics are constrained.
