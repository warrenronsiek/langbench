---
feature: execution
---

Execution runs specimen code without exposing the project, API credentials, or
evaluator files. Grading reconstructs a trusted runner around submitted source.

```mermaid
flowchart TD
  A[Public workspace and command] --> B[Disposable Docker process]
  B --> C[Bounded stdout stderr exit status]
  M[Model completion request] --> J[Pristine compiler or syntax check]
  J -->|build fails| K[Return compiler diagnostics only]
  K --> M
  J -->|build passes| S
  S[Regular submitted source] --> D[Fresh public workspace]
  D --> E[Build with fixed runner]
  E -->|build succeeds| F[Execute shared evaluator inputs]
  E -->|build fails| G[Failed grade]
  F --> H[Compare each output and process status]
  H --> I[Grade with requirement evidence]
```

`DockerSandbox.run` owns container creation, output collection, timeout handling,
and cleanup, including background children. On timeout or output saturation,
it reaps the attached Docker CLI and closes its
output pipes before container removal, so unread output cannot block cleanup.
It resolves the configured runtime to
an immutable local image ID. Containers have no network, no capabilities, a read-only
root, a non-root user, a bounded writable temporary directory, CPU/memory/process/file
limits, and only the public workspace mounted writable. Neither the Docker socket
nor the host repository is mounted. Docker remains a local isolation boundary,
not a claim of protection against kernel or Docker vulnerabilities.

`containers/Dockerfile.java` adds OpenJDK 21 to the pilot runtime. Build the Java
test image with `docker build -f containers/Dockerfile.java -t
langbench-runtime:java-v1 containers/`. For a study, verify the local pilot image
ID before building the extension and freeze the resulting image ID in the plan.
Java uses the same sandbox limits and fresh grading workspace as the other
languages. Its public runner reads and writes UTF-8 lines and calls `Solution.solve`
in `solution.java`. The authored build is
`javac --release 21 -encoding UTF-8 -d /work/classes Runner.java solution.java`.
The authored execution is `java -XX:+UseSerialGC -Xms16m -Xmx128m -cp /work/classes Runner`.

The `completion = "compile-gated"` policy for agentic-shell and workspace-edit treats a model's
completion message as a request to check its exact current source revision. The
harness reconstructs a fresh public workspace and fixed runner, then calls
`compile_submission`. C, Rust and Java use the authored build command. Python
uses `python3 -m py_compile` and JavaScript uses `node --check`; these are syntax
checks, not static type guarantees. The check never executes the candidate's module
body, public examples or hidden cases. A successful check establishes buildability,
not semantic correctness.

A failed check returns deterministic compiler diagnostics in the next model prompt
and allows another edit under the same declared solver budget. The harness repeats
the check on every later completion request, even if the model compiled an earlier
revision itself. Each check retains the exact source SHA-256, model-turn index,
command result and delivered feedback in `compilation-checks.json` and the attempt
result. Before each check, the submitted bytes are saved outside the solver
workspace in `compilation/<check-index>/source.txt`; its returned command result
is saved beside it as `build.json`. A source-only directory records an interrupted
check, not successful compilation. The check consumes normal implementation time; diagnostics consume normal
model turns/tokens. If no clean build passes before exhaustion, the attempt remains
`budget_exhausted`. Only a clean `exited` status with exit code zero accepts normal
completion. Hidden correctness grading runs separately afterward, once, and never
supplies feedback to the implementer. Default `model-stop` behavior is unchanged.

`workspace-edit` materializes the same public fixture and serves it through four
file operations. `list_files` identifies the fixed editable file and readable
public inventory. `read_file` returns bounded UTF-8 text with a character offset
for continuation. `write_solution` replaces the editable text within the 256 KiB
limit, and `replace_text` applies a unique exact anchor using the ordered edit
validator. The tool handler reads and writes files without starting processes.
Unsupported operations and nonpublic paths return tool errors. An accepted edit
returns the source hash. The `model-stop` arm runs its first build and execution
in the final grader. The `compile-gated` arm can return build diagnostics at a
completion request, and uses the same final grader.

Provider recovery wait, route admission and failed request durations are separate
infrastructure time. The runner retains them explicitly and excludes only that
reported infrastructure time from the active implementation clock and budget. A
permanent provider request failure pauses the run without a scored result:
`pending-state.json` binds the attempt/plan, current prompt, tool results, compiler
checks and clocks. Provider/turn/tool evidence and bounded current bytes of declared
public files remain available in the attempt directory. Snapshot capture never
follows model-created symlinks or reads nonregular/oversized files; unavailable
files and symlink targets remain explicit metadata. The temporary solver workspace
is then cleaned up and `ProviderBlocked` propagates to the run controller. This is
an inspection checkpoint, not automatic reconstruction or a silent model retry.

