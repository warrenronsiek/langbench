# Fixed build and execution environment

The editable solution is one UTF-8 module. The supplied runner and documentation
are read-only. Use only the standard library; compilation and execution have no
network access or dependency installation. Do not write files or invoke other
programs from the solution. Every input line must produce exactly one output line.

|Language|Installed version|Exact build|Exact run|
|---|---|---|---|
|Python|3.13.5|none|`python3 runner.py`|
|JavaScript|Node20.19.2, ECMAScript modules|none|`node runner.mjs`|
|Rust|rustc1.85.1, edition2021|`rustc --edition=2021 runner.rs -o program`|`./program`|
|C|GCC14.2.0, C11|`gcc -std=c11 -O0 runner.c -o program`|`./program`|

The frozen image is
`sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754`.
Execution uses one CPU, 768MiB memory, no network and a read-only container root.
The workspace and temporary directory are writable only for the fixed runner/build.
The build timeout is40seconds and each complete execution timeout is30seconds.
V6 captures complete stdout/stderr up to1,048,576 combined UTF-8 bytes; exceeding
the limit is an explicit output-limit outcome, never a truncated success. Keep
diagnostics off stdout. The solution file may contain at most262,144 UTF-8 bytes.

In the source-edits interaction, return only the documented structured edit
envelope. The harness applies exact anchors to the single current solution file,
builds it and runs public examples, then returns that feedback. It supplies the
entire starting module. Subsequent feedback includes its applied-source SHA-256;
edits apply to the latest accepted source, not the initial version. An empty edit
list preserves the current file for that round. No shell tools are exposed to the
implementer. Three revision opportunities are planned, including after public
examples pass, subject to the separately declared conversation budget.
