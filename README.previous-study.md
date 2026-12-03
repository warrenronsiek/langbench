# LangBench: evaluating code environments for LLM implementation

LangBench asks **which code environments help an LLM implement a correct change,
and at what expenditure?** Languages, source representations and task domains are
the experimental variables. Implementing models are fixed instruments within each
matched comparison. This is a constructed development study, not a universal
language ranking or a new model leaderboard.

The prospective protocol is [domain-cross-v2](docs/domain-cross-v2.md), with an
explicit [continuation amendment](docs/continuation-v1.md) for transport recovery.
The execution and evidence links below identify the declared source epochs. Earlier
calibration chronology is preserved in [README.history.md](README.history.md);
its scores are not pooled into this study.

## Research questions

1. Within each model and domain, how do language and initial source representation
   affect complete saved-source correctness and normal completion?
2. Does the plain/golfed contrast differ between the constructed CS and business
   populations?
3. What reported tokens, request charges, active work, infrastructure waiting and
   compiler feedback accompany those outcomes?

The business population contains domain records and business change requests.
Examples require distinguishing a vehicle's price from its financed amount,
requested from fulfilled inventory, eligibility dates, and the basis of a charge.
Every necessary rule is recoverable from the public source and account context;
solvers do not need unstated industry knowledge.

## The independent axes

| Axis | Levels |
| --- | --- |
| Model | DeepSeek V3-0324, Qwen3 14B, Qwen3 32B, Mistral Small 3.2 24B |
| Language | Python, JavaScript, Rust, C |
| Initial representation | Plain, golfed |
| Problem domain | CS, business |

Each domain has ten task families. Every family appears in all four languages and
both representations, and every variant is attempted by all four models with
three fresh repetitions:

**20 families × 4 languages × 2 representations × 4 models × 3 repetitions = 1,920 attempts.**

That is 160 source variants, 64 model/domain/language/representation groups of 30
attempts, and 640 task cells of three repetitions. Task families are the sampling
units; repetitions and fixture checks are related observations. The domain axis
is crossed with every other axis, rather than assigned to a particular language,
model or representation.

| CS families | Business families |
| --- | --- |
| Cache | Vehicle quotes |
| Configuration | Subscription invoices |
| Expressions | Return refunds |
| Intervals | Freight billing |
| Inventory | Inventory promises |
| Ledger | Purchase approvals |
| Planner | Loyalty redemptions |
| Policy | Warranty eligibility |
| Streaming | Order release |
| Workflow | Hotel stay charges |

The exact [catalog](catalogs/domain-cross-v1),
[configuration](experiments/domain-cross-v2/config.toml) and
[frozen plan](results/domain-cross-v2/plan.json) are the authoritative definitions.

## What plain and golfed mean

Plain specimens use named records, domain variables and ordinary helpers. Golfed
specimens shorten identifiers and layout and contract expressions or control flow;
business versions also use compact indexed records. These are authored golf-style
transformations, not claims of globally shortest programs. The previous study's
short-name treatment was mostly identifier renaming and was not code golfing.
Golfed/plain replaces that naming treatment; it is not an extra independent axis.

The external contract, feature request, public caller, examples and required
behavior are shared across each family's eight variants. Representation describes
the initial module: the implementer may rewrite its designated solution file and
introduce descriptive names in its answer.

The business and CS populations differ in content and public-context structure.
Their contrast does not isolate name informativeness or domain knowledge alone.
These are small, synthetic, stateless service excerpts rather than large
production repositories or reported production incidents.

## Construction and solver isolation

Every family has 65 grading cases. CS families have 13 regression and 52 feature
cases; business families have 20 regression and 45 feature cases. Separate public
examples are present in initial context. Before paid calls, validation requires:

- All 160 references pass their native Docker checks.
- Starters preserve their regressions and fail at least one feature case.
- Plain/golfed starter behavior agrees across languages.
- Independent hand calculations agree with the business oracles.

