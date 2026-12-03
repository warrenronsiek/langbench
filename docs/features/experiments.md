---
feature: experiments
---

## Portable local reruns

`python -m scripts.rerun` runs fresh experiments from a checkout without Nexus,
historical absolute paths, a released controller, or inherited spending history.
The default recipe reconstructs all eight source-control arms (6,000 attempts).
`--config TOML --catalog DIRECTORY` instead uses one existing experiment's complete
matrix and preserves its interaction, completion policy, seed, and budgets.
`--model`, `--task`, `--language`, and `--repetitions` select a matched subset.
The optional `--model-config` TOML replaces the named instrument panel explicitly.

```mermaid
flowchart LR
  A[Recipe and selection] --> B[Offline matrix preview]
  A --> C[Resolve runtime and fresh local setup]
  C --> D[Check tool versions and selected references]
  D -->|failure| E[Save failed validation without model calls]
  D -->|validate only| F[Save reference validation]
  D -->|execute| G[Preflight chosen instruments]
  G --> H[Existing batch collector and spend monitor]
  H --> I[Local raw results and closure]
  I --> J[Allowlisted measurement dataset]
```

`--dry-run` requires neither Docker, credentials, native CLIs, network access nor
an output directory, and creates no files. `--validate-only --output DIRECTORY`
resolves the Docker image, records selected language-tool versions, and grades
every distinct selected reference using the declared capture and program limits.
It invokes no model, authentication check, or Nexus operation. No-implementation
placeholders are not incorrectly required to preserve starter regressions.
`--execute` applies the same reference gate before admitting paid attempts.
Every reference must pass all its declared cases; a failed gate is a harness
validation failure with zero implementing attempts, rather than a model score.

Docker images can be prepared with `--build-image`; the authored pilot Dockerfile
and Java extension are reused. The immutable image ID and observed tool versions
are recorded. Apt package versions may differ when rebuilding later; fresh runs
are not claims of bit-for-bit historical execution or provider-weight identity.

Execution requires a fresh `--output` under ignored `results/` when inside the
checkout; an external raw directory is also allowed. Git-eligible project paths
such as `data/` cannot be used for full runtime output.
Every invocation gets a new run ID and fresh configuration names before freezing,
so historical observations are never overwritten or relabeled. `run.json` retains
the input instruments, selected plan paths, actual worker count, API spending
limit and runner source hash; `closure.json` records completed,
stopped, failed or interrupted execution and scheduled/recorded/pending counts.
The existing batch collector owns program isolation, provider recovery, session
cleanup and durable attempt files. This local path does not register, upload or
archive anything through Nexus.

OpenRouter execution requires an explicit positive `--api-spend-limit` and one
credential environment variable. A newly observed key-usage baseline feeds the
existing `KeyMonitor` and `watch_spending`; unavailable readings pause admissions,
and a threshold crossing cancels the local batch. This is a key-wide admission
guard, with billing lag and in-flight work, not a hard invoice ceiling. Direct
OpenAI/Anthropic API configurations can be previewed but cannot be executed here
without the supported OpenRouter accounting boundary. Subscription-only runs need
no API key or API spending cap.

Claude Code and Codex default to their supplied binary/version pins. The explicit
`--subscription-runtime installed` choice freezes the locally inspected identity
for a fresh instrument; `--claude-runtime` is an alias. No historical runtime
identity is silently replaced. Model access preflight uses the existing read-only
provider and subscription checks; failed preflight does not start an implementer.

After implementing execution or a reference/preflight/collection failure, the
local closure is written and
`langbench.history.dataset.export_dataset` produces compact allowlisted records.
The default destination is Git-eligible `data/runs/<fresh_run_id>/`;
`--measurements-output` selects another fresh directory. Full candidates, model
text, tool content and provider traces remain only in the ignored raw output.
Recorded failures and unknown costs remain measurements rather than fabricated
zero values. Fresh runs do not automatically restart unfinished paid checkpoints.
Reference-only validation saves its own toolchain and grade receipt without
creating implementing-attempt measurements. Configuration and runtime setup
errors before fresh plans exist do not start model calls.

`tests/test_rerun.py` exercises offline complete-product preview, matched smoke
selection, generic historical configuration preservation, local-only execution,
fresh output rejection, the existing spending guard, explicit subscription
identity, failure export, and the pre-inference reference gate with mocked external
boundaries. The public CLI and runtime-gate regressions were observed failing
before their production implementations.

