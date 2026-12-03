# Modules and fixed callers

Each language directory contains the complete reference module and two callers.
`runner.*` is byte-identical to the sealed legacy runner. `extension_runner.*`
reads independent lines and invokes solve_extension. The starters under
`starters/<language>/` contain the exact legacy module plus explicit unsupported
new API stubs; their new dispatcher runs mode0 normally and emits -999 for1..4.
There is no disabled implementation, feature flag or hidden reference dependency.
The module is replaceable; both callers are fixed.

Python: `python3 extension_runner.py`; JavaScript: `node extension_runner.mjs`.
Rust: `rustc --edition=2021 -O extension_runner.rs -o program`, then `./program`.
C: `gcc -std=c11 -O2 extension_runner.c -o program`, then `./program`.
Use the corresponding runner.* for the unchanged legacy API. Standard library only.

Python and JavaScript native APIs return typed Observable records with output().
Rust compile_trace returns Result<Trace,CompileError>; run_trace/resume return
Observable, with output(). C compile_trace returns CompileResult; run_trace/resume
return heap-owned Observable pointers which callers free with free(). C Trace
objects returned by compile_trace or numeric_trace are released by trace_free();
Snapshot objects returned by numeric_snapshot are released with free(); a parsed
TraceDescription is released with description_free(). TokenBuffer.values is owned
by its caller and released with free(). The C solve_extension string is module-owned
until its next invocation, matching legacy solve ownership. C Observable final
serialization uses machine_output with a32768-byte caller buffer. Public functions
and complete record fields are in the designated solution module; exact internal
container choices differ by language as documented in API.md.
