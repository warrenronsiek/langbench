---
feature: history
---

Compile-gated attempts retain `compilation-checks.json` and allowlisted
`compilation/<decimal-index>/source.txt` and `build.json` members in the exact attempt
archive. These bind diagnostics to the submitted revision without repeating a build.
A source-only check directory is interrupted evidence, not a successful check.
Other private files remain excluded. Source snapshots and checks supplement the
structured result and do not change its original hidden grade.

An explicitly restored attempt additionally retains its exact `restoration.json`
receipt. That receipt binds the parent checkpoint, source epoch and carried
conversation/budgets; it does not relabel any previously completed observation.
The cumulative request and tool records remain in their ordinary archive members.

Source-revision and source-edits attempt archives retain each numbered revision's
exact prompt, applied source, source digest, and public grade when present.
Source-edits archives additionally retain raw `edits.json` response bytes, including
rejected or incomplete revisions that have no applied source or public grade.
Archival uses a fixed filename allowlist; incidental workspace or attempt files
are not uploaded. Both interactions use the same freeze, registration, and attempt
publication operations; the archived plan preserves the exact interaction setting.
Registering an edit-based plan records definitions only, with no fabricated calls,
grades, measurements, usage, or served-model claim.
Fixture verification publication accepts and preserves the explicit runtime output
and whole-program deadline fields emitted by `verify`. Historical files may omit
them and retain their131072-byte/10second defaults. Bounds remain typed, and the
original exact verification JSON is the uploaded artifact; publication never strips
the new limits or reruns a fixture to make its schema fit.
Large case populations keep their exact assertions in the linked archive's
`tasks/<family>/task.json`, identified by path, count, and SHA-256 in the case
record. Small populations retain inline assertions. This keeps Nexus records
bounded without losing complete evaluator definitions or expected witnesses.
Contracts exceeding Nexus's16384-byte UTF-8 field limit use a bounded archive
reference with the exact contract member path, byte count and SHA-256. Smaller
contracts remain inline, including the16384-byte boundary. Full contract bytes
are always archived; registration never truncates a definition to fit the field.

History retains LangBench evidence in Nexus's project-scoped eval store. The existing
runner owns execution and grading; Nexus records the submitted observations.

```mermaid
flowchart TD
  A[Local attempt or fixture check] --> B[Typed publication]
  B --> C[Upload exact evidence bytes]
  C --> D[Record atomic linked definitions run and measurements]
  D --> E[Nexus record receipt]
  C -->|unavailable| F[Retain local artifacts and archival error]
  D -->|unavailable| F
  F --> G[Explicit publish retry without rerunning model]
```

`register_plan`, `publish_attempt`, and `publish_verification` are the public operations.
They use the installed `nexus eval` CLI from the LangBench checkout so repository binding selects
the history namespace. Credentials and server transport belong to Nexus configuration,
not to LangBench. The external record format is isolated in this adapter.

`register_plan(plan, catalog, project, evidence_directory, occurred_at)` validates the
frozen inputs before recording pre-run definitions. It archives exact plan/catalog/
harness bytes with the caller's stable occurrence timestamp. It registers one case
per selected task family, preserving the full public contract and every concrete
evaluator assertion (input, expected output, requirement, and regression/feature kind).
The suite references those cases and an executable grader pinned to the source archive.
Configured model definitions and target components describe independent instruments,
not an observed multi-agent team or an assertion about a served model. The four attempt
metric definitions precede a `planned` run. Registration records no calls, grades,
measurements, token counts, costs, or outcomes.

The operation returns the planned run ID and saves `nexus-plan.json` after successful
publication: `run_id`, archive filename `evidence`, SHA-256 `digest`, `byte_size`, and
`occurred_at`. An outage leaves the deterministic `nexus-evidence.zip` available for
retry without a success receipt. Callers reuse the same occurrence timestamp when
retrying; a different occurrence timestamp identifies a different registration.

