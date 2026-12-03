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
