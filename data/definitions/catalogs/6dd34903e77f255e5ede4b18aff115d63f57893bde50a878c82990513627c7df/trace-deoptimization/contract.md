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


# Public native extension API

Keep every legacy type, function, module entry point and fixed legacy runner.
Add typed `Trace`, `TraceInstruction`, `Source`, `Binding`, `FrameMap`, `ExitMap`,
`TraceDescription`, `Snapshot`, `Continuation`, `CompileError`, `Observable` and
complete operations with these semantics:

- `compile_trace(program, description) -> Trace | CompileError` performs the
  selected-path lowering in CONTRACT.md. The returned Trace owns its Continuation.
- `run_trace(trace, concrete_state, late_inputs) -> Observable` copies the supplied
  state, executes the trace, materializes any exit and invokes resume to completion.
- `resume(snapshot, continuation) -> Observable` copies the supplied snapshot,
  processes its pending action once, and executes ordinary bytecode to completion.
- `solve_extension(packet) -> str/String/char*` implements the new runner modes.

Python uses snake_case functions and tagged dataclasses/enums. JavaScript exports
snake_case entry points and ordinary typed-shape classes/closed tag enums; internal
methods may retain camelCase. Rust uses public functions and Result for compilation
errors. C exposes functions in solution.h and an explicit tagged CompileResult;
returned solve_extension text is module-owned until its next call, matching solve.
The exact in-memory containers are implementation choices; the complete portable
schemas and behavior are public. Parser/serializer helpers for Trace and Snapshot
must roundtrip all fields, identities, frame order and handler order. A Trace or
Snapshot never retains an opaque pointer to an original solver invocation.

All values passed to these APIs satisfy the portable schema. Public structures
expose every operand, virtual-reference identity/backing relation while running,
map source, frame/handler, state counter and continuation; no hidden host code or
unserialized AST is part of their meaning. `run_trace` and `resume` do not mutate
their caller-owned input state. The compile-once runner uses this isolation for
two late-input runs. Virtual descriptors are runtime state, not precomputed input
final heap records. Eager representations are allowed if they preserve all public
values, identities, effects, LIMIT and resumption behavior.


# Numeric extension schema

All schema values are decimal integers, indices zero-based. All counts are explicit.
For new extension modes1..4, each integer token consists of ASCII decimal digits
with an optional leading + or - and is at most11 ASCII characters. Leading zeros
and a leading + are accepted within that bound; mode selection uses its integer
value. Each request line in modes1..4 is at most4194304 bytes (4MiB), excluding
its line ending. These transport limits retain every structural maximum below;
they do not require canonical Trace/IR spelling. Mode0 and the original legacy
runner retain their legacy contract.
Spaces/newlines in this document are explanatory; every runner request is one line.
Malformed schema and invalid references are outside this API. Compilation errors
for syntactically valid descriptions are defined in CONTRACT.md. Input heap labels
are implicit record indices; reference tags must match their target record kinds.

`Value = tag payload`, tags 0 integer, 1 pair, 2 cell. Integer payload is signed
32-bit; reference payload is a concrete heap index. `HeapRecord = 1 Value Value`
or `2 Value`. Cyclic/forward references are allowed. `Source = kind x y`:

|Kind|Meaning|Constraint|
|---:|---|---|
|0|literal integer x|y=0, x signed32|
|1|current SSA register x|y=0, x=0..31 and defined at use|
|2|saved entry frame x local y|frame/local exist in the entry state|
|3|late integer input x|y=0, x below trace late_count|

`Handler = target destination`. `Frame = function pc return_destination local_count
Value... handler_count Handler...`. `FrameShape` has the same fields except no
local Value entries. `FrameMap` replaces each Frame Value by Source.

`Snapshot = budget steps allocation_credit pending_kind pending_Value heap_count
HeapRecord... global_count Value... emission_count integer... frame_count Frame...`.
Pending kind 0 means NONE and its Value must be integer0; kind1 means THROW(value).
Budget 1..2048, steps0..budget, credit heap_count..128; globals0..8, heap0..128,
frames1..16, log0..2048 with emission_count<=steps. This condition applies to
both ConcreteState inputs and standalone Snapshot inputs. Frame handler count0..2048; total handlers across frames
at most2048 and no greater than steps. At an executed exit-map use the mapped
total handler count must not exceed the steps consumed at that point. Heap records may include unreachable concrete allocations. Snapshot
output IDs are portable labels: their spelling alone is not a semantic assertion.
`ConcreteState` is the same schema with pending NONE. Every input reference in
locals/globals/pending/heap must exist; no virtual descriptor appears in this wire.