A post-run review found that 21 of the 650 CS grading cases also appear with
answers in the public contracts. None of the 650 business grading cases duplicate
their public examples. Excluding those 21 CS cases from the saved Haiku outcomes
changes no source-correctness verdict. The original grades are preserved, and
the [overlap and sensitivity audit](results/domain-check-feedback-haiku-v4/leakage-review-20261122/public-example-sensitivity.json)
qualifies the earlier description of all grading cases as hidden.

CS contracts, original plain modules and their evaluator inputs are retained from
prior calibration, with provenance. That earlier exposure is explicit; this is
not held-out confirmation. No recorded or interrupted old observation is silently
retried, regraded or pooled into the fresh matrix.

The solver receives the change request, public module and examples in a disposable
Docker workspace with an agentic shell. Every specimen executes in Docker with
network and resource restrictions. Only the designated solution file is submitted.
Gold solutions, evaluator cases, harness feature annotations, axes labels,
architectural skills, repository agent guides and host credentials remain outside
solver context. Engineering conventions govern the harness, not the specimens.

## Mandatory compiler completion

Whenever the model declares completion, the harness checks its exact current
source with a pristine trusted caller:

| Language | Automatic check |
| --- | --- |
| C | GCC C11 build |
| Rust | Rust 2021 build, short diagnostic format |
| Python | Bytecode compilation / syntax check |
| JavaScript | Node syntax check |

Python and JavaScript checks are not static type checking. Rust short diagnostics
prevent long golfed lines from amplifying ordinary messages into output-limit
failures; the command is uniform across that language's conditions.

A failed build returns deterministic compiler diagnostics and continues the same
conversation while budget remains. A passed build permits completion and makes no
semantic correctness claim. Each check preserves its source revision, hash,
build result and feedback. Hidden grading runs once afterward. The harness never
returns public- or hidden-case correctness during implementation, and no LLM judge
participates in the completion gate. Models may run their own checks voluntarily.

## Instruments, budgets and recovery

| Model | Pinned OpenRouter route | Requested reasoning |
| --- | --- | --- |
| DeepSeek V3-0324 | SiliconFlow FP8 | Unspecified |
| Qwen3 14B | DeepInfra FP8 | None |
| Qwen3 32B | DeepInfra FP8 | None |
| Mistral Small 3.2 24B | Venice FP8 | Unspecified |

Provider fallback is disabled and supported parameters are required. The exact
model IDs and request settings live in the frozen configuration. Reported labels
and route preferences do not attest actual served weights or provider-added
context. Configured pricing is explicitly unavailable; it is not a zero price.

Every cell receives 12 accepted turns, up to 8,192 output tokens per request,
nominally 24,000 reported tokens and 240 active implementation seconds, 20-second
tool commands, 8,192-byte process capture and 10-second program execution.
Reported budgets are checked between turns, so input-token and response-time
overshoots remain possible and are recorded. HTTP timeouts bound operation
inactivity, not strict total request duration. Tokens and time are not equal compute.

Transient 429/5xx, connection failures and known retryable failed responses retry
until usable success, without a retry-count ceiling. Partial output from a failed
response is preserved as evidence and quarantined from conversation and tools.
Jittered exponential backoff
starts at two seconds, caps at 60 seconds and honors valid server Retry-After.
The shared pinned route permits two active requests; both Qwen models share the
DeepInfra admission limit. Failed exchanges, route queues and backoff are recorded
as infrastructure time, outside the active solver clock. All known request charges
and usage still count as expenditure. Retries preserve the same request and
conversation; they do not replay tools or restart incorrect implementations.

Malformed native tool arguments are rejected without execution and represented
safely in later conversation, preserving the raw response. Permanent request or
compatibility errors retain transcript and workspace checkpoints as pending work,
rather than scoring them as wrong solutions. Interrupted paid conversations are
not silently restarted. Non-200 retry bodies and reset headers are not retained;
status and allowlisted Retry-After capture limit retrospective error diagnosis.