`budget.runtime_output_bytes` freezes the combined per-process stdout/stderr cap.
It defaults to131,072 and accepts1..1,048,576 bytes. One sandbox configured from
that value is shared by the attempt's command, public-feedback and final-grading
paths. Changing it creates a new instrument definition and frozen plan.

`budget.program_seconds` freezes the deadline of each public or hidden specimen
execution process. Its default is10 seconds, with valid values greater than0 and
at most60. Attempts pass that value through the shared grader operations; the
build deadline and agent tool-command budget remain separate.

Experiments freeze a comparison before execution, run bounded independent attempts,
and optionally attach stronger-model assessments without changing measured grades.

The new domain/representation study crosses model × language × representation ×
problem domain. Ten task families per domain, four languages, two representations,
four models and three repetitions schedule 1,920 attempts, not an extra naming axis.
Frozen attempts retain explicit domain metadata; matrix exports and summaries keep
the domain separate, including when task names themselves supply no classification.
Earlier source files, plans, results and metric observations remain immutable history.

## Declared execution-epoch continuation

`experiments/continuation.py` keeps a typed `ContinuationManifest` beside a normally
frozen child `Plan`; neither `Plan` nor the strict `read_results` contract gains an
import exception. Each child slot has an actual parent attempt ID and exactly one
origin: retained terminal observation, approved continued conversation, or fresh
first execution. Matching uses `(variant, model, repetition)` and preserves the
ordered factor sequence as well as complete one-to-one coverage. Names and harness
source identities differ; catalog, runtime, model/request settings, solver budgets,
interaction, compiler policy, repetitions, seed and remaining configuration match.

`build_continuation` captures parent plan/definition/closure/audit and child-plan
file bindings, retains every existing parent result regardless of grade/status,
and requires an approval for every checkpointed unfinished parent directory.
`load_continuation` revalidates those exact bytes, parent writer closure, complete
audit coverage without issues, and old harness/catalog bytes from the archived
definition. It does not compare the old source with newer files on disk. Retained
result/archive/source/trace bytes remain bound to the independent audit and actual
parent paths. No observation is copied, relabeled or assigned a new harness digest.

Each restoration approval is independently byte-bound and names the parent attempt,
its complete approved file inventory, reconstructed request hash and structured
trace-prefix hash. The restoration loader verifies checkpoint/context/file and
budget continuity before admission. Manifest construction and validation call no
model, specimen, compiler, grader or Nexus operation.

`pending_continuation` excludes retained slots and valid new results, preserving
child plan order. It rejects retained-child execution directories, unknown paths
and incomplete child attempts; `--existing resume` never restarts such paid work.
`restoration_starts` returns approved starts only for selected continued child IDs
and rejects selecting retained observations. The ordinary batch executor still
receives an explicit attempt tuple. `logical_counts` counts retained observations
plus new child results, with the original scheduled denominator and explicit pending
slots. `retained_results` returns the actual parent `AttemptResult` objects and IDs;
reporting records separate logical-slot lineage instead of rewriting observations.

Combined expenditure uses retained parent traces and new child traces. Continued
child traces already include their original prefixes, so the old whole-cohort or
pending-trace subtotal is not added again. Terminal wrong answers are preserved;
an unaccepted failed response is infrastructure evidence, not a semantic retry.
The prospective protocol at `docs/continuation-v1.md` describes the declared
443 retained, five continued and 1,472 fresh slots and the disclosed source epochs.

`completion=compile-gated` applies to agentic-shell and workspace-edit. Each model
stop triggers a fresh build of the exact submitted source with the trusted caller.
Python/JavaScript receive syntax checking; C/Rust receive their declared native build.
Only build output returns to the model. Failure continues the same conversation if
budget remains; success permits completion without revealing any semantic tests.
Compiler checks and their source digests are retained separately from the one hidden
grade. `completion=model-stop` preserves earlier behavior; source-revision/edits keep
their existing feedback lifecycle and reject the new completion policy.

The follow-up in `docs/check-feedback-v1.md` freezes workspace-edit for three new
arms. The four historical languages use the original catalog and runtime with
`model-stop`. Java has matched `model-stop` and `compile-gated` arms on the same
extended runtime. All three share file access, model settings and budgets. Historical
checked observations keep their actual identities and shell tool treatment.

