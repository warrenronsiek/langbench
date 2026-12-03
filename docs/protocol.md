# LangBench experimental protocol: language and naming cohorts

Status: 10 task families, 80 language/naming variants, and 650 shared evaluator inputs.
All 80 gold solutions pass all 65 family cases; all 80 starters pass 13 regressions and
miss at least one feature. Starter outputs agree across languages and naming treatments;
independent expected-result oracles checked all 650 cases. The prior direct-API matrix
was registered as Nexus planned run `langbench-c53cb7a58441f297189c9c19-run`; live model
metadata checks returned HTTP 401 for Terra and Luna, leaving 480 planned, 0 recorded,
and 480 pending. Its exact archive remains historical evidence.

A new `language-naming-codex-v1` cohort is frozen using the saved local Codex
ChatGPT session. No-tools live smokes completed for Terra, Luna, and Sol. The same
480-attempt schedule has 160 cells across 80 variants, a successful Docker-backed
dynamic-tool roundtrip, and `ready` keyless preflights. Nexus preregistration is
`langbench-9501fc0399fd3c6285d2b922-run`. Validation passed 92 unit and five Docker
integration tests. The cohort is complete: 480/480 attempts have executable grades,
with 441 full successes and 39 correctness failures. Terra passed 240/240; Luna passed
201/240. No provider/infrastructure failure or outer attempt retry occurred. All 480
Sol assessments are valid structured results with zero declared contradictions;
that declared field is not an independently verified agreement rate or proof.

Implementation reported-token lower bounds total 10,343,329; judging lower bounds
total 4,465,945. Complete totals and subscription USD allocation remain unknown.
These results are conditional on ten synthetic task families and this Codex environment.
Terra's ceiling performance cannot distinguish treatment effects in this population.
Artifact auditing found all 39 failed submissions byte-identical to their starters;
they built and executed with valid protocol, but the requested change was never applied.
All 441 changed submissions passed. Thus the observed environment effects include
whether the agent actually writes its edits using the supplied tool protocol, not only
whether it can reason about the language or synthesize a correct patch.

## Research questions

Measure correctness and expenditure for equivalent feature requests across code
environments. Test language, naming, expression density, structure, domain types,
available feedback, and bounded context as distinct factors where possible.
The effects may differ by task and implementing model. Training exposure, ecosystem
familiarity, toolchain diagnostics, and representation all contribute to observed
language differences; this experiment does not isolate a language's intrinsic quality.

Architectural preferences used to construct the harness are not treatment-selection
criteria or grading rules. Define requested behavior first, then author representations.
Use nondirectional hypotheses initially: a treatment may help, harm, or have no
detectable effect. Do not choose tasks only because they showcase a favored paradigm.

The unit of execution is an independent conversation on one task-language-naming-model
cell. The unit of task diversity is the underlying family. Repeating a cell measures
sampling variability; it does not create another independent problem. A language
comparison estimates an environment effect that includes compiler/runtime behavior,
libraries, training exposure, and the authored translation. Naming comparisons within
a language provide narrower contrasts, but must still account for token length and
incidental source differences. This design cannot isolate intrinsic language quality.

## Experimental population

The cases are cache expiry, layered configuration, expression precedence, interval
exclusions, inventory cancellation, ledger reversals/idempotency, dependency ordering,
descendant access scopes, late-event windows, and workflow retry/cancellation. Each
has a public contract, existing implementation, reference,
and 65 cases (13 regression, 52 feature-designated). Some generated feature-designated
inputs may incidentally be handled by a baseline; every starter must fail at least one
feature case. Every case is used for every variant of its underlying task.

Each task has Python, JavaScript, Rust, and C versions, with descriptive and short
internal identifiers: 80 variants. Naming transformations preserve logic and the public
entry point, not formatting density. References and starters are verified independently
through the same external runner. This is a controlled explicit-flow experiment, not an
idiomatic-language tournament. It does not yet test functional style or code golf.

Case generation uses fixed seeds and authored boundary examples. The original three
families used seed `20261031`. Expected
interval lengths were constructed by integer-point set difference rather than the
reference splitting algorithm; policy outcomes by path segments rather than string
prefix matching; ledger outcomes by accepted additions minus reversed identities.
The resulting case files are versioned source artifacts. `tasks/author_expansion.py`
retains deterministic input generation for the seven added families and independent
expected-result oracles for all ten. Configuration uses reverse entry lookup; planner
expectations enumerate valid permutations; streaming recomputes admitted-prefix
contributions; expressions use shunting yard; inventory tracks individually owned
units; cache uses an ordered entry list; workflow uses a transition table. The original
three input generators were not retained. This dataset is fixed, not regenerated during
an attempt; the expansion script's `--check` verifies exact source regeneration.

