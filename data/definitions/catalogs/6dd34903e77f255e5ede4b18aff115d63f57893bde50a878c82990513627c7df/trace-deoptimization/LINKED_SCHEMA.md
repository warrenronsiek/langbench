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