Explicit provider recovery retries unusable transient exchanges until success, using
the frozen route, cooldown and concurrency rules. Recovery has no retry-count ceiling.
All requests and unavailable accounting remain durable, while failed-exchange and
backoff time are recorded separately from the active solver budget. Permanent invalid
requests pause with public workspace/transcript evidence and no terminal result or
semantic failure. Such directories remain pending and require inspection rather than
silently restarting a paid conversation. `SessionGroup` closes recovering sessions
before an interrupted batch drains workers, preventing indefinite backoff from blocking
cancellation. An already active synchronous HTTP operation may still take time to stop.
The run controller must monitor spending during recovery, not merely between batches.

The prospective `source-edits` interaction keeps the source-revision lifecycle,
public feedback, budgets and one final hidden grade, while requesting ordered exact
edits to the sole editable file. Its separate public packet states the atomic
application rules and supplies the full known source. Later feedback acknowledges
the reconstructed SHA-256; the original source plus successful ordered edit history
defines the next source without repeatedly echoing the whole file. Empty edits
retain a revision opportunity. Every returned raw answer is saved as `edits.json`;
each valid round also retains reconstructed full source, digest and public Grade.
Malformed or invalid later edits are explicit ungraded submission errors, with
no earlier-source fallback. Existing `source-revision` packet bytes and feedback
remain unchanged; this transport requires its own frozen plan and future cohort.

The explicit frozen `interaction` defaults to `agentic-shell` for earlier cohorts.
`source-revision` instead requests a complete structured source file with no tools.
The harness writes it exactly, retains numbered revision prompts/source/digests,
and supplies compiler plus public-example feedback using a pristine runner. Public
success never removes a declared revision opportunity. Hidden grading runs once
after the final valid revision or an explicit budget stop. Malformed structured
source, refusal, truncation, and provider/infrastructure outcomes remain ungraded
and distinct from delivered programs that fail compilation or semantics. A later
invalid revision is not silently replaced by an earlier valid source. Matrix
exports declare interaction and feedback policy. See `docs/challenge-v2.md` for
pre-call calibration gates and the harder cohort's separate population.
Source-mode provider turns use the remaining declared attempt time, rather than
the older agentic loop's additional 120-second per-call ceiling. Program builds
and execution retain their independent Docker limits.

```mermaid
flowchart TD
  A[Configuration and catalog] --> B[Freeze shuffled matrix and hashes]
  B --> C[Validate frozen inputs]
  C --> D[Fresh public workspace]
  D --> E[Model turn]
  E -->|tool call| F[Isolated command and saved trace]
  F -->|budget remains| E
  E -->|finished or budget exhausted| G[Extract source and grade]
  E -->|provider failure| H[Persist incomplete attempt]
  G --> I[Immutable attempt directory]
  I --> J[Optional tool-free judge]
  J --> K[Separate validated assessment]
```

`freeze` produces the Cartesian product of selected variants, named model configs,
and repetition indices. A seeded shuffle controls execution order, not provider
sampling. Each attempt has a deterministic identity. The plan includes hashes of
all task artifacts and a shared harness evidence inventory: every `src/langbench` file
(excluding `__pycache__`), `uv.lock`, `pyproject.toml`, and `containers/Dockerfile`, plus
the immutable runtime image ID. Mutable docs, tests, and results are excluded. The
same inventory supplies Nexus archive bytes; changing dependency/runtime definitions
invalidates a frozen plan even when the local image ID is unchanged.
`validate_plan` rejects drift before an attempt; changing code requires a new plan.
Plans do not contain credentials. Frozen records use schema version 1.

Transport is part of the frozen environment. The direct-API `language-naming-v1` plan
and its zero-observation HTTP-401 preflight remain archived under their prior harness
revision. Adding Codex support changes the current digest and requires a new cohort,
`language-naming-codex-v1`; the old plan is not silently re-frozen or reused against
changed source. Restoring the old archive is a separate reproducibility operation.

The Codex cohort has passed Terra/Luna/Sol no-tools engineering smokes and an actual
dynamic Docker shell roundtrip. Its 480-attempt plan is frozen and preregistered;
keyless Terra/Luna preflights are ready. All 92 unit and five Docker integration
checks passed, and all 480 study attempts completed. The first four scheduled attempts
remained in the unchanged study when later attempts continued through explicit resume
with the same bounded parallelism and no failure retries. Final observations and
their edit-application limitation are retained in `docs/validation.md` and the reports.
Its session route uses
saved local ChatGPT authentication and a dynamic Docker-backed shell, not direct API
credentials. Native host tools/instructions must remain suppressed, with empty
`environments` supplied on each thread and turn; metadata verification gates admission.
The internal dynamic-tool dispatcher (`features.code_mode_host = true`) is distinct
from the disabled model-visible capability (`features.code_mode = false`). Neither
control enables a native model-accessible host execution environment.
Do not infer model availability from a successful saved login. Any unsupported model
stops the configured cohort without substituting another instrument.