Attempt archives contain the frozen plan, result, submission, provider/tool transcripts,
prompt, exact catalog, and the same harness inventory used by the frozen digest:
`src/langbench` source, `uv.lock`, `pyproject.toml`, and `containers/Dockerfile`. Existing
source paths remain under `harness/`; dependency/runtime definitions retain their
project-relative paths at the archive root. Mutable docs, tests, and results are not
harness evidence. Zip entries have deterministic timestamps.
The runtime is identified by immutable image ID but its image bytes are not uploaded;
capture disclosures explicitly avoid claiming self-contained reproduction. Uploads
use Nexus content-addressed verified blobs. Records pin that digest and byte count.
Generated and uncommitted contents are uploaded rather than mislabeled as Git-backed.
Archive construction and record publication are shared across pre-run registration and
attempt publication. Records are emitted in dependency order in atomic bundles of at
most 64, so later bundles can reference earlier accepted records; replay is idempotent
after partial publication. The planned matrix run and per-attempt run summaries remain
separate records. Their exact plan evidence establishes the relationship; this adapter
does not claim trial/call/lifecycle capture it has not implemented.

Each publication records its motivation, task, suite, configured model when present,
target, caller-run observation, metric definitions, and exact textual measurements.
IDs are stable for unchanged evidence; repeating a publication is idempotent. Metric
revisions and inputs remain linked rather than rewriting previous history. Missing
grade, tokens, or configured-price cost is recorded as unavailable. The initial
publication is a run-level observation; detailed per-call lineage remains in the
archive rather than being claimed as fully indexed Nexus call records.

Fixture verification is a separate suite/target and explicitly has no implementing
model. It measures validated and checked variant counts, never LLM accuracy. Its
occurrence time is the generated report's file modification time. Model attempts
retain their recorded start time, status in the exact artifact, configured model,
correctness, usage, cost estimate, and implementation duration.
Provider/submission/infrastructure failures are reported as failed runs; budget
exhaustion is interrupted, even if a partially produced submission passes its cases.

The `run` CLI saves local artifacts first and attempts Nexus publication after each
attempt. History outages do not rerun or change an evaluation. The caller gets an
archival-pending message and a local error file. `publish` retries archival only;
`publish-verification` records an existing fixture report. Provider calls and judge
requests remain independent from Nexus. The per-assessment CLI saves judge artifacts
locally rather than publishing automatically; they never replace executable measurements.
The completed Codex cohort additionally retains all 480 exact assessment JSONs in a
separately verified completion archive with final reports and primary-archive digests.
A separate lifecycle record reports cohort completion while preserving the original
planned assertion. This manual finalization is durable artifact capture, not 480 indexed
Nexus grade records or an automatically implemented judge-lineage pipeline.

Unit tests verify record linkage, stable publication, exact-byte digest backing,
pre-run definitions without observations, bounded dependency-ordered bundles, no
fabricated fixture model, and local retention on unavailable Nexus. All unit publication
tests replace the CLI and never write to a real Nexus store. Machine setup
also verifies a real upload/record/read/download round trip.

## Registered attempt evidence

`publish_registered_attempt` preserves the same observation records as ordinary
attempt publication, but stores only the allowlisted attempt files and a
`definition.json` link in its deterministic DEFLATE-compressed archive. The link
identifies the already registered full plan/catalog/harness artifact by its
digest, byte count and planned run ID. The case, target and change records also
link that shared artifact directly. Definitions are not silently omitted.
Plan and observation targets use the stable human agent name `LangBench`.

The operation requires the containing attempt collection's `_definition`
registration receipt. It verifies the retained definition ZIP's digest, size,
run identity and exact archived plan before uploading any observation. Missing
or altered definitions stop publication while retaining all local attempt files.
The original full-archive operation remains available for existing workflows.
This avoids copying the same source catalog into thousands of new local and
Nexus-backed archives; no original study artifacts are deleted or rewritten.

## Final Haiku cohort publication

`scripts.haiku_publish` prepares a local final evidence archive and ten Nexus
records after the final report and independent archive audit bind all 1,200
logical observations. Three JSON metric definitions describe outcomes, resource
use, and the 600 paired feedback comparisons. Five aggregate measurements refer
to the existing two planned run IDs. Retained source epochs and supplementary
grades keep their original records and appear in the saved source ledger.

