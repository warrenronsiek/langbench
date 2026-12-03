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