`cells` exports one cell per selected task/language/naming/model combination with
explicit structure, full-module context, full compile/execute feedback, and repetition
indices. The expanded matrix fixes these latter factors; it does not test paradigm,
expression density, richer types, or constrained context by implication.

`run_batch` admits at most the frozen `parallelism` setting (four by default), creates
one HTTP client per active attempt, and collects results on the calling thread. It
checks finished work before refilling. Provider/infrastructure failures stop new
admissions; already running requests finish and remain recorded. There are no automatic
request retries. Unexpected exceptions propagate after draining admitted work.

The CLI's `--existing resume` skips only results whose attempt, catalog, harness, and
image match the frozen plan. Failed recorded attempts are retained, not retried.
Incomplete directories without a final result require inspection. The default rejects
existing attempt outputs. `--limit` applies to the remaining planned work.

Before direct-API execution, a read-only model preflight validates credentials and access.
Failures produce a preflight report and start no implementing attempts. Access checks
are not coding-model observations. Frozen task/grader/model/metric definitions are
registered in Nexus before calls; if history is unavailable the local frozen archive
and registration error remain visible. Registration never invents outcomes or usage.
Codex needs its own retained local session/model/isolation checks before live admission;
metadata access and coding smokes remain distinguishable from frozen benchmark attempts.

`run_attempt` owns materialization, the model/tool loop, submission extraction,
grading, and result persistence. Only the public starter and task contract enter
the workspace. All attempts use the same initial instruction; source discovery is
part of tool use, and the whole public module is available. Provider turns are saved
before commands execute. Source, prompt, normalized turns, raw request/response
trace, tool results, digests, implementation time, and grade are retained. Existing
attempt directories are never overwritten. An interrupted directory remains visible
and requires inspection; automatic resume/retry is not implemented.

API budgets limit model turns, per-response output, reported cumulative tokens, wall
time, and each command. Codex must explicitly select
`max_output_tokens = "provider-default"` because app-server exposes no equivalent
per-response cap. Its outer turn, cumulative reported-token, wall-time, and command
controls remain. Every provider turn receives the remaining declared attempt time
as its timeout, including agentic shell; there is no separate 120-second agentic
response cap. The client contributes its own instructions/protocol and internal
retry behavior, so route cohorts must not be treated as interchangeable.
Reported-token limits are checked between responses: a response's
input usage can cross the threshold. They are not hard pre-request dollar or token
ceilings. Wall time is checked between operations. HTTP timeouts bound inactivity
per network operation rather than the entire response, so a continuously arriving
response can exceed the attempt wall budget. Docker cleanup adds operational overhead.
Unknown usage does not disable turn/time limits. Missing accounting and failed
provider calls leave total expenditure unknown, with known prior turns retained.
Each result also retains known token and exactly priceable dollar lower bounds; a
later unaccounted request does not erase earlier reported expenditure.
Codex reported counters retain thread scope. Intermediate turns retain the latest
cumulative count, which can arrive late. Budgets/lower bounds take the maximum of
summed emitted usage and the largest cumulative counter, never add them together.
Its subscription dollar allocation remains unavailable, not zero, and
API token-price estimates are not applied to subscription attempts.
An execution or grading outage after fully accounted provider turns retains their
known token and price totals; infrastructure availability does not alter usage.

Terminal states distinguish completion, budget exhaustion, provider-output truncation,
refusal, submission failure, provider error, and infrastructure error. Source-producing
refusals, truncations, and failed terminal envelopes retain executable grades. HTTP
and transport failures remain ungraded, with known prior turns and failed-request
evidence retained. Budget-exhausted submissions are still graded. The report preserves
ungraded states. Failed HTTP calls never imply zero expenditure.