The matrix uses canonical textual outputs and bounded valid inputs to avoid differences
in serialization libraries, numeric overflow, malformed-input policy, wall clocks,
and external services. Time is explicit input when needed. Outputs preserve complete
observable snapshots, orders, receipts, and states rather than lossy summaries. This
choice limits generalization. The task population is synthetic and does not represent
all software engineering work or a formal proof benchmark.

## Ten-task development catalog

| Family | Change | Primary semantic obligations | Status |
|---|---|---|---|
| Event ledger | Reversals and duplicate IDs | Ordered effects, idempotency, balance | Implemented |
| Availability intervals | Subtract exclusions | Half-open bounds, unions, overlap | Implemented |
| Access policy | Descendant scopes | Segment boundaries, deny precedence | Implemented |
| Layered configuration | Overrides, null, and explicit deletion | Precedence, missing/null distinctions | Implemented |
| Dependency planner | Cycles and stable ordering | Graph constraints, deterministic ties | Implemented |
| Streaming aggregation | Windows and late events | Event-time admission, query boundaries | Implemented |
| Expression evaluator | Exponentiation and precedence | Parsing, grouping, right associativity | Implemented |
| Inventory allocation | Partial fulfillment and cancellation | Conservation, active IDs, ordering | Implemented |
| Bounded cache | Expiration and eviction | Explicit time, recency, deterministic ties | Implemented |
| Workflow engine | Retry and cancellation | Legal transitions, terminal states | Implemented |

Before adding further tasks, specify all observable rules, author the oracle, verify
the gold and baseline, and check that equivalent behavior is feasible in each language.
The implementer receives the requirements needed to solve the task. Hidden inputs and
gold source remain private to the evaluator. Undisclosed business rules are not scored.

## Treatments and controls

- Language shortlist: Python, Rust, C, Java, Kotlin, Go, JavaScript, TypeScript, Clojure,
  Haskell, and an exact pinned Bend version. Python, JavaScript, Rust, and C adapters
  exist today; the other languages are future work.
- Naming: descriptive versus short identifiers. This is separate from code golf.
- Structure: explicit iteration/mutation, functional transformation, and native idioms.
  Compare within supported subsets; do not force unnatural full-factorial combinations.
- Density: intermediate bindings versus compact expressions; a separate deliberate
  code-golf track must declare its transformations and constraints.
- Type/contracts: ordinary interfaces versus richer domain constraints. A proof-assisted
  track must distinguish a supplied checked specification from a requested proof.
- Feedback: start with full local development access. Later matched ablations can
  remove diagnostics, compilation, or execution separately. Existing type information
  remains a distinct factor even when tool feedback is withheld.
- Context: start with the complete small public module. Later compare bounded excerpts
  with explicit dependency interfaces. Equal semantic information and equal token
  budgets answer different questions and must not be mixed silently.

Hold public contracts, underlying cases, prompt policy, tool capabilities, budgets,
and sampling configuration steady within a matched comparison. Record native code size
and provider token usage rather than padding all languages to equal line counts.
Use independent fresh conversations, reset workspaces, and randomized execution order.
Do not install harness skills or host hooks into solver containers.

Solver access is limited to its public workspace and tools in the disposable runtime.
No network access or host credentials are required for a specimen. Agents can invent
tests and use compiler/interpreter feedback, but cannot inspect evaluator inputs or
reference solutions. The external evaluator restores its transport adapter and grades
the extracted solution separately. Equal semantic requirements are held steady;
equal source bytes, line counts, and provider token counts are not imposed.

## Evaluation

Primary full success requires a successful build/load, successful process exit, exact
output protocol, all regressions, and all feature-designated cases. Preserve per-case
and per-requirement evidence to examine partial success. Matching a reference patch
is never required. Build failures, regressions, crashes, timeouts, malformed output,
provider errors, and infrastructure errors remain distinguishable observations.

Case-level coverage is diagnostic, not a substitute for all-cases task success. Cases
can overlap requirements and do not have equal semantic weight. Avoid averaging case
pass fractions across families as though each case were an independent software task.

Validate the benchmark before models: gold passes, baseline preserves old behavior,
baseline misses the new feature, and known fault patterns should be rejected. Broader
mutation testing, additional independent generators, and native-language review are
required before treating the suite as a strong correctness proxy.

A separately configured stronger model can assess requirement coverage, evidence,
maintainability concerns, uncertainty, and disagreements with the executable grade.
Hide implementing-model and treatment labels where possible; language remains visible.
Audit a sample of assessments and disagreements manually. Judge outputs are secondary
interpretations and never replace the measured test result.