The controller monitors the original key-wide spending baseline with a USD 10
increase limit. Lower or unavailable billing readings back off, retain the observed
high-water mark and block later batch admissions while admitted work finishes.
A permanent metadata rejection drains admitted work before pausing. A valid
threshold crossing or explicit user cancellation still stops the owned child.
Billing lag, other consumers and in-flight requests make this an admission proxy,
not a hard wallet cap or a cohort invoice. Credentials are never recorded.

## Grading and analysis

Primary observations are **complete saved-source correctness** and **normal
completion plus correctness**, with scheduled, recorded, graded and pending
denominators. A source that happens to pass after budget exhaustion is distinct
from a normally completed implementation. Unchanged sources, build failures,
execution failures, malformed output, complete wrong answers, refusal, truncation,
resource exhaustion and pending infrastructure work remain separate.

Per-case feature and regression counts describe saved obligations. Partial pass
fractions, especially from an unchanged starter, do not establish implementation.
Complete, changed, normally executing wrong outputs supply semantic disagreement
witnesses; operational failures alone do not establish benchmark difficulty.

The [fixed calculations](scripts/domain_analysis.py) and
[continuation projector](scripts/continuation_analysis.py) report all 64 groups
and 640 task cells. Plain/golf and language contrasts match task, model and repetition and
retain both-graded and normally-completed denominators. Unrelated business and CS
families are never paired. Available subsets may be selected by outcome, so these
are descriptive comparisons, without significance, population, causal domain or
universal language-ranking claims. Any 30/30 group is disclosed as a ceiling;
cases are not changed in response to scores during a frozen run.

Expenditure includes every captured request, including retries and paused work:
Decimal reported-charge subtotals, unavailable charges, token lower bounds,
active time, infrastructure time and wall time. Missing accounting remains
unavailable rather than invented zero. Key-wide usage is reported separately.
A stronger model can provide a separate unblinded explanatory review through the
secondary judge workflow; it never overrides primary executable grading.

## Evidence and current execution

Before live calls, Nexus stores the frozen plan, catalog, harness, dependencies,
runtime identity, protocol, metric definitions and calculation code. Each attempt
archives its source, normalized and raw request evidence, tool transcript, compiler
revisions and original grade. Independent audits verify downloaded ZIP bytes and
members, conversation replay, request settings, final-source compilation and saved
grade/accounting bindings without rerunning models, programs or graders.

The audit cannot independently attest provider weights/context, all initial
physical container bytes, every shell side effect or clocks. It reconstructs the
public workspace boundary from frozen materialization code and inventory. These
capture limits remain explicit rather than being reported as complete attestation.

The separately frozen [eight-attempt control](experiments/domain-cross-control-v1/config.toml)
is closed: seven normal completions, one exhausted budget and one correct source.
All nine Nexus artifacts passed the independent audit; its
[completed publication](results/domain-cross-control-v1/completion/verification.json)
is verified. It qualifies delivery and capture, not benchmark difficulty or a
language ranking.

The first expanded cohort stopped after 45 recorded attempts when its earlier
monitor assumed every billing counter reading was monotonic. It retains eight
unfinished checkpoints, seven dispatched and one undispatched. Its
[interrupted report](results/domain-cross-v1/reporting/interrupted-v1/report.md) and
[verified publication](results/domain-cross-v1/interruption/prepared/verification.json)
preserve the original policy, all costs and unknown accounting. The repaired
monitor passes regression checks and has handled lower readings in the live run.

The `domain-cross-v2` epoch stopped with 443 recorded results, five unfinished
conversations and 1,472 unstarted slots. A failed network response containing only
`The` triggered an overly strict partial-output guard. All 443 attempt archives
and the definition passed the independent partial audit. See the
[saved partial report](results/domain-cross-v2/reporting/interrupted-v2/report.md),
[closed-batch progress](results/domain-cross-v2/progress.json) and
[preregistration verification](results/domain-cross-v2/preregistration-verification.json).
Its [interrupted publication](results/domain-cross-v2/interruption/prepared/verification.json)
has verified Nexus readbacks and an exact downloaded evidence archive.
Qwen32 has encountered provider-reported throttling in the shared DeepInfra pool;
a separately recorded minimal
[diagnostic](results/domain-cross-v2/diagnostic-evidence.json) is never scored or
used as an implementation.