`assess` gives a separately configured judge the public contract, reference source,
submission, and executable case evidence. Model/treatment labels are withheld where
possible; language cannot be reliably blinded. A typed assessment records requirement
verdicts, evidence, limitations, and disagreements with executable results. Each
new judge result also retains the provider adapter's available request/response
trace, including failed calls with no returned turn. Older results without traces
remain readable with an empty trace; unavailable upstream detail is not inferred.
Invalid judge output and usage are retained separately; no judge can rewrite the
primary grade.

The CLI reserves the assessment destination and a staging workspace before calling
the judge. Complete results replace the reservation atomically. An interrupted or
raised failure leaves an inspection sentinel that blocks repeated paid calls; a
returned structured judge failure remains a complete saved result.
The API tests and scripted integration attempt are harness tests, never observations
about a real implementing model.


## Recovering domain-study controller

`scripts/domain_run.py:run_controller` admits only unattempted slots from a frozen
OpenRouter plan while checking the key-wide spending counter during an active CLI
batch. Provider retry/backoff remains inside the pinned provider session; the
controller never changes model routes, retries a whole implementation or replays
a recorded result. The CLI runs as the current environment's Python interpreter
with `-m langbench.cli` in a new process group, so its owned PID is the collector
that drains cancelled sessions rather than an extra launcher process.

The controller requires explicit plan, catalog, output, original baseline and
runtime paths. Before dispatch it validates the plan and a caller-supplied
`preregistration-verification.json`: `passed`, `driver_sha256`, `plan_sha256`,
`plan_mtime_ns` and `baseline_sha256`. Baseline bytes cannot silently change or
reset the guard between sessions. Every model must declare recovery and use the
same monitored OpenRouter key environment. Runtime metadata is exactly
`image`, `lease_name`, `lease_id`; Docker inspection checks the pinned image,
running container ID and `owner=langbench` / `purpose=active-evaluation-runtime`
labels. No Docker programs execute in these controller checks.

Key reads use the read-only `/api/v1/key` endpoint with a ten-second network
operation timeout. Configured polling is at most fifteen seconds; the monitor
subtracts request time from the wait before its next poll. Snapshots contain only
numeric usage/delta/high-water, HTTP status, retry delay, timestamp, state and an
exception class when unavailable.
Credentials, key labels/hashes, headers and raw metadata are never recorded.
Timeouts, HTTP408/425/429/5xx, malformed/nonfinite metadata, and readings below the
saved high-water mark are unavailable for new admission. They preserve the raw
numeric reading when present and the last trusted conservative delta; a decrease
does not establish whether the provider returned stale data or corrected billing.
The monitor retries with exponential delays from two through sixty seconds and
honors a longer valid numeric or HTTP-date `Retry-After`. High-water is the maximum
saved observed counter or the original baseline, and survives controller sessions.
No new batch starts until a fresh counter reaches that high-water value.

Metadata recovery never interrupts an already admitted paid CLI batch. The child
is polled at configured intervals while metadata requests wait for their retry
time; no retry delay blocks for more than one configured polling interval. A
permanent metadata rejection such as HTTP401/403 records its status, blocks further
admission and lets an admitted child close naturally before pausing. Missing local
credentials still pause before any admission. A fresh reading at the spending
threshold or an explicit user cancellation sends one SIGINT only to the
controller's own child process group.
The CLI cooperatively closes recovering sessions and persists pending workspace
and conversation evidence. An in-flight HTTP operation and delayed billing may
outlast the stop request: this is an admission proxy, not a hard wallet cap. The
controller waits up to sixty seconds for collector closure; a still-live child is
recorded as `all_invocations_closed=false` and prevents any automatic resume.

Nonzero CLI exits, no progress, runtime failures and partial attempt directories
also stop the controller. `--existing resume` preserves completed records and
allows only untouched slots, after every earlier controller session is proven
closed. Any incomplete attempt or `pending-state.json` requires inspection;
there is no automatic restart of a paid conversation. Such work remains pending,
not an incorrect answer or a synthetic provider-failure score.

Session, invocation, progress and closure records bind source SHA, plan SHA/mtime
and the original baseline. Accounting scans all saved request events, including
retries and pending traces, using Decimal costs. Missing charges and unreadable
or missing trace files remain explicit, with no complete cost total claimed.
Key-wide spending may include earlier cohorts, other consumers and billing lag;
it is not allocated model expenditure. Solver budgets remain the runner's concern,
with infrastructure recovery time separately captured there.

