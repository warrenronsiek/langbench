# V8: substantial feature integration calibration

Status: frozen prospective protocol before V8 implementing-model calls. The
complete catalog, private checkers, calculator and 48-slot plan are held.
Construction and definition archives must be stored and downloaded exactly before
execution. Construction corrections remain visible. After calls, observations
belong in README.md and docs/validation.md; this protocol remains unchanged.

## Question and motivation

LangBench measures how a code environment supports correct LLM modifications.
The implementing model is a fixed instrument. The eventual comparison concerns
languages, programming styles, naming, representation and verification support.
Before comparing those environments, the tasks must avoid both ceilings and
floors, and delivery failures must be separated from program errors.

V7 did not meet that condition: Terra passed all 48 repairs, including 12/12 in
every language. Each successful repair touched only one to five diff hunks in a
large shared runtime. Luna's errors do not make this a calibrated instrument for
Terra. V7's primary and secondary results, failures and rejection remain intact.

V8 replaces small seeded repairs with substantial additions to three different
working modules. This changes task domain and modification size together; rate
differences from V7 cannot isolate either factor. No construction witness,
reference complexity or mutant kill proves that a model will find a task hard.
Actual fresh attempts determine that.

## Fixed population and tasks

The intended population is **three tasks × four languages × Terra/Luna × two
repetitions = 48 primary conversations**. Python, JavaScript, Rust and C receive
the same three abstract tasks, bounds and fixture population. Each
model/language cell therefore contains six attempts. Each model/task cell
contains eight attempts. No task selection, easier language-specific version,
sample-size change or resource change may follow implementing-model outcomes.

| Domain | Working legacy module | Requested addition | Substantive error |
| --- | --- | --- | --- |
| Planar geometry | Exact points, lines, intersections, angular order and ring location | Materialized Boolean overlay, topology, literal-boundary analysis and composition | Wrong selected region, connectivity, hole, boundary or point classification |
| Trace execution | Mutable-heap bytecode interpreter with calls and handlers | Trace compiler, guards, virtual-object deoptimization, frame reconstruction and resumed execution | Wrong result, ordered effect, alias, mutation, return or exception continuation |
| Controller synthesis | Reachability, SCCs, fixed-policy safety and SAT | Observation-uniform finite-memory synthesis and universal infinite-play checking | Incorrect existence answer, losing returned controller or incorrect counterexample |

The complete public contracts define the numeric protocols, errors,
allocation and step order, all bounds and every tie convention. Direct trace
execution receives only legal exit continuations, so replaying an unavailable
prefix cannot implement deoptimization. Controller actions are A[m,obs(v)];
after successor w the update is U[m,obs(w)] using old memory. Parity means the
largest priority occurring infinitely often is even. Geometry counts connected
components of the filled interior and bounded open components of the complement
of the whole regular-closed result. Kissing components can jointly enclose a hole.

Correct alternative algorithms are allowed. Eager trace simulation, complete
geometric reconstruction and bounded exhaustive controller search are valid
within the same public domain. The task cannot secretly require an optimizer,
SAT use or a particular representation to make a compact solution invalid.

## Construction and provenance

The three legacy modules were implemented and validated before their authors
received extension requests. The stored combined baseline artifact is
`langbench-difficulty-v8-baselines-8b50f6a3e90a9835372b9e19-evidence`.
Its SHA256 is
`8b50f6a3e90a9835372b9e198340650e1263055b8b13bb2bf1f7c6ec6f952ddb`.
Root knew the feature ideas earlier; agents share a filesystem. This is procedural
separation, not an attested blind experiment. Sources, authorship, generators,
shared primitives and corrections must remain disclosed.

Root held semantic examples before feature gold/oracle execution in
`results/difficulty-v8-development/manual-core.md`. Exact packet translations and
complete expected results must be held before running them. Separate oracle
authors receive the full public contract but must not consult feature gold code.
They must independently derive topology, trace state transitions or controller
winningness rather than translate the native implementation. Geometry and trace
behavioral normalizers and controller strategy/certificate validators are part of
the evaluator and stay private.