The [mapped continuation](results/domain-cross-continuation-v1/continuation.json)
retains every one of the 443 results, continues the five approved checkpoints
with their consumed budgets, and starts the remaining 1,472 conversations. Its
[child configuration](experiments/domain-cross-continuation-v1/config.toml) and
[frozen plan](results/domain-cross-continuation-v1/plan.json) preserve the factors
and budgets. It does not replay tools or relabel old results as new calls.
Source epochs, actual observation IDs and slot lineage remain explicit. New calls
require validation and prospective registration; final comparisons and figures
require closed execution and independent evidence verification.

## Results

The run finished on November 8, 2026 at 5:31 p.m. Eastern. All 1,920 slots were
recorded and 1,919 were graded. One submission exceeded the 256 KiB source limit.
There were **337 fully correct saved sources (17.6%)** and **314 correct normal
completions (16.4%)**. [Full matrix](results/domain-cross-continuation-v1/reporting/final/report.md)

| Language | CS (240 each) | Business (240 each) | Overall (480 each) |
| --- | ---: | ---: | ---: |
| JavaScript | 79 | 23 | 102 |
| Rust | 62 | 22 | 84 |
| Python | 68 | 12 | 80 |
| C | 47 | 24 | 71 |

The table counts fully correct saved sources. Plain source scored 70/480 on
business tasks versus 11/480 for golfed source. On CS tasks the counts were
145/480 and 111/480. Among graded business pairs matched by model, language,
task and repetition, 63 passed only on plain source and four passed only on
golfed source. The representation changes cover names, layout and record
structure together. [Paired results](results/domain-cross-continuation-v1/reporting/final/report.json)

The highest group reached 21/30. Twelve of the sixteen golfed business groups
scored 0/30. DeepSeek contributed 209 of the 337 correct sources. Its CS totals
were 75/120 in each representation, and its business totals were 49/120 plain
and 10/120 golfed. [Source correctness figure](results/domain-cross-continuation-v1/reporting/final/figures/source-correct.png)

All 1,685 normal completions passed the automatic check on their final revision.
Of the 75 attempts that failed at least one automatic check, 31 later completed
normally and five finished with fully correct source.
[Normal completion figure](results/domain-cross-continuation-v1/reporting/final/figures/normal-correct.png)

The run captured 12,509 requests, including 794 retries, with zero terminal
provider failures. Known usage totals 17,943,717 tokens and $3.35697218375 in
reported charges. Charges for 790 requests remain unavailable. The archive audit
verified all 1,920 observations using 1,477 fresh downloads and 443 saved parent
downloads. [Audit verification](results/domain-cross-continuation-v1/audit/scan-0001/verification.json)

The continuation controller's exit remains unexplained. A supervised restart completed
the remaining 677 slots and preserved the 1,243 results already recorded.
[Recovery evidence](results/domain-cross-continuation-v1/recovery-evidence.json)

Nexus holds the final report, figures, audit and eight measurements for
`langbench-9b2351f690c3c4c3fb7111c1-run`. The published package was downloaded
and verified byte for byte.
[Publication verification](results/domain-cross-continuation-v1/completion/verification.json)

## Java and compiler feedback follow-up

The follow-up adds Java and a feedback axis to the original domain matrix. It
retains the 1,920 checked observations and schedules 2,880 new attempts. All new
arms use the same file editing tools. Raw arms receive their first build and run
in final grading, while checked Java receives build diagnostics when it submits
an uncompilable revision. [Follow-up protocol](docs/check-feedback-v1.md)

The Java comparison varies the completion policy within one editing environment.
The four historical comparisons also vary shell access, since the original
checked runs let the solver run its own commands.

### Haiku 5.5 companion

