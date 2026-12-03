# Docker shell workspace

You have one tool: `langbench_shell`, with string arguments `command` and `stdin`.
It runs shell commands in `/work` inside the supplied networkless Docker runtime.
Use it to inspect files, edit the designated solution, build or syntax-check, and
run public tests. Read the module and leave the repaired source in that file.
Leave the repaired source in the designated file and report the checks you ran.

Native execution tools, MCP connectors, skills, host files and host commands are
not available. Do not attempt an alternate tool route. The shell is the provided
Docker tool, not a host shell. Use standard-library facilities; do not install
dependencies. The runner and public documents are read-only task inputs.

|Language|Editable module|Build or syntax check|Run|
|---|---|---|---|
|Python3.13.5|`solution.py`|`python3 -m py_compile solution.py runner.py`|`python3 runner.py`|
|Node20.19.2, ES modules|`solution.mjs`|`node --check solution.mjs && node --check runner.mjs`|`node runner.mjs`|
|Rust1.85.1, edition2021|`solution.rs`|`rustc --edition=2021 runner.rs -o program`|`./program`|
|GCC14.2.0, C11|`solution.h`|`gcc -std=c11 -O0 runner.c -o program`|`./program`|

`public-tests.json` contains the three public input/output examples. Pass each
example's `stdin` string to the run command and compare the complete output.
For example, mode6 input `6 41` produces `42`. Send input through the tool's
`stdin` argument or ordinary shell redirection. The fixed runner accepts a stream
of input lines and emits one output line per input line. Keep diagnostics off stdout.

Image: `sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754`. The runtime has one CPU,768MiB memory, no network and a read-only
container root; `/work` and `/tmp` are writable for editing and compilation. Each
tool command has at most90seconds, subject to the remaining conversation budget.
The evaluator uses40seconds for build and30seconds for the complete grading
stream. Combined stdout/stderr capture is1048576bytes. The editable UTF-8 module
must not exceed262144bytes. Do not write files or invoke subprocesses from the
solution itself. The conversation permits up to60model turns and1200seconds.