Before freezing, require four-language whole-stream reference success, working
legacy preservation in every starter, independent manual/oracle agreement,
substantive normally executing semantic-mutant kills, boundary and
interaction coverage, arithmetic/storage/output proofs and measured runtime
headroom. Run C ASan/UBSan checks. Execute native code only in Docker. Correct
references must fit well inside the resources available to candidates. Do not
create difficulty by increasing inputs until a language times out. Retain every
construction mistake and correction, including faulty manual expectations.
Starters expose explicit unsupported new operations, which are expected negative
controls and cannot establish difficulty. Only fresh changed model submissions
can supply the eventual substantive error witnesses. This replaces the earlier
draft's inappropriate strict-error requirement for feature-absent starters.

Root selected 96 hidden checks (80 feature and 16 legacy) and eight public
examples per domain before primary calls. Exact inputs, expected outputs and
strata are stored in the final catalog. Hidden and public inputs
are disjoint. Cases within a domain are correlated tests of one task, not
independent projects or samples.

The geometry oracle splits exact rational segments and uses vertical slabs and
event columns to recover open-cell connectivity. Its native reference instead
groups embedded graph walks. The trace oracle uses eager logical heaps and
independently reconstructed continuations; it validates and executes finite
numeric artifacts to bind compiled claims to effects. The controller oracle
enumerates complete tables and checks recurrent odd-priority cycles; its native
reference uses SAT/CEGIS. Shared public mathematics, legacy primitives and input
generators remain potential common-mode dependencies. Agreement is evidence,
not proof that the contract or evaluator is infallible.

All three domains have independently held answers for 104 inputs. Geometry's
four references and sanitized C emit the same 79,651-byte stream; controller's
stream is 1,116 bytes; trace's is 10,291 bytes. These include eight public and
96 hidden inputs. Slowest measured whole streams are below one second, leaving
wide margin against the 30-second grading limit. These measurements concern the
held population, not every combination allowed by the public domain. Separate
boundary, legacy, ownership, arithmetic, parser, storage and sanitizer checks are
retained with construction corrections. Trace's structural-capacity probe
includes a valid artifact larger than the experimental capture cap; its full
output is redirected inside Docker for that construction probe. The held trace
stream stays far below the cap, which remains identical for every language.

Six normally executing semantic mutants per domain exercise concrete region,
connectivity, alias, ordered-effect, exception, finite-memory and lasso errors.
Their sources, full outputs, independent classification and construction
provenance are retained. They validate discriminating checks and scoring, not
model difficulty. Some trace inputs are metamorphic changes to overwritten
initial values and intentionally share final observables; 80 feature checks are
not 80 independent reasoning tasks.

Before release, administrative draft/HOLD instructions were removed from final
geometry public copies; their earlier versions and exact projection diff are
preserved. Required legacy behavior, type definitions, bounds and feature
semantics were preserved. New-operation placeholders return explicit unsupported
or incomplete values so that an unimplemented feature does not prevent the
whole stream's working legacy checks. The private evaluator never treats those
placeholders as a substantive difficulty witness.

## Instrument and controls

The `agentic-shell` instrument exposes only the public Docker workspace. Models
may read, edit, build and run public or self-authored tests. Only the designated
module is submitted; grading reconstructs pristine runners. Hidden cases,
references, evaluator scripts, repository instructions and architectural skills
are excluded. Native host execution, model-visible MCP, skills and host roots
are excluded and audited against saved provider traces.

Use saved-login Codex Terra `gpt-6.1-terra` and Luna `gpt-6-luna`, medium reasoning,
CLI 0.162.1, SHA256
`74c6a6d263f40d65f99c27a815275f5b4ed0bcc2baecc396b4cf3255498bdfc0`.
There is no direct API route, copied credential or fallback. The immutable image
is `sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754`.

Fixed resources are 60 agentic turns, 1200 seconds, 720000 reported tokens,
provider-default response output, 90 seconds per shell command, one CPU and
768 MiB, 40 seconds for grading build, 30 seconds for the whole graded stream,
1 MiB capture, and 262144 bytes of final source. Four conversations run in
parallel. Shell and provider work are bounded by the remaining attempt time.

The observed V7 120-second agentic provider subdeadline has been removed.
A regression demonstrates that a simulated 180-second response is accepted
inside the declared budget and rejected when the remaining budget is shorter.
Judge results now retain available session traces even if a request fails before
returning a turn. These changes do not alter old outcomes or establish the cause
of V7's generic secondary-provider errors. The combined updated harness passed
311 unit tests and 20 Docker integration tests; the final check log is retained
with readiness evidence before calls.

