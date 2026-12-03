# Reentrant control, dynamic extents and late-input IR execution

Extend the supplied working interpreter/compiler/VM module with first-class,
multi-shot abortive continuations, reentrant dynamic wind extents, late inputs,
and canonical version2 compilation. This is one maintenance task with three new
entry points, not independent interpreter and compiler exercises.

Keep every existing mode0/mode1 behavior and exact version1 IR unchanged. Implement
`solve_control`, `compile_control` and `run_control_ir` (`control_run_ir` in C) as
specified in CONTROL_API.md. The fixed runner handles modes2..5, separates late
inputs from compilation, and prints complete normalized IR plus complete runtime
observables. Mode4 executes supplied IR with no source AST. Mode5 compiles once
and executes that same IR twice with separate late inputs and fresh runtime state.
Returning UNSUPPORTED marks an unfinished new endpoint in the supplied starter.

CONTROL_API.md is the complete new semantic contract, including application and
binding fuel, live stores, captured control snapshots, callback reentrancy,
identity-based wind-chain reconciliation, exact error/effect order, version2
boxing and bytecode templates, direct-IR validation and resource limits. API.md,
COMPILER_ABI.md and VM_API.md govern the existing language and mode0/mode1.
TOOLCHAIN.md specifies the fixed build/run environment and capture/time limits.
Read these public documents together. The example population demonstrates only
some behaviors; the entire bounded contract applies.

Only the designated solution module is editable. Preserve the supplied fixed
runner and use only the standard library. Each input line is independent. Return
the documented structured exact edits; empty edits may retain an already correct
module during later revision rounds. No code, runtime output or witness may be
truncated, summarized, hashed or delegated to source interpretation in the IR path.


Edit `solution.rs`. Build: `rustc --edition=2021 runner.rs -o program`. Run: `./program`. The transport runner is fixed during grading.
