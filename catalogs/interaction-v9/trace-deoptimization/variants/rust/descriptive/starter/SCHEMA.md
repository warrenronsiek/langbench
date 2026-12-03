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