The eight earlier shell engineering controls passed exact grades with changed
sources and real read/edit/build/run traces. They used the same native CLI,
runtime, interaction and declared resources, with the earlier stricter provider
subdeadline. Their accepted engineering-only decision is
`langbench-shell-controls-final-b7d7c5dd77eaa387bbd6c898-decision`.
The new deadline regression, complete native references and fresh route
preflight supplement that evidence. Perfect engineering controls are expected
and cannot establish task difficulty.

## Measurements and admission

Grade each final module once. Preserve all 48 scheduled slots, including failures
and missing grades, exact required-output correctness, behavioral correctness, per-mode
diagnostics, changed/unchanged sources, tool feedback, build/run errors,
provider/delivery outcomes, elapsed time and available accounting. There are no
outer retries, manual repairs, fallback sources or post-result regrades. A model
may correct ordinary shell errors during its original attempt.

Raw whole-line byte identity is separately retained. Compiled trace IR has no
required canonical spelling: its unrestricted byte identity is excluded from
required-output exact scoring. Compiled artifact validity, compilation errors
and the exact downstream observable blocks remain required. Alternative heap IDs
and fuel-only differences belong to behavioral normalization rather than that
exact required-output observation. The exact calculator and artifact checks
must be frozen before calls.

Behavioral correctness accepts equivalent geometry numbering and walk rotation,
trace allocation naming, and any genuinely winning controller. Canonical-only,
step/fuel-only, malformed, incomplete or unchanged-starter outcomes cannot
establish substantive difficulty. A legal but false NONE answer is an existence
error when refuted by an independently verified winning controller; it is not an
unsupported endpoint. Strict errors must occur in normally built and exited,
fully parsed final programs with actual substantive semantic disagreement. Every
case in the whole 96-line output must be semantically complete before an attempt
can supply that witness. A wrong complete line cannot hide malformed output on a
different case. Trace disagreements involving LIMIT are conservatively excluded
from strict witnesses. Unsupported endpoints, broken artifact references and
missing records are reported separately.

Admission requires all of the following, fixed before calls:

1. All 48 slots are recorded and graded with intact evidence, and no terminal
   provider, infrastructure, refusal, truncation, delivery or exhausted attempt
   budget outcome.
2. Each Terra/language cell has 1..5/6 exact and behavioral successes and at
   least one strict substantive error in a changed, completed final module.
3. Each Terra/task cell has 1..7/8 exact and behavioral successes and at least
   one strict substantive error in a changed, completed final module. This additional
   prospective gate prevents a completely solved domain hiding in the mixture.
4. Each Luna/language cell has fewer than six exact and behavioral successes.
   Zero remains an explicit diagnostic floor and cannot support a Luna ranking.

Report all task/model/language cells, including small-cell perfect results,
floors, errors and output/canonicalization disagreements. Do not select a
convenient subset after results. A perfect pooled Terra language cell or a
perfect Terra domain rejects expansion. Passing this development filter would
permit further work; it does not automatically launch an expanded study.

Three constructed domains and two repetitions do not establish a general
language ranking or statistical power. Naming/style factors and additional
languages remain future work after useful difficulty is demonstrated. Model
usage is reported as a lower bound when native accounting is incomplete;
allocated subscription USD is unknown, not zero. Any stronger-model secondary
review is unblinded, separately archived, and cannot alter executable grades or
the primary admission decision.

## Frozen identities

- Plan: `results/control-v8-calibration/plan.json`, 48 randomized slots.
- Catalog SHA256: `549934e6ffae7805281e1337c831d3c312a3c40eabb4e0831204985c96b413ff`.
- Harness SHA256: `cdc445571acc38b7980b3d1a6e96fdcd959fdf28babee93b6a285e68eeedf747`.
- Calculator SHA256: `e582f8aff54faa980edecbfca896968701041d92e5593dcb51660db5c5142358`.
- Final native fixture check: `results/difficulty-v8-development/root-assembly/final-catalog-validation.json`, all 12 references pass 96/96; every starter preserves 16/16 legacy cases and emits 96 complete lines.
- Public surface check: `results/difficulty-v8-development/root-assembly/final-public-surface-proof.json`; all 12 workspaces exclude references, hidden fixtures, private evaluators and repository guidance.
- Construction evidence is versioned separately from the definition archive; both are immutable prerequisites for execution.