The controller's tests stub all HTTP, runtime inspections and child processes.
They cover a threshold before dispatch, a threshold while a child is busy,
cooperative pending capture, unavailable/decreasing counters, missing credentials,
a collector closing concurrently with a failed guard, a still-live child blocking
resume, metadata Retry-After and persisted high-water recovery, natural draining
after permanent metadata rejection, permanent-request pauses, recorded/partial
directory preservation and unknown retry costs. No live API, Docker execution or
Nexus mutation is performed by those tests. Earlier frozen controller snapshots
retain their original immediate-pause behavior; this change requires a new cohort.

## Shared feedback-study controller

`scripts.feedback_run` verifies the released study, its three frozen plans and
definition archives, runtime lease receipts, original key baseline and monitor
source before admission. The shared study directory contains `study.json`, the
inherited `spend-snapshots.jsonl` history and the three arm roots. Its session
receipts bind the release and the ordered selection of untouched attempts.

The controller interleaves the independently shuffled legacy raw, Java raw and
Java checked plans in the ratio 4:1:1. It preserves each plan's order and filters
terminal observations from that same sequence on resume. One `run_bound_batch`
pool admits at most eight attempts across all three plans. A bound job carries
its plan, catalog, attempt and destination. The existing single-plan `run_batch`
uses the same collector. Both retain one HTTP client per attempt and collect
archival callbacks on the caller's thread. The shared process preserves one
pinned-route recovery state and one session cancellation group.

The spend monitor runs independently of the workers and archival callback. A
fresh reading below the effective session limit opens admission. Transient
unavailable metadata pauses refills and lets active attempts finish. Permanent rejection
closes admissions and drains active work. A valid observation at or above the
limit or an explicit interrupt closes recovering sessions. The key reading is
an admission proxy because provider charges and in-flight responses can arrive
after a poll. Saved request charges and unavailable charges remain separate
from that key-wide counter.

The original release binds a USD 10 limit. A prospective operational amendment
can authorize USD 50 from a clean session boundary with `--spend-amendment`.
The amendment binds the original release, baseline, prior session starts, and
the revised controller. The new session records the effective cap and amendment
digest. The original study and its key counter history remain authoritative
for spend accounting across both sessions.

The controller writes a session closure after its worker pool and monitor have
exited. The latest closure records scheduled, terminal, pending, archived and
partial counts by arm. An incomplete attempt or missing prior session closure
requires inspection before resume. A saved terminal attempt remains terminal
even when its Nexus archive needs repair.

## Haiku feedback companion

The Haiku companion has matched raw and compiler-checked plans over the same
200 variants and three repetitions. Both use the expanded Java image, pinned
Claude Code adapter and existing workspace editor and completion loop. The
pair verifier binds the shared catalog, runtime, transport budgets, and full
600-coordinate product. Preserve the OpenRouter study and keep the companion's
provider and token accounting separate. See [the model card](../check-feedback-haiku-v1.md).

The completion epoch retains the two successful original Rust pilot observations
through explicit plan-slot lineage. Two original adapter errors remain recorded
as diagnostics, with fresh attempts linked to the corrected execution source.
A controller runs one worker per arm concurrently, records exact plan/source and
lineage hashes, and preserves accepted attempts when waiting for quota. Final
completion requires all 1,200 logical slots and their Nexus archival receipts.

A recorded administrative scheduling amendment can increase
`--workers-per-arm` from one through four. Each stream executes the existing
one-attempt batch operation with its frozen parallelism of one. Streams own
disjoint deterministic slices of the selected attempts. The controller records
the global limit in start and closure receipts, and SIGUSR1 drains every active
stream before a new scheduling session starts. The amendment is captured
separately from the task plans, source lineage, prompts and per-attempt budgets.

## Source-control study

The prospective source-control matrix contains 6,000 new attempts in eight plans.
Fresh corrected CS specimens cross ten families, five languages, plain/golfed
sources, raw/checked completion, three repetitions and five models. A separate
no-implementation population crosses all twenty families, five languages,
raw/checked completion, three repetitions and the same five models. All arms
use the same file editor. Private grading inputs must be disjoint from public
examples before freezing and again before admission.

The controller validates the released plans, shared registered definitions,
catalog, runtime lease, scripts, original key baseline and inherited spend history.
It interleaves conditions within eight API workers and eight Haiku workers, reusing
the shared batch collector and route admission limits. API admission waits for
known key usage and uses the existing $50 total increase from the original
baseline. Provider recovery preserves accepted prefixes and records wait time.
SIGUSR1 drains active work before resume; low disk also closes admissions.
Partial attempts or unclosed controller sessions require inspection. An optional
explicit frozen-ID selection admits the preregistered pilot through the same
guard and lifecycle, then the full run resumes from its retained observations.