`Continuation = function_count Function...`, 1..8 functions. Each `Function` is the
legacy `arity register_count instruction_count Instruction...` record with legacy
five-number instructions. The entire table has1..96 instructions, valid jumps,
calls and argument ranges, and matching Frame local counts. Budget and globals
come from the state, so are not repeated in Continuation. All frame/handler PCs
must be valid in this table. Direct continuations are complete executable suffixes
and callees for the listed exits, with their own PCs starting at0; no original
prefix program is supplied or inferred.

`Trace = late_count binding_count Binding... instruction_count TraceInstruction...
exit_count ExitMap... Continuation`. `Binding = destination entry_Source
backedge_Source`; destination0..31. Binding count0..32. Entry sources may have kind
0,2,3, never SSA. Backedge sources may use all Source kinds. Nonloop traces still
provide a backedge source (normally the binding's own SSA value), which is unused.
Body instructions are the five-number records in CONTRACT.md, count1..128. SSA
destinations are distinct from each other and from all bindings. Every SSA use in
the body is a binding or prior body definition in the current iteration. Exit-map
SSA sources must be defined at every instruction that uses that exit. Exit maps
count0..128. `ExitMap = frame_count FrameMap...`,1..16 frames. Each instruction's
map/global/SSA/field indices must exist. GUARD expected bits and GUARD_ID expected
bits are0/1; GUARD_TAG tag0..2; FAIL error1..4. BACKEDGE requires that every binding's
backedge SSA sources are defined before that BACKEDGE. Any body after a terminal
EXIT/FINISH/BACKEDGE/RAISE/FAIL is allowed only if unreachable and is not executed;
all input trace records still satisfy static shape rules.

`Description = late_count entry_frame_count FrameShape... late_binding_count
(frame local late_index)... loop_slot_count (frame local)... end_kind path_count
PathRecord...`. End kind0 means nonloop EXIT,1 means a final source JUMP backedge.
Entry frames1..16 and their shapes must be valid in the source Program functions.
Entry total handler count plus path_count must be at most2048, so every generated
map fits the public handler bound even before a concrete run state is selected.
Late count0..8; late bindings are distinct local slots with valid late indices.
Loop slots are distinct entry local slots, count0..32; nonloop descriptions have
zero loop slots. Path count0..128. `PathRecord = branch_expectation allocation_policy`.
For JNZ, branch expectation0/1 selects zero/nonzero, allocation policy0. For source
PAIR/CELL, allocation policy0 selects virtual-eligible,1 concrete; branch expectation
is0. All other source opcodes require both zero. Choice validity is checked at the
visited source instruction. A wrong choice shape is PATH. A description contains
no expected concrete values. Its source Program is the entire legacy packet,
including budget, initial integer globals and arguments; the compiled artifact
uses its function table and the description's explicit entry shape. At run time
state frame shape and all globals/local counts match the compiler description;
concrete local/global values, heap, effects, steps and late integers may differ.

## Fixed runner modes

The original legacy runner remains unchanged. A new fixed extension runner calls
`solve_extension(line)` and reads these modes. A delimited block is always
`token_count tokens...`; counts cover exactly that one schema, not its count.
`LateInputs = count integer...`, matching Trace/Description late_count.

- `0 legacy_packet`: return the original solve result, unchanged.
- `1 ProgramBlock DescriptionBlock StateBlock LateInputs`: compile; on success
  serialize/parse the Trace, run it and resume exits. Output `0 TraceBlock
  ObservableBlock`. Compilation error output is `1 error_code` only.
- `2 TraceBlock StateBlock LateInputs`: direct run, returning the legacy-shaped
  Observable only. No original source Program is present in this mode.
- `3 SnapshotBlock ContinuationBlock`: call resume, returning Observable only.
- `4 ProgramBlock DescriptionBlock StateBlock LateInputsA LateInputsB`: compile
  once; serialize/parse Trace; run twice with independent fresh copies of the same
  entry state and the two late-input vectors. Output `0 TraceBlock
  ObservableBlockA ObservableBlockB`, or `1 error_code` on compilation error.

`Observable` is precisely the complete legacy final-output schema: status, total
steps, typed result/error, complete ordered integer emissions, global values,
complete reachable heap. Its surrounding block token count, where present, makes
compiler-artifact diagnostics separable from behavioral outcomes. Trace bytes
are diagnostic-only; equivalent Trace encodings and allocation labels are accepted. Snapshot and
Trace native APIs expose typed state; serialization accepts equivalent identity
labels. All modules remain standard-library-only. The baseline runner is retained
verbatim alongside the new fixed runner; whole-file replacement of solution
source is allowed. There is no source-output-size restriction in this contract.


# Linked traces and repeated interpreter entry

Extend the supplied working trace module. Preserve every old API and all numeric
modes 0..4, including charging, error precedence and portable Trace semantics.
The supplied module already implements those operations completely. The old
CONTRACT.md, API.md and SCHEMA.md remain authoritative except for the new
operations explicitly defined here. This feature adds mode 5, whose complete wire
format is LINKED_SCHEMA.md, and the APIs in LINKED_API.md. No optimizer, native code generator, external package, allocation
order or canonical compiler IR is required. Eager objects and data interpreters
are allowed.

## Bundle and routes

A `TraceBundle` contains 1..8 `LinkedNode` values. A node owns a complete old
`Trace`, an exact bottom-to-top entry frame shape, and one route binding for every
Trace exit map. Node IDs are indices in bundle order. All node continuations
have identical function tables as mathematical records, although numeric token
spellings may differ. This one table is the bundle's complete bytecode program.
Direct bundles may contain only suffixes/callees for their exits; no source prefix
or source description is inferred. A bundle has an ordered list of distinct
registered entry-node IDs. Their entry shapes must be pairwise different.
Unregistered nodes can still be entered by explicit links. Duplicate shapes of
unregistered nodes are allowed.

A frame shape consists of function, next PC, return destination, register count,
and the complete ordered handler list. Shape matching compares every field of
every frame, including stack depth and handler order, but no local values. Shapes
use the old continuation validity rules. Entry-frame return destination is zero.
Caller PCs already follow their CALL. A `FrameMap` has the shape obtained by
discarding its local Source expressions.

Each exit binding contains a public label 0..127 and a `Route`:

| Kind | Meaning | Target field |
| --- | --- | --- |
| 0 INTERPRET | Process a pending throw, then execute one ordinary bytecode instruction before entry lookup | 0 |
| 1 DISPATCH | Process a pending throw, then permit entry lookup immediately | 0 |
| 2 LINK | Enter the named node immediately after mapping, without entry lookup | node ID |

Labels within a node are distinct. An exit binding's array position is the old
Trace exit-map index; its label is independent of that index. For LINK, the map's
complete shape must equal the target entry shape. Any map used by RAISE must have
an INTERPRET or DISPATCH route. This restriction is static, including unreachable
RAISE instructions. All body/map/source rules of old Trace still apply. Every
saved-entry Source refers to that node's declared entry shape.

## One execution, many activations

One execution owns the budget, steps, allocation credit, heap, globals, complete
emission log and active frames. These are never reset by a transfer. There is no
heap collection. Concrete unreachable allocations remain allocated. Logical
allocations omitted during materialization continue to count against credit.

Entering a node saves its *current* entry locals by value, binds its header
simultaneously and starts body PC zero. Its SSA registers and virtual-descriptor
table are fresh. Late inputs are fresh for this activation as defined below.
References in saved locals still observe subsequent writes to their shared
objects. Internal BACKEDGE keeps this activation's original saved-entry locals
and late inputs and follows the old parallel-phi rules.

Every exit evaluates the complete map and pending thrown value before replacing
frames, materializes the union of mapped locals/globals/pending roots atomically,
and produces a concrete Snapshot. Cycles and aliases retain one identity; an
already escaped backing object is reused with its current fields. The snapshot
keeps all concrete heap records, steps, credit, emissions and current globals.
No field store is replayed. No frame or handler survives except those in the map.
Unreachable unescaped virtual descriptors may be discarded, but not their credit.
After a handoff there are no virtual references in the portable state. A later
activation gets up to 32 fresh descriptors under the old per-activation fallback
to eager concrete allocation. Reusing descriptor slots must never reuse logical
object identity or allocate a second backing object for a surviving object.

RAISE has already charged its throw. Its exit Snapshot has one pending throw;
neither the map nor the routing engine performs that throw twice. Processing it
uses the old newest-handler search, frame removal, handler pop, assignment and
PC rules, with no extra step. An unhandled throw terminates immediately, even at
the budget. A caught throw then continues according to the selected route.
Runtime TYPE/HEAP/STACK/FALLTHROUGH failures remain fatal and uncatchable.

## Dispatch and charging precedence

There are two interpreter policies, `LOOKUP` and `STEP_ONCE`. At an interpreter
boundary, first process its one pending throw, if any. A terminal outcome wins.
Then:

1. Check budget. If steps equals budget, terminate LIMIT before lookup or PC
   fetch. In particular a matching entry does not avoid LIMIT.
2. Under LOOKUP, find the registered entry with exactly matching complete frame
   shape. If one exists, hand off before fetching bytecode. Otherwise fetch and
   execute one ordinary instruction with all old precedence rules. Matching is
   allowed at PC equal to code length; without a match, that PC is FALLTHROUGH.
3. Under STEP_ONCE, skip that first lookup and fetch/execute one ordinary
   instruction. A pending throw does not itself fulfill this instruction. If the
   instruction terminates, return its outcome. Otherwise switch to LOOKUP.
4. After any nonterminal bytecode instruction, use LOOKUP at the next boundary.
   This includes CALL, RETURN to a caller and a caught ordinary THROW.

A LINK starts its target directly, after the same budget check, with pending NONE
and the statically matching mapped shape. It need not be registered. Node entry,
map evaluation, linking, lookup, materialization and event recording consume no
steps. Trace body charging, including zero-step EXIT and budget-before-EXIT,
remains unchanged. FINISH/fatal failure/LIMIT is terminal; there is no route event
unless an actual exit map was used. No terminal Observable is patched into a
continuation: a handoff carries the complete concrete machine state.

`Start` is LOOKUP or FORCE(node). LOOKUP begins the interpreter policy LOOKUP and
may accept an input pending throw. FORCE requires pending NONE and exact entry
shape; it checks budget before entering that node. Both copy caller-owned inputs.

## Finite zero-step routing and late batches

EXIT-first traces are allowed, including a source-entry eager fallback. Define
the zero-transfer graph on nodes as follows. A node has an outgoing graph edge
only when its first body opcode is EXIT. Inspect that EXIT's map and route: LINK
gives its target; DISPATCH gives the registered entry matching the mapped shape,
if one exists; INTERPRET gives no edge. A DISPATCH with no match also gives no
edge. This graph must be acyclic. All other first opcodes charge a step, and an
INTERPRET route executes an instruction or terminates before another lookup.
Thus finite zero-step chains work; no artificial step charge or runtime cutoff
is introduced. A compile/link operation reports a zero-cycle error before running
an invalid network. Direct bundle APIs require valid bundles.

For N nodes and initial remaining budget R=budget-steps, provide exactly
`N*(R+1)` ordered late batches, each containing eight signed-32 integers. The
cursor starts at zero independently for each run. Every node entry consumes the
next batch, even when its Trace late_count is zero; its first late_count lanes
are that activation's late inputs and other lanes are ignored. Entries number
at most N*(R+1): between charged instructions a zero-transfer chain cannot repeat
a node. There can be one final chain ending without a charged instruction.
The schedule is therefore sufficient for every valid run, with no input-exhaustion
error. Unused batches are ignored. Late values are immutable within an activation
and never reread from a prior activation.

## Results and portable artifacts

`LinkedObservable` contains the complete old final Observable, the number of late
batches used, and an ordered event log. Event `(0,node,batch_index)` is appended
on actual node entry, after the budget check and just before header binding.
Batch indices start at zero. Event `(1,node,label)` is appended after an actual
exit map has been evaluated/materialized and before its route is processed.
RAISE records its exit before pending-throw processing. FINISH, FAIL, runtime
failure, trace fallthrough and LIMIT have no exit event. The log has no input
events or inferred source-path events. Its entries describe real routing of the
current state. Existing emissions retain their old, separate semantics.

`advance_trace` stops at the first exit or terminal outcome; it never resumes
bytecode. `advance_interpreter` stops at the first registered entry or terminal
outcome. Their complete owned Snapshots make either result serializable. The
bundle runner must preserve these state-transfer semantics; calling the old
terminal run_trace and modifying only its final Observable is insufficient.

`compile_bundle` uses complete old Program/Description records to create nodes.
Each node description assigns labels/routes to semantic exits: a selected-path
JNZ's guard failure, a selected-path THROW, or the final appended nonloop EXIT.
Sites refer to source path-record indices, never guessed compiler map indices.
The compiler binds those sites to its returned artifact routes. It may rename SSA
or maps or use another equivalent old Trace encoding, but must retain declared
exit labels, state/effects, capacity/error behavior and routing observables.
The returned bundle contains only complete old Trace artifacts and routing/entry
metadata; it retains no opaque source AST, description or host callback. Encode
and decode the complete bundle before executing compiled runner requests.
Eager implementations and ordinary data interpretation are valid alternatives.

Compile every node in increasing ID using the old compile_trace rules. The first
old compilation failure returns that node and its old code 1..4, before any link
validation. On successful compilation, check route-site coverage (exactly one
binding for each semantic exit, no other sites, distinct labels), target/map
shape compatibility and RAISE routing in node/site order; the first violation
returns code 5 at its source node. Then check registered shapes in entry-list
order; the first duplicate returns code 7 at that later entry node. Finally check
the zero-transfer graph; if cyclic, return code 6 at the smallest node ID lying
on a zero cycle. Structural count/index/token violations are outside this API,
as with old Trace inputs. Well-formed descriptions can produce these typed
compilation/link errors. A successful noncanonical compiler artifact cannot
change which semantic link/zero-cycle errors the prescribed lowering implies.

All four languages expose the same value operations. Returned structures own
their data, and no operation mutates caller-owned input. Encoders/decoders preserve
all fields, root alias relationships, frame/handler order and route labels.
Equivalent concrete heap labels and compiler spelling are accepted; final values,
effects, exceptions, routing events and declared labels are required behavior.


# Public linked API

All old public records/functions remain available with their old semantics.
The following fields are complete values, not opaque handles. Existing Value,
Snapshot, Trace, Description/TraceDescription, FrameShape, Continuation, Program
and Observable types are reused. Their exact field meanings are in the old API
and schema. Every result owns its data; all inputs are borrowed/read-only. Copies
preserve aliases/cycles within a state but runs do not share mutable objects.

## Python 3.13

Expose these dataclasses and enum/union records with the exact field names:

```python
Route(kind: int, target: int)                # 0 INTERPRET, 1 DISPATCH, 2 LINK
ExitBinding(label: int, route: Route)
LinkedNode(entry_frames: list[FrameShape], trace: Trace,
           routes: list[ExitBinding])
TraceBundle(nodes: list[LinkedNode], entry_nodes: list[int])
SiteBinding(kind: int, index: int, label: int, route: Route)
NodeDescription(description: TraceDescription, sites: list[SiteBinding])
BundleDescription(nodes: list[NodeDescription], entry_nodes: list[int])
BundleCompileError(node: int, code: int)
Start(kind: int, node: int)                  # 0 LOOKUP, 1 FORCE
Event(kind: int, node: int, detail: int)     # 0 ENTRY, 1 EXIT
LinkedObservable(observable: Observable, late_used: int, events: list[Event])
EntryPoint(node: int, frames: list[FrameShape])
TraceExit(exit_index: int, snapshot: Snapshot)
InterpreterEntry(node: int, snapshot: Snapshot)
TerminalStop(observable: Observable)
```

Complete operations:

```python
compile_bundle(program: Program, description: BundleDescription
              ) -> TraceBundle | BundleCompileError
run_bundle(bundle: TraceBundle, state: Snapshot, start: Start,
           late_batches: list[list[int]]) -> LinkedObservable
advance_trace(trace: Trace, state: Snapshot, late_inputs: list[int]
              ) -> TraceExit | TerminalStop
advance_interpreter(state: Snapshot, continuation: Continuation,
                    entries: list[EntryPoint], policy: int
                    ) -> InterpreterEntry | TerminalStop
bundle_tokens(bundle: TraceBundle) -> list[int]
decode_bundle(tokens: list[int]) -> TraceBundle
```

advance_trace requires pending NONE and the old trace/state/late validity; it
copies state, executes old trace semantics and stops *before* interpreting an
exit. TraceExit is the complete materialized snapshot, including one pending
THROW for RAISE. It returns artifact map index, not public label. It does not
record linked events or consume late batches. Any valid old Trace is accepted,
including EXIT-first traces. A terminal result uses the old complete observable.

advance_interpreter uses policy 0 LOOKUP or 1 STEP_ONCE, exactly the dispatch rules
in LINKED_CONTRACT.md. EntryPoint shapes are valid and unique; IDs need not be contiguous.
It processes input pending action once and returns at the first matching entry
with pending NONE, before entry/batch/event effects. Otherwise it returns the
terminal result. Its Snapshot contains the complete allocated heap and machine
state, not only result/global reachable output. Both advance operations can be
used independently and never run another engine past their specified boundary.

bundle_tokens emits the complete version-1 TraceBundle schema. decode_bundle
accepts a valid complete token list, owns its contents and consumes exactly all
tokens. Its observable meaning is the portable value; no pointer to a previous
compile or run is retained. Existing solve_extension additionally handles mode 5.

## JavaScript Node 20

Export the same snake_case operations and constructors. All records have exactly
the Python field names and ordinary arrays; enum fields are integer tags. Use
null only for the inactive member of tagged result objects, never for a missing
declared list. compile_bundle returns `{kind: 0, bundle}` or
`{kind: 1, error: BundleCompileError}`. advance_trace returns
`{kind: 0, exit: TraceExit}` or `{kind: 1, terminal: TerminalStop}`;
advance_interpreter returns `{kind: 0, entry: InterpreterEntry}` or
`{kind: 1, terminal: TerminalStop}`. The other operations return their named
record/list directly. Existing APIs retain their previous return shapes.

## Rust 1.85 standard library

Expose public structs with the same snake_case fields. Lists are Vec<T>, all
indices/counts/tags usize, integer late lanes i32, and reused old record fields
retain their old types. `Route.kind`, `Start.kind`, SiteBinding.kind and Event.kind
are usize tags with the bounds above. Expose:

```rust
pub enum TraceStop { Exit(TraceExit), Terminal(TerminalStop) }
pub enum InterpreterStop { Entry(InterpreterEntry), Terminal(TerminalStop) }
pub fn compile_bundle(p: &Program, d: &BundleDescription)
    -> Result<TraceBundle, BundleCompileError>;
pub fn run_bundle(b: &TraceBundle, s: &Snapshot, start: &Start,
    late: &[Vec<i32>]) -> LinkedObservable;
pub fn advance_trace(t: &Trace, s: &Snapshot, late: &[i32]) -> TraceStop;
pub fn advance_interpreter(s: &Snapshot, c: &Continuation,
    entries: &[EntryPoint], policy: usize) -> InterpreterStop;
pub fn bundle_tokens(b: &TraceBundle) -> Vec<i32>;
pub fn decode_bundle(tokens: &[i32]) -> TraceBundle;
```

## C11

Expose the named records as typedef structs. Scalars use int for bounded
tags/counts/IDs, int32_t for late integers; Event.detail fits int. Every list field
uses an explicit preceding count and a pointer to its element type. Specific
fields are:

- LinkedNode: `entry_frame_count`, `FrameShape *entry_frames`, `Trace *trace`,
  `route_count`, `ExitBinding *routes`.
- TraceBundle: `node_count`, `LinkedNode *nodes`, `entry_count`, `int *entry_nodes`.
- NodeDescription: `TraceDescription *description`, `site_count`, `SiteBinding *sites`.
- BundleDescription: `node_count`, `NodeDescription *nodes`, `entry_count`, `int *entry_nodes`.
- LinkedObservable: `Observable *observable`, `late_used`, `event_count`, `Event *events`.
- EntryPoint: `node`, `frame_count`, `FrameShape *frames`.
- TraceExit: `exit_index`, `Snapshot *snapshot`; InterpreterEntry: `node`, `Snapshot *snapshot`.
- TerminalStop: `Observable *observable`. Other non-list fields are named as in Python.
- BundleCompileResult: `TraceBundle *bundle`, `BundleCompileError error`; NULL
  bundle means failure and only error is active, otherwise error is ignored.
- TraceStop: `kind`, `TraceExit exit`, `TerminalStop terminal`; kind 0/1 selects
  exit/terminal. InterpreterStop: `kind`, `InterpreterEntry entry`,
  `TerminalStop terminal`; kind 0/1 selects entry/terminal.
- LinkedTokens: `size_t count`, `int32_t *values`.

```c
BundleCompileResult compile_bundle(const Program *, const BundleDescription *);
LinkedObservable *run_bundle(const TraceBundle *, const Snapshot *, const Start *,
                            int late_batch_count, const int32_t (*late_batches)[8]);
TraceStop advance_trace(const Trace *, const Snapshot *, const int32_t *late_inputs);
InterpreterStop advance_interpreter(const Snapshot *, const Continuation *,
                                   int entry_count, const EntryPoint *, int policy);
LinkedTokens bundle_tokens(const TraceBundle *);
TraceBundle *decode_bundle(const int32_t *tokens, size_t count);
void free_trace_bundle(TraceBundle *);
void free_linked_observable(LinkedObservable *);
void free_trace_stop(TraceStop *);
void free_interpreter_stop(InterpreterStop *);
void free_linked_tokens(LinkedTokens *);
```

Free operations recursively release the corresponding returned owned data and
clear pointers/counts in the passed result. They never free borrowed input data.
Only active union-like members are owned. Returned C solve_extension text keeps
its old module-owned-until-next-call rule. Other return values remain valid until
their explicit free call. The C records may use dynamic storage; do not allocate
the Cartesian product of every independent maximum on the stack.


# Linked numeric schema (mode 5)

All referenced old structures are defined in the supplied old SCHEMA.md and keep
their meanings. Values are decimal integers, indices zero-based. A mode-5 token
has an optional ASCII + or - and decimal digits, at most 11 characters; leading
zeros are accepted. One request is one ASCII line, at most 16,777,216 bytes before
its line ending. Whitespace is ASCII space, tab or carriage return; at least one
separator between tokens. A final line without newline is accepted. Numeric mode
selection is by integer value. Modes 0..4 retain their exact old transport rules.
All requests are domain-valid; malformed tokens/blocks/indices are outside this
API, not hidden error-precedence tests. All output uses canonical decimal tokens,
single spaces and one newline, without labels or trailing space.

`Block<T> = token_count tokens_of_T...`, where count excludes its own count and
covers exactly one complete T. Nested block counts include their inner counts.
No object may retain data not represented by its complete schema.

## Records

```text
ShapeStack = frame_count FrameShape*frame_count
Route = kind target
ExitBinding = label Route
LinkedNode = ShapeStack Block<Trace> route_count ExitBinding*route_count
TraceBundle = 1 node_count LinkedNode*node_count entry_count entry_node_ids...

SiteBinding = site_kind site_index label Route
NodeDescription = Block<Description> site_count SiteBinding*site_count
BundleDescription = 1 node_count NodeDescription*node_count
                    entry_count entry_node_ids...

Start = kind node
LateSchedule = batch_count (integer*8)*batch_count
RunInput = Block<Snapshot> Start LateSchedule
Event = kind node detail
LinkedObservable = Block<Observable> late_used event_count Event*event_count
```

Version is 1. Node count is 1..8. Entry count is 0..node_count and its IDs are
distinct. All nodes' Trace continuations have equal complete function-table
values. FrameShape is exactly the old record: function, pc, return_destination,
register_count, handler_count followed by ordered `(target,destination)` pairs.
Frame counts are 1..16, local counts 1..32, continuation functions 1..8 with
1..96 total source instructions and all old operand/handler/return bounds.
`ShapeStack` includes no local values. Trace late_count is 0..8; all old static
SSA/source/exit-map validity rules apply. Each direct node's route_count equals
its Trace exit_count. Labels are 0..127 and distinct within a node.

Route kind 0 is INTERPRET, kind 1 DISPATCH; both require target=0. Kind 2 is LINK
and target is an existing node ID. All LINK shapes match, RAISE maps are never
LINK, registered shapes are unique, and the zero-transfer graph is acyclic as
defined in LINKED_CONTRACT.md. These are validity requirements of direct bundles.

A SiteBinding kind 0 names the selected source path-record index at which JNZ
or THROW is lowered; kind 1 names the appended nonloop EXIT and requires index=0.
JNZ labels refer to its guard's opposite branch. THROW labels refer to its RAISE
handoff. A final EXIT exists only when prescribed by the old lowering. Path record
indices are 0..127; site labels 0..127. Binding list order is arbitrary. Canonical
site order for error selection is increasing path-record index, then final EXIT;
an extra kind-0 site is ordered by its index. A duplicate site or label is blamed
at its second occurrence in that canonical order, with original list order as the
tie breaker. All sites are present exactly once on successful compilation. An
extra/missing/duplicate binding is code 5; if multiple nodes fail, lowest node ID
wins. Missing-site errors precede extra-site errors, then duplicate-site/label
errors, then link/RAISE compatibility; ties use the site order just defined.

Start kind 0 is LOOKUP and requires node=0. Kind 1 is FORCE and node is a valid
node ID, with pending NONE and exact matching input shape. A LOOKUP Snapshot may
have pending NONE or THROW. Snapshot uses its old heap/credit/reference/history
validity rules. Its continuation is the common bundle function table. Its budget
is 1..2048 and steps 0..budget. Batches are exactly node_count*(budget-steps+1),
range 1..16392; each lane is signed 32-bit. Other Snapshot values retain all old
bounds. Each run gets fresh copies of state, schedule and event log.

Event kind 0 is ENTRY: node is the entered node, detail the consumed batch index.
Kind 1 is EXIT: node is the exited node, detail its declared label. late_used is
the number of ENTRY events. Events are ordered and complete. There is no event
for ordinary bytecode or for an attempted entry blocked by the budget.

## Fixed runner requests and responses

```text
5 0 Block<TraceBundle> run_count RunInput*run_count
5 1 Block<Program> Block<BundleDescription> run_count RunInput*run_count
```

run_count is 1 or 2. Action 0 decodes, re-encodes and decodes the complete direct
bundle, then runs it for each RunInput. Action 1 compiles once; on success it
encodes/decodes the complete resulting bundle, then runs that same bundle with
each independently copied RunInput. Program is the whole old legacy packet,
including its initial budget/globals/arguments; run values come exclusively from
RunInput. Every compiled node has the description's entry shape and the Program
function table. RunInput values may differ from Program initial values. Neither
action prints the diagnostic bundle artifact.

Success for either action:

```text
0 run_count Block<LinkedObservable>*run_count
```

Compilation/link failure, only action 1:

```text
1 node_id error_code
```

Codes 1 PATH, 2 SSA_CAPACITY, 3 TRACE_CAPACITY and 4 LOOP_SHAPE retain old semantics.
Code 5 is exit binding/link incompatibility; 6 a zero-transfer cycle; 7 duplicate
registered entry shape. Old compilation errors for all nodes precede code 5;
then code 5 precedes 7, which precedes 6. Errors select nodes/sites as LINKED_CONTRACT.md
and this schema specify. No execution, event or state result accompanies failure.
Start/RunInput obey their independent schema even when compilation fails; FORCE
matching is required only for successfully linked bundles.

## Aggregate bounds and storage

The following additional aggregate limits define the new bundle domain; they
do not narrow old standalone Trace APIs or modes. Across all nodes there are at
most 128 exit maps, 2048 mapped frames, 65536 mapped local Source records and
262144 stored handler records in exit maps. Every individual old Trace bound
still applies. There are at most 128 entry-shape frames and 16384 entry handler
records. A bundle may therefore contain a complete maximal old Trace and other
nodes within the remaining aggregate allowance. It never stores truncated maps.
Across compiled descriptions the prescribed successful lowering must satisfy
these bounds; descriptions that would exceed them are outside the new API.
Each map's active total handlers, when used, is no greater than consumed steps,
as in the old valid-history contract. This is not a new runtime failure.

Trace instructions across nodes are at most 1024, header bindings at most 256,
and repeated continuation tables at most 768 source instructions. Two RunInputs
contain at most 262272 late lane integers, 256 initial heap records, 32 frames,
4096 initial handlers and 4096 existing emissions. Each old integer value and
instruction operand is signed 32-bit. Counts/offsets fit unsigned 32-bit; use
size_t/usize or an adequately wide integer for checked token arithmetic. At most
two additions are needed to wrap a signed-32 ADD using signed 64-bit arithmetic;
no floating point or extra arithmetic library is needed.

The direct two-run record has fewer than 1,100,000 tokens under these aggregate
limits. At 12 bytes per token including its separator this is below 13,200,000
bytes; the 16-MiB line allowance retains all structural maxima. Compiled requests
are smaller because they do not contain full exit maps. Allocated program data
and mutable per-run state fit comfortably in 768 MiB with ordinary 32/64-bit
arrays; do not expand each small frame into a maximum-sized bundle. No giant
fixed 8×128×16×2048 handler matrix is required.

For N nodes and R initial remaining steps, entries <=N*(R+1)<=16392 and exits
<=entries. Event records are three integers. An ENTRY record occupies at most
10 bytes including delimiters; EXIT at most 8. The old complete Observable is
below 28660 bytes. A LinkedObservable is below 324000 bytes and the complete
two-run response below 649000 bytes, less than the unchanged 1-MiB capture cap.
These are single-request bounds; whole evaluation streams still need measured
headroom under their existing deadline/capture limits. Preserve complete output.


# C ownership clarification before V10 execution

This addendum makes explicit the existing requirement in LINKED_API.md that new
free operations clear pointers and counts in the passed result. Function
signatures, value semantics, numeric modes and every old C API remain unchanged.

Each new free helper recursively releases the **owned contents** of its argument
and resets its active pointers/counts to zero. It does not deallocate the storage
of the argument itself. Its argument remains valid for inspection or another
call to the same helper. Zero-initialized values and repeated calls are safe.
Borrowed inputs are never freed. Inactive tagged result members are ignored.

For example, a heap-allocated TraceBundle returned by decode_bundle or a
successful compile_bundle is released with:

```c
free_trace_bundle(bundle); /* release all owned children and clear fields */
free(bundle);             /* release this heap-allocated outer record */
```

The same rule applies to the heap-allocated LinkedObservable returned by
run_bundle. By-value TraceStop, InterpreterStop and LinkedTokens results normally
live on the caller's stack; call their matching free helper without freeing
that stack storage. If a caller itself places an outer result on the heap, its
storage likewise remains the caller's responsibility.

Recursively owned child objects include their heap-allocated record storage:
for example a TraceExit's owned Snapshot and a TerminalStop's owned Observable.
The outer-result rule does not leave those nested child wrappers allocated.
After releasing an active child, the parent's child pointer becomes NULL.