## Resources and accounting

The prior direct-API configuration is `experiments/language-naming-v1/config.toml`:
10 tasks × 4 languages × 2 naming conditions × 2 implementers × 3 independent
attempts = 480 scheduled attempts. It dispatches at most four attempts concurrently.
The seed controls scheduling only; provider stochastic reproducibility is not promised.

Its implementing instruments are `gpt-6.1-terra` and `gpt-6-luna`, both using the
Responses API with `medium` reasoning. They are smaller same-provider instruments;
this does not test cross-provider generalization. No usable Anthropic credential is
available for an alternate Haiku instrument. The stronger secondary judge is
`gpt-6.1-sol`, `medium`, configured in `experiments/language-naming-v1/judge.toml`;
that API judge was not executed. Official model pages do not separately list dated snapshot IDs;
retain requested and provider-reported model identifiers without claiming immutability.
The HTTP 401 credential preflight does not establish direct-API access to a selected model.

The Codex configuration is `experiments/language-naming-codex-v1/config.toml`,
with `provider = "codex"`, saved ChatGPT authentication, and no API credential or API
price schedule. The existing session is reused by the supported local client; tokens
are not extracted or copied into specimens. Official sources describe the
[authentication methods](https://learn.chatgpt.com/docs/auth),
[non-interactive saved authentication](https://learn.chatgpt.com/docs/non-interactive-mode),
and [app-server integration](https://learn.chatgpt.com/docs/app-server).

Before benchmark admission, live metadata must confirm the requested instrument and
the intended isolated tool surface. The design supplies only a dynamic Docker-backed
shell, suppresses native files/shell/apps/plugins/MCP/skills/hooks, and requests
`environments = []` for every thread and turn. Failed or ambiguous isolation/model
checks stop the cohort. Do not treat a successful local login as proof that every
requested model is available or every unwanted host capability was disabled.

Model-visible code mode remains disabled (`features.code_mode = false`). The trusted
dispatch host is
enabled (`features.code_mode_host = true`) because dynamic tools require it; this is
distinct from supplying a native host-execution capability to the model. The planned
Codex runtime is `codex-cli 0.162.1`, executable SHA-256
`74c6a6d263f40d65f99c27a815275f5b4ed0bcc2baecc396b4cf3255498bdfc0`, with
default service tier. Successful no-tools proofs for
[Terra](../results/codex-compatibility/terra-no-tools.json),
[Luna](../results/codex-compatibility/luna-no-tools.json), and
[Sol](../results/codex-compatibility/sol-no-tools.json) retain auth type, model, suppression
metadata, completion, and counters. Failed dynamic-tool probes are also retained and
remain engineering-only evidence.
A [successful dynamic Docker proof](../results/codex-compatibility/terra-docker-roundtrip-v4/proof.json)
records one actual shell call, Docker output `42`, a separate successful execution
check, and final `DONE`. Its 8,501 cumulative tokens belong to this engineering probe,
not the frozen scientific batch. No native execution or rerouting events were observed.

This route includes Codex's own instructions, protocol, and internal retry behavior.
The app-server interface does not provide the direct API's per-response output cap:
the frozen budget must explicitly state `max_output_tokens = "provider-default"`.
Outer turn, cumulative reported-token, wall-time, and Docker-command controls remain.
Those differences prevent an unqualified pooled API/Codex comparison.
The no-tools probes reported 4,017 input tokens each despite zero instruction-source
paths, zero enabled skills, no active MCP tools, and zero workspace roots. Therefore
the Codex context is not byte-identical to the caller's prompt or to the HTTP route.

Codex usage comes from thread-scoped reported counters with its accounting scope
retained. `Turn.cumulative_tokens` exposes the latest available progress counter;
reported-token budgeting and lower bounds use `max(sum(emitted usage), max(counter))`,
never their sum. Counter events can arrive late. Missing coverage stays unknown.
Subscription consumption is not a zero-dollar measurement.
Its dollar allocation is unknown, and direct-API price multiplication is inapplicable.

Direct-API standard USD prices per million tokens, verified 2026-10-31:

| Instrument | Input | Cached read | Cache write | Output |
|---|---:|---:|---:|---:|
| [Terra](https://developers.openai.com/api/docs/models/gpt-6.1-terra) | 1 | 0.05 | 1.25 | 5 |
| [Luna](https://developers.openai.com/api/docs/models/gpt-6-luna) | 0.10 | 0.01 | 0.125 | 0.50 |
| [Sol](https://developers.openai.com/api/docs/models/gpt-6.1-sol) | 2 | 0.10 | 2.50 | 10 |

Cache-write estimates use the standard 30-minute schedule where applicable. Regional,
service-tier, retention, or long-context price adjustments are not silently inferred.
The present workload uses bounded context and standard requests. Estimates remain
configured observations rather than invoices.

Store all reported input/output tokens, cached input, cache writes, reasoning subsets,
configured dated price estimates, implementation time, tools, build/execution evidence,
and unknown accounting. Cache and reasoning subsets must not be double counted.
Cost per solve includes failed attempts; if any selected cost is unknown, report that
the complete cost is unknown. Judge usage is separate. Current budgets are response-
boundary thresholds, not strict pre-request bill limits.

Preserve separate known-token and exactly priceable dollar lower bounds from reported
turns, including earlier turns before a later request fails. Group subtotals count
these once while complete totals remain unknown; they never replace the missing-data
flags or permit a complete cost-per-success claim. Missing pricing remains unavailable.

## Analysis and confirmation

Show planned, recorded, pending, graded, and successful counts. Group by implementing
model and treatment; include task counts and partial capture. Do not compare partial
groups with differing task mixes as if balanced. Token totals from different provider
tokenizers are expenditure observations, not a universal measure of computation.

Report two outcome denominators: observed success divides by all recorded attempts,
including provider/infrastructure failures; graded success divides by attempts with an
executable grade. Keep the terminal-state breakdown next to both. Pending attempts
are neither observed failures nor successes. The primary result is full task success;
aggregate regression/feature counts support failure diagnosis. Costs include unsuccessful
attempts. An unknown cost prevents a complete cost-per-success estimate even when a
known subtotal is available.

The first report is descriptive. Subsequent analysis should estimate within-task
paired effects, model-by-treatment interactions, and uncertainty at the task-family
level. Replicates reduce sampling noise but do not increase independent task diversity.
Choose later sample sizes using pilot variability and a declared practically meaningful
effect. Freeze analysis choices before confirmation; evaluate promising conventions
on new holdout task families. Do not turn a small exploratory ranking into a universal
language recommendation.

For a fully balanced batch, summarize matched cells by task before pooling across
tasks. Do not let a family with more cases, captured repetitions, or retries silently
receive greater scientific weight. Show model-specific comparisons before any pooled
summary, inspect floor/ceiling effects, and distinguish exploratory comparisons from
subsequent confirmation. Confidence procedures should resample task families rather
than treat repetitions or individual inputs as independent tasks. The current CLI
prints descriptive aggregates; it does not implement inferential analysis.

If a fixture defect, provider incompatibility, or budget change requires a revision,
retain the original plan/results and document the reason for the new batch. Do not
merge revised attempts into the old matrix or silently rerun failures until success.
Compatibility smoke attempts and engineering mock-provider tests remain separate from
the frozen scientific batch. Published conclusions must identify the complete task
population, runtime image, model configurations, budget, and observation coverage.

## Execution and expansion sequence

1. Retain the completed 80 gold/starter checks and prior harness validation evidence
   (64 unit tests and 5 Docker integration tests); validate the new transport separately.
2. Freeze each cohort's 480-attempt matrix, export its rows, and register definitions in
   Nexus with a stable occurrence timestamp and exact archived plan/catalog/harness.
   The harness digest and archive use one inventory: `src/langbench`, `uv.lock`,
   `pyproject.toml`, and `containers/Dockerfile`. Mutable docs/tests/results are excluded.
3. Verify the route's authentication, exact model availability, and isolated solver
   context before admitting implementing work.
4. Run the frozen batch with bounded parallelism. On provider/infrastructure errors,
   stop new admissions and preserve active attempts. Never silently retry outer failures;
   retain the Codex client's separate internal-retry limitation.
5. Inspect descriptive outcomes, difficulty floors/ceilings, and evaluator defects.
6. Add matched style, type, proof, tooling, context, and additional-language treatments.
7. Add richer repository excerpts, independent holdouts, and task-level inference.

`run` automatically preflights credentials and registers the frozen plan. Explicit
`--existing resume` skips validated recorded results; failed observations remain in
history and are not rerun. Incomplete directories require inspection. A changed task,
harness, model configuration, or budget requires a new frozen plan.

The prior direct-API plan and exported cells are
[plan.json](../results/language-naming-v1/plan.json),
[matrix.csv](../results/language-naming-v1/matrix.csv), and
[matrix.json](../results/language-naming-v1/matrix.json). The
[registration receipt](../results/language-naming-v1/registration/nexus-plan.json)
pins a 757,608-byte archive with SHA-256
`c53cb7a58441f297189c9c192bb50c07a13db0d1486973db552c1e84cefd1158`;
upload/download comparison verified exact bytes. Nexus retrieval confirms the run is
`planned`, references ten family cases, and contains no observations. The
[preflight](../results/language-naming-v1/preflight.json) and
[report](../results/language-naming-v1/report.json) preserve the access failures and
empty outcome population. Current source changes invalidate execution of that old
plan in this checkout; restoring its archived inputs preserves reproducibility.

The Codex cohort's actual [plan](../results/language-naming-codex-v1/plan.json),
[CSV cells](../results/language-naming-codex-v1/matrix.csv),
[JSON cells](../results/language-naming-codex-v1/matrix.json),
[ready preflight](../results/language-naming-codex-v1/preflight.json), and
[registration receipt](../results/language-naming-codex-v1/registration/nexus-plan.json)
are retained separately. The 785,041-byte archive has SHA-256
`9501fc0399fd3c6285d2b922e989e7b03cc5a14d7582bcd0eafd677f3088e67b`; download comparison
verified exact bytes. Its immutable initial assertion is `planned`; execution completion
is reported by a later lifecycle record rather than rewriting preregistration.

The first four attempts completed as an initial chunk of this frozen schedule and all
passed their 65 cases. Execution then completed the remaining 476 using
`--existing resume`, at most four concurrently, without changed settings, outcome-driven
tuning, or retries of correctness failures. They remain actual study attempts,
not development smokes to discard. The [batch log](../results/language-naming-codex-v1/batch.log)
retains execution history, and the [final report](../results/language-naming-codex-v1/report.json)
records 480 planned, 480 recorded, zero pending, and all grades. The complete population
supports descriptive matched comparisons, conditional on the task families and models.
It does not establish a universal language ranking. Commands retain the
`freeze`, `register`, `preflight`, `run`, and `report`
interface while selecting the Codex configuration. Saved local sign-in needs no API-key
environment variable; login repair occurs through Codex outside chat. Subscription
quotas apply and there is no fallback to API-key billing.

The [first Sol assessment](../results/language-naming-codex-v1/assessments/13eee7ede1af30d61c34.json)
is one example secondary interpretation using the Codex judge configuration. The
[assessment summary](../results/language-naming-codex-v1/assessment-summary.json) records
480/480 `assessed` outputs, zero malformed results, and zero declared contradictions.
All 480 primary run IDs were verified against the complete paginated Nexus index;
source hashes and the frozen plan also match. Completion lifecycle
`langbench-a01cf8acfcaeaf6bc2eaf2f1-cohort-completed` appends to the preregistered run,
whose derived frontier is now `completed`.

The [completion receipt](../results/language-naming-codex-v1/nexus-completion.json)
records artifact `langbench-a01cf8acfcaeaf6bc2eaf2f1-completion-evidence`, 741,943 bytes,
SHA-256 `a01cf8acfcaeaf6bc2eaf2f14f36462c02667b12b3016cd11087afa21e148e3b`.
Upload/download comparison verified exact bytes. Its 486 files include all 480 exact
secondary-assessment JSONs, reports, plan, and the
[primary archive manifest](../results/language-naming-codex-v1/completion-manifest.json).
This is durable artifact capture, not 480 separately indexed Nexus grade records.
Judge outputs never replace executable grades, and no correctness failures were retried.

Failure interpretation is bounded by the saved artifacts. All 39 unsuccessful attempts
submitted unchanged starters, including attempts whose final message contained raw
patch text without a shell write. Applying those patches afterward would change the
submission definition and is not part of this scoring pass. They remain correctness
failures under the preregistered agent workflow, not infrastructure exclusions.
A new follow-up must freeze any improved tool-compliance validation or editing surface
as a separate cohort, and add harder tasks to avoid the Terra ceiling, before claiming
a stable language ranking. The current result remains useful evidence about this
combined language/representation/Codex-tool environment.

Keep Nexus as evidence storage. It must not pick treatments, execute models, infer
missing success, or determine an optimization objective.

## Related work

[MultiPL-E](https://arxiv.org/abs/2208.08227) provides parallel multilingual programming
problems and investigates language features/frequency. [SWE-PolyBench](https://amazon-science.github.io/SWE-PolyBench/)
provides multilingual repository-change tasks. LangBench's intended distinction is
matched manipulation of representation and development feedback, including smaller
implementers and explicit expenditure. This is a research direction, not a claim that
no prior study has considered these factors. The current [Bend project](https://github.com/bendlang/bend)
targets proof checking; pin its version and evaluate those capabilities in a defined track.