Each terminal observation publishes through the registered-definition delta
operation. Failed archival remains visible and is retried after the model pools
close. Closure counts cover all 6,000 slots even for a selected pilot, with pending
and archived counts explicit. No full definition archive is copied per attempt.

## Pristine Haiku operational recovery

The auxiliary `scripts/source_control_slice.py` lives in the canonical repository
and imports the original release validator and execution modules from the frozen
source-control checkout. Invoke its file path with that checkout and its `src/`
on `PYTHONPATH`; module-mode dispatch would select the frozen `scripts` package.
The metadata-only `prepare` action seals the original study/release/controller,
prior closure, exact untouched Haiku selection, plan files, adapter source and API
checkpoint files. Operational approval and archival of this separate manifest
precede the `run` action. Preparation makes no provider or Nexus call.

The slice holds the original controller lock, skips every terminal observation
including previous provider errors, and rejects any selected partial directory.
It admits only original Claude CLI attempts through eight workers, retaining their
original IDs, budgets, prompts, runtime and registered definitions. CLI/authentication,
pinned runtime and disk checks precede admission. SIGUSR1 drains active work.
Callbacks archive observations in the original project namespace. Separate start
and closure receipts remain under the recovery operation; they do not replace the
original controller closure. Clean resume skips completed slice observations and
retries only missing archival. API checkpoint hashes and the old closure are
verified again after workers finish; no API checkpoint is admitted or rewritten.
The per-operation closure does not declare the full 6,000-slot study complete.


## Sealed workspace checkpoint recovery

`scripts.source_control_restore` is an explicitly versioned operational amendment
for the eight paused OpenRouter file-editing attempts. It leaves the frozen core,
plans, original logical IDs, catalog, settings and budgets intact. The recovery
driver owns the exclusive sealed checkpoint move and a SHA-bound manifest outside
the attempts tree; the helper only reads that manifest and the captured parent.

The helper verifies exact inventory bytes, frozen coordinates and full accepted
requests, normalized turns, usage, tool feedback and compiler feedback. A local
MockTransport and a temporary public workspace validate file operations without
network calls, compiler invocations or program execution. Raw and checked prefixes
are supported, including zero-turn checkpoints. Late unaccepted responses stay in
the raw trace with explicit retired indices, and their tools are never promoted.

A narrow captured session adapter uses the frozen Responses implementation with
its original workspace purpose and exact ready request. It is injected only for
the eight approved restorations. Live continuation restores captured public files
and compiler evidence, carries accepted turns, token counts and consumed clocks,
and never reruns old tools. The restoration receipt adds the sealed parent path,
manifest path and digest, operational adapter digest and unchanged base harness
digest. This documents additional recovery behavior rather than retroactively
claiming it was part of the initial release.
# Single native sleep continuation

`scripts.source_control_native_restore` is an operational sidecar for exactly one
allowlisted source-control attempt. It pins the original plan/result/transcript,
model configuration, ready-request state and frozen native adapter source. Loading
reconstructs the unchanged public starter after its one accepted `list_files`
operation; it does not accept the interrupted native `ReadFile` request. The
original result and Nexus run stay linked explicitly from the new restoration
receipt. Original-terminal relocation, admission, execution and publication belong
to the caller; importing or loading this sidecar performs none of those actions.

The sidecar reuses `ClaudeCliSession.turn` and the frozen runner. Its factory seeds
the two exact historical wire exchanges and ready messages through version-pinned
private adapter fields, rather than introducing a native protocol interpreter.
Only the exact synthetic sleep sentinel may retry, after the frozen decoder
validates the remaining model, authentication source and tool inventory. Other
errors remain errors. Repeated dispatch keeps the same messages, a shared remaining
timeout and every wire response. Backoff is bounded and cancellable.

All known wire usage counts toward the 24,000-token threshold, including the
2,164 tokens of the interrupted response. The preserved prefix therefore consumed
4,275 tokens, not merely its 2,111 accepted-turn lower bound. No further request is
allowed after that threshold; output caps use the remaining known allowance.
The next accepted turn carries the exact cumulative wire total while its own
usage and the original accepted turn remain unchanged. Input usage is known only
after a response, so the threshold has the same possible last-request overrun as
the frozen runner. Eleven accepted turns and 225.1868922081776 recorded active
seconds remain from the original budget. Missing wire usage blocks continuation
instead of being fabricated as zero. Saved-transcript tests replace CLI dispatch;
they make no model or candidate-program calls.