Preparation makes no Nexus request. Explicit `--publish` uploads the prepared
archive, records its dependency-ordered bundle, downloads and compares all bytes,
and reads back all ten records. Field comparison allows service-added defaults
and normalizes equivalent occurrence timestamps. The saved verification records
both artifact and record hashes. Changed preparation inputs stop publication.

Final evidence also captures all controller start and closure receipts, launch
definitions, scheduling amendment metadata, and both original and revised
controller sources when present. Aggregate resource definitions state that time
sums span the documented scheduling limits.

## Source-control preregistration

`scripts.source_control_prereg prepare` refuses to freeze plans until the passing
canonical integration receipt binds the current harness/catalog and exact log,
and the native receipt binds all 300 variants, 19,500 reference checks, the pinned
runtime image and three exact supporting proof files. Preparation preserves the
original spending baseline and ledger bytes, writes the eight 6,000-attempt plans,
and chooses 20 original attempt IDs for an operational pilot: one per model and
arm, spread over language, source representation and domain where available.
The pilot is part of the full matrix; resumption does not create replacement IDs.

Preparation captures exact protocol, fixture-replacement and empty-source
provenance, validation receipts/logs, inherited accounting, model configurations,
controller/calculator/monitor sources and pilot selection. It makes no Nexus or
model request and does not create an executable release.

Explicit `publish` registers all eight exact plan/catalog/harness definitions using
the existing registration operation, verifies their planned run and artifact
readbacks, and downloads each archive for byte comparison. It then publishes a
separate preregistration artifact/change linked to all eight planned runs and the
previous leakage-review artifact/change. Its ZIP binds all preparation inputs and
definition receipts without duplicating case, grader or metric definitions.
Native CLI download success may have empty stdout; saved bytes determine success.
Only successful archive/record readbacks and the controller's own release validator
permit writing `release.json`. Publication retries retain the original timestamp
and reuse deterministic existing definition receipts. Focused tests use synthetic
validation and runtime boundaries; they perform no Nexus or implementing-model calls.

## Source-control archive verification

The separate `scripts/source_control_audit.py` reader verifies the 6,000-slot
source-control study without model calls, program execution, regrading or Nexus
writes. Pilot mode requires twenty original, recorded, archived IDs while retaining
the full pending population. Final mode requires the matching complete controller
closure, all 6,000 archived observations and no partial directories. Recorded,
graded, ungraded and pending counts remain separate.

The auditor checks report/input/source/result bindings, frozen factor coordinates,
shared runtime/plan/catalog/harness identities and eight definition ZIPs. It reads
Nexus run/artifact metadata and downloads fresh blobs, including when a prior audit
download exists. Exact digest, size, stored-blob backing, safe unique ZIP paths,
CRC and all captured file bytes must match. Each compressed observation delta must
contain the complete captured-file inventory and the exact `definition.json` link
to its registered parent. Later local Nexus success/error markers are not captured
attempt evidence. Reports and all indexed inputs are rechecked after downloading.

Each verified observation and definition receives a durable receipt; the final
`verification.json` binds reports, closure, release, study, selection and auditor
source by SHA-256. API charge completeness and subscription billing retain the
saved report's explicit availability; this archive audit invents no charges or
missing grades. A passing pilot audit is not a complete final archive audit.


## Final source-control publication

`scripts.source_control_publish` prepares local evidence without Nexus writes.
Publication requires the full final report, all 6,000 typed observation rows,
the independent final delta audit, the exact preregistration proof and a complete
controller closure. Preparation rederives totals, every factor group, all three
global contrasts and each bounded measurement from the rows; frozen coordinates,
source/result hashes, planned run identities and all audit inputs must agree.

The evidence ZIP contains report tables and hashes, audit and calculator source,
preregistration evidence and motivation, frozen plan registrations, and recorded
controller sessions and launchers. Four metric definitions support 28 observations:
outcomes and resources for each of eight existing runs, four feedback contrasts,
and eight fresh-CS source contrasts. Full pair identities remain in the archive.
Unavailable API accounting and unavailable subscription billing stay distinct
from CLI price estimates. Business historical comparisons are excluded.

