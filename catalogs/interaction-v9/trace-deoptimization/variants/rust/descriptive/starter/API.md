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