The explicit `source_control_restore_run prepare` operation copies all eight
original checkpoint inventories outside attempts and validates the copies without
relocation or model calls. `run` acquires the same study controller lock, verifies
all original bytes again, checks positive account credit and the original $50
key-wide spending guard, then retains the original directories in a separate
retired location. Only pristine destinations at the original logical IDs receive
the restored batch. The adapter factory is scoped by approved destination path,
exact model configuration, purpose and resume state. It carries all known wire
usage, including retired responses, into future token caps and cumulative usage.

Recovery publishes through the existing registered delta callback and writes
separate operational start, move and closure receipts. It never replaces the
original study controller closure. A repeated provider block preserves the newly
captured pending prefix and requires a new reviewed amendment; an older checkpoint
or already-started recovery cannot be silently replayed.

## API recovery stopped admission

After API recovery workers close, the operational driver reinstates every absent
canonical attempt directory from its exact retired checkpoint. It verifies all
retired and copied bytes and records `reinstated_attempt_ids` in the separate
closure. Retired originals and sealed copies remain present. Existing new
directories, partial checkpoints and terminal results are never overwritten.
An ordinary resume therefore encounters a checkpoint requiring inspection instead
of treating an unadmitted original ID as pristine work with a reset budget.
Synthetic stop tests cover zero, some and all admitted jobs, retain newer partial
evidence, and prove ordinary admission is blocked for reinstated checkpoints.


Recovery v3 retains an already-received valid late response as a buffered response
instead of discarding its decision and making a fresh stochastic request. The
manifest loader verifies that it is the single final unaccepted HTTP-200 response
from the configured served model to the exact pending request, and validates it
with the unchanged decoder. Its receipt names the buffered response index.
The adapter delivers it once through the normal decoder and tool loop without
another HTTP dispatch, raw trace event, request count or usage charge, then
delegates future calls to the original provider recovery operation. Valid
truncations and refusals remain terminal; invalid tool requests retain their
deterministic rejection feedback. Already-paid buffered normalization is allowed
even at the known wire-token limit; subsequent network requests are blocked.

## Route-isolated source-control scheduling amendment

`scripts/source_control_route_run.py` is an explicitly captured operational wrapper,
not a replacement frozen controller. Preparation requires the shared controller
lock, a clean latest closure, no current partial attempts, a terminal native cohort,
and the unchanged released plans, catalog, sources, baseline and inherited spending
prefix. Historical failed closures stay intact and hash-bound. Preparation only
writes the remaining exact ID selection, original route queue order and source
bindings; it performs no model calls or candidate execution.

The wrapper stably partitions the original interleaved pending jobs by the frozen
recovery key `(endpoint, provider.only)`. Qwen14 and Qwen32 share DeepInfra; DeepSeek
uses SiliconFlow and Mistral uses Venice. Each route calls the unchanged bounded
batch operation with two case workers, for at most six active cases under the
released eight-worker ceiling. All routes share the original admission control and
session group. A terminal provider or infrastructure failure drains every route;
exceptions cancel shared sessions and wait for admitted collectors and callbacks.
Durable callbacks are serialized. Within-route FIFO describes case admission;
concurrent HTTP dispatch order remains unspecified by the frozen route limiter.

Execution requires a SHA-bound admission referencing the published verification
receipt, checks the captured FIFO selection before dispatch, and patches only the
controller module's imported batch binding for the duration of its existing run
operation. That operation still owns the shared lock, exact release checks,
provider/runtime preflight, original $50 key-wide guard, archival callbacks,
graceful drain and numbered controller closures. The binding is restored on every
exit. Separate scheduling start and closure receipts preserve the wrapper,
admission, predecessors and new controller closure. Launch from the frozen
checkout's Python import path so the released controller and guard are selected.

The amendment changes global case order and where jobs wait before admission.
Queue and infrastructure timing therefore belong to a new scheduling epoch.
Requests, route pins, retries, active-time/token/turn budgets, cases and grading
remain unchanged. Selection uses pending identity and provider route only, without
consulting semantic scores. Synthetic tests hold one route while another finishes,
check shared failure drainage and callback preservation, and verify admission
hashes and restoration of the original imported binding without any model calls.