Only explicit `--publish` writes the prepared records. It verifies an exact fresh
download, tolerates the native download command's successful empty stdout, and
reads every submitted record body back. Only after these checks does it append
eight completed lifecycle reports and verify the eight original runs' derived
completion frontiers. All 42 new records preserve prior runs, attempts and grades.


The final source-control package also retains the pilot admission, context and
archive audit receipts, and the verified pilot publication with immutable record
links. The optional human report, historical business comparison table and
narrative input inventory stay beside the primary JSONs. Exact transitive local
analysis helpers and package initialization bytes are included. A separately
verified postlaunch dependency capture can be linked and retained; its timestamp
does not assert that missing helper bytes were pinned before launch.

Operational recovery evidence under `recovery-*` is retained recursively in the
final source-control archive. This includes interruption diagnoses, exact saved
prefixes, source amendments and slice launch/closure receipts, so resuming a
provider request cannot erase the original failure or imply a fresh solver budget.

## Git measurement dataset

`history.dataset.export_dataset(source, output)` reads a local results tree and
atomically creates a fresh, deterministic, measurement-only dataset. It performs
no inference, program execution, grading, Docker operation or Nexus request.
`scripts.export_dataset` exposes the operation without requiring the original
machine's Nexus database. Outputs are versioned row schemas, byte-bounded JSONL
shards, and a manifest of row counts, byte sizes and SHA-256 identities. The
original input files are identified by relative paths and hashes; their private
contents are not copied.

Each actual result version is keyed by `(attempt.id, original result SHA-256)`.
Identical copies retain all source aliases; an interrupted and subsequently
completed result sharing an ID remain distinct versions. Frozen plans, ordered
slots, portable local run/closure headers and retained/continued lineage are
separate tables. A planned slot without a local result is explicitly
`no-local-result`, or `lineage-only` when linked: it is not automatically called
pending or treated as a new execution. Published compact observation projections
retain their recorded scope, lineage and accounting separately from raw result
versions; consumers must select a declared cohort rather than sum every row.

Attempt rows retain identity, configured instruments, status, recorded timing,
token/cost measurements and structured grade summaries. Case rows retain exact
expected and actual outputs and pass flags. Compilation checks bind revisions
and process status/exit/time metadata; saved public-revision grades, supplementary
grades and build process measurements remain separate snapshots. Native process
results and secondary judge status, requirement verdicts and contradiction flags
are distinguished from implementing-model attempts. Judge explanations and quoted
code are omitted.

Per-exchange measurement rows include failed, unaccepted and unfinished exchanges,
not just accepted result turns. They retain request digests, ordinals, model labels,
HTTP status, constrained transport exception categories, route/backoff timing,
typed token/cache/reasoning details and reported
API fees. Native assistant-message, native final-result/per-model aggregates and
accepted-turn measurements are explicitly separate layers: they must not be summed
together or across carried prefixes. Native reported estimates remain distinct
from unavailable billed USD. Monetary JSON numbers decode directly to `Decimal`
and serialize as exact decimal text. Missing measurements remain null, including
historically absent cache counters.

The recursive field allowlist excludes solver sources, prompt and response text,
reasoning, tool commands/arguments/results, raw errors, process stdout/stderr,
judge prose, credentials and evidence archives. Process output byte counts are
retained instead of text. API environment-variable settings are omitted; endpoint
userinfo/query/fragment and host absolute paths are not exported. Full raw local
artifacts remain in ignored `results/`; authored puzzles and historical definition
snapshots are preserved independently in Git.

`verify_dataset(output)` and `python -m scripts.export_dataset --verify <output>`
validate only committed dataset bytes: safe flat shard paths, exact file inventory,
hashes, byte sizes and row counts. They do not require ignored inputs, credentials,
a model provider or Nexus. Export refuses an existing destination and detects input
changes before publishing the new directory.