Haiku 5.5 uses the local Claude Code subscription. Its companion matrix adds
600 matched raw/checked pairs across all five languages, both domains, and both
source representations. All 1,200 attempts completed on November 22, 2026, with
1,155 submissions passing every hidden case (96.25%). Raw editing passed 580/600
(96.67%); compiler feedback passed 575/600 (95.83%). Only one of the 594 automatic
build checks returned an error, and 15 of the 40 cells scored 30/30. These results
provide little separation between environments for Haiku and call for harder
tasks before drawing language or type-system conclusions.
[Haiku results and limitations](docs/check-feedback-haiku-v1.md) ·
[Complete saved report](results/domain-check-feedback-haiku-v4/reporting/final/report.md)

## Source contribution control and CS correction

The follow-up study replaces the 21 CS grading inputs duplicated in public examples
and adds a no-implementation source condition: the public policy, examples and
caller remain, while the solution contains only its required entry point and a
constant placeholder. It schedules 3,000 fresh CS attempts and 3,000 controls
across all five models, five languages and both feedback policies. Empty controls
are a single condition alongside plain and golfed, without duplicate empty arms.

All 300 specimen variants passed native reference validation before model calls.
The [prospective protocol](docs/source-control-v1.md) defines the comparison,
historical business limitations, budgets and evidence boundaries. The
[isolated execution setup](results/source-control-v1/SETUP.json) identifies the
new checkout; parent studies and scores are preserved.

Execution is in progress. [Operational state](results/source-control-v1/OPERATOR-STATE.json)
and [recovery evidence](results/source-control-v1/recovery-001) distinguish saved
results from unfinished requests. The current
[API recovery manifest](results/source-control-v1/recovery-002/api-prepared.json)
supersedes its unlaunched predecessor. Provider credit availability is separate from
the USD 50 spending guard. Interrupted requests retain their original context,
tool results, accounting and remaining budgets; completed solutions are retained.

The Haiku portion is complete: **1,128/1,200 saved sources correct (94.0%)**, all graded and
archived, with zero remaining provider-error outcomes. The
[native cohort report](results/source-control-v1/reporting/haiku-complete/native-summary.md)
retains the full study's pending denominator and exact matched pairs.

| Domain | Source condition | Correct / scheduled |
| --- | --- | --- |
| CS | Plain implementation | 290/300 |
| CS | Golfed implementation | 287/300 |
| CS | No implementation | 292/300 |
| Business | No implementation | 259/300 |

CS remains near its ceiling even without implementation code. Business controls
fall to 86.3%; comparisons against the earlier business implementations also
differ in run period. All 594 automatic Haiku build checks passed, yielding zero
compiler-diagnostic repair opportunities. The remaining OpenRouter population is
unfinished; aggregate cross-model conclusions await those observations.
Normal completion plus source correctness is 1,117/1,200; 12 attempts exhausted
their solver budgets, including 11 whose saved sources passed grading.

The remaining API work uses an explicit
[provider admission amendment](results/source-control-v1/scheduling-amendment-001/README.md)
after a clean drain: three independent route queues share the original guard and
request caps. This keeps throttled Qwen work from occupying the workers needed
by other providers. Cases and model parameters remain frozen; scheduling order
and queue timing changes are retained in the experiment history.

## Working with the project

```sh
uv sync --locked
./scripts/install-hooks.sh
uv run python scripts/feature_map.py --list
uv run python scripts/feature_map.py --feature experiments
./scripts/check.sh
```

After Docker execution or specimen changes, build the development runtime and run
`./scripts/check.sh integration`. Active frozen studies use their exact archived
image digest, rather than substituting a newly built image. The current validation
is 746 passing unit tests, with 43 passing Docker integration checks against the
unchanged container runtime and specimens.

`uv run langbench --help` exposes catalog, reference validation, freeze,
registration, preflight, execution, reporting, secondary judging and archival.
New studies need a new named configuration and prospective registration before
paid calls. Export `OPENROUTER_API_KEY` in the calling shell; keep it out of files
and solver workspaces. Recorded attempts and partial paid conversations are not
ordinary retry targets.

Harness code is organized by [owning feature](docs/features), with explicit
external boundaries and matching specifications. [AGENTS.md](AGENTS.md) describes
contributor rules. Full older setup recipes and calibration evidence remain in
[the preserved history](README.history.md).