An explicitly approved continuation uses `load_restoration` to verify a parent
plan/checkpoint and the complete approved file inventory before paid work. It
matches the logical factor tuple, catalog/image, model/request settings, compiler
policy and common budgets to a newly frozen child plan. Terminal parent results
cannot be restored. Source, tool results and raw provider history are retained
without invoking an old tool or grader. This operation supports the inspected
logical public checkpoints, not an arbitrary process/filesystem snapshot.

`run_attempt(..., restoration=...)` creates the child's new physical attempt ID
and directory, materializes its trusted public fixture, and overwrites declared
public files with their exact approved captured bytes, including existing syntax
errors. Prior accepted turns, tool records, compiler checks and consumed active/
infrastructure time carry forward. The loop starts after the prior accepted-turn
count, token caps use cumulative accepted usage, and the original maximum turns,
reported tokens and active seconds remain in force. New generation, tools and
compiler checks consume only the remaining budget. The final source is graded
once; hydration never grades a historical prefix.

The public provider restore API seeds the full ready-to-dispatch request and a
deep copy of the historical structured trace. The runner supplies empty initial
prompt/tool feedback, preventing duplicate context. Before HTTP, the provider
must reproduce the approved request exactly. Unaccepted failed output and late
cancelled success remain raw evidence, retired from accepted replay; no historical
correction is promoted or executed. `restoration.json` binds parent/child identity,
source epoch, approved file hashes, request/trace hashes, prefix boundaries,
retired response indices and carried budgets. Parent files remain immutable.
Restored traces already contain their old request prefixes, so combined study
accounting counts those five prefixes once, through the child records.

`run_batch` accepts a typed restoration map for selected child IDs and routes both
fresh and continued attempts through the same admission, client, session group,
callback, cancellation and drainage lifecycle. Unknown child IDs or mismatched
plans fail before admission. The separate continuation manifest owns retained
results and source-epoch lineage; retained terminal observations never enter the
executor.

The combined stdout/stderr capture budget defaults to131,072 bytes. A prospective
experiment may explicitly freeze `budget.runtime_output_bytes` from1 through
1,048,576 bytes; the attempt passes that limit to its sandbox for shell commands,
public feedback and final grading. Larger output is an ordinary `output_limit`
outcome with exactly the bounded bytes retained. No existing default increases.

The program execution deadline defaults to10 seconds. `grade`, `grade_cases` and
`public_feedback` accept an explicit `execution_seconds` value; frozen attempts
pass `budget.program_seconds` (greater than0 and at most60) to every public and
hidden grading call. Build deadlines remain40 seconds, and tool-command deadlines
remain governed by `tool_seconds`. Enlarging a prospective grading population
requires an explicit prospective runtime policy, not silent timeout changes.

`grade` accepts source text, never a solver executable or test result. The evaluator
creates a fresh workspace with original runners, builds it, streams shared case
inputs through the program, and checks exact output lines. Extra/missing output,
crashes, timeouts, and build failures prevent full success. A source file must be
regular, UTF-8, and at most 256 KiB; symlinks are rejected at submission extraction.
Only the designated source file is graded. Each grading batch shares one process;
the contract explicitly requires state to reset between input lines.

`source_packet` serializes a complete inventory of authored public starter files,
the contract, and typed public examples. It reads only these known paths, never
task metadata, references, hidden cases, or incidental workspace files. Source
revision mode requires explicit public examples. `public_feedback` uses the same
pristine-runner grading path with only that public population; `grade` selects
the evaluator-only population. Feedback includes build and process results and
exact public-case comparisons. The model receives no hidden-test feedback.

The prospective `source-edits` transport accepts ordered typed `old`/`new` text
edits to the one fixed editable file. Every nonempty anchor must occur exactly
once in the current in-memory source, including overlapping occurrences. Later
edits see earlier replacements. The entire revision is validated before an atomic
file replacement: missing/nonunique anchors, invalid UTF-8 or a final source over
262,144 bytes leave the file untouched. Empty edits are valid and do not rewrite
the file. Source bytes, including CRLF, are preserved exactly. This new boundary
does not change the existing complete-source revision packet or application rules.

Docker startup errors, including image-inspection timeouts and unavailable CLI
executables, are infrastructure failures. Program failures are ordinary
measured outcomes. Image IDs are saved with plans, fixture checks, and attempts.
The base image is pinned; apt packages may change across rebuilds. A frozen plan
uses the exact locally built image ID and will not transparently substitute a rebuild.
Archive/export the image for reproduction on another machine; this pilot does not
publish a registry image. Docker integration tests exercise isolation, time/output
bounds, every reference and starter, and restoring a solver-modified runner.

