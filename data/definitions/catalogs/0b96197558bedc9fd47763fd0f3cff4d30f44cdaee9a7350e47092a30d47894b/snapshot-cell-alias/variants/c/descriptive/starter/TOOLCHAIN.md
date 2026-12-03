# Fixed build, tools and execution environment

The editable solution is one UTF-8 module. The runner and documentation are fixed
during grading. Use only the standard library. The solution must not read/write
files, invoke other programs, access the network or install dependencies. Every
input line produces exactly one complete output line.

|Language|Installed version|Exact build|Exact run|
|---|---|---|---|
|Python|3.13.5|`python3 -m py_compile solution.py runner.py`|`python3 runner.py`|
|JavaScript|Node20.19.2, ECMAScript modules|`node --check solution.mjs && node --check runner.mjs`|`node runner.mjs`|
|Rust|rustc1.85.1, edition2021|`rustc --edition=2021 runner.rs -o program`|`./program`|
|C|GCC14.2.0, C11|`gcc -std=c11 -O0 runner.c -o program`|`./program`|

The immutable image is
`sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754`.
Every build/run takes place in a networkless Docker workspace with one CPU,
768MiB memory and a read-only container root. The public workspace is writable
through the supplied shell tool for source editing, builds and local test inputs.
The grading build deadline is40seconds and a complete grading execution receives
30seconds. Combined stdout/stderr capture is1,048,576 UTF-8 bytes; exceeding this
is an explicit output-limit outcome. Keep diagnostics off stdout. The final
solution may contain at most262,144 UTF-8 bytes.

Use the Docker-backed shell tool to inspect current public files, edit the
designated solution, compile, and run public or self-authored inputs. Only the
designated source is collected; grading reconstructs the fixed runner. Do not
change the runner or rely on extra files. The task contract and public examples
are in TASK.md and public-tests.json. Hidden checks are unavailable.
Available text tools include grep, sed and python3. Use grep for text searches;
rg is not installed in this image.

Each conversation allows up to60 model turns,1200seconds and720000 reported
tokens, subject to provider-default response output. A shell command receives
up to90seconds within remaining attempt time; each provider turn has the existing
120second deadline. Tool errors can be inspected and corrected within that budget.
Finish after the intended module is saved and checked. The final source receives
one hidden grade; there are no retries after that grade.
