# Domain × representation calibration: admission-monitor revision

This fresh prospective cohort asks whether changing the code environment changes
implementation correctness and expenditure. Four independent axes are crossed:
requested model, language, code representation, and problem domain. It adds ten
business-maintenance families to ten retained CS families. Golfed/plain replaces
the earlier descriptive/short identifier treatment; it is not another naming axis.

The full matrix is 4 models × 4 languages × 2 representations × 2 domains ×
10 families per domain × 3 fresh repetitions = **1,920 attempts**. There are
64 aggregate instrument cells with 30 scheduled attempts each and 640 task cells
with three repetitions. Task families are the sampling units. Repetitions, fixture
checks, and the multiple paired contrasts are related observations.

## Cases and public context

`catalogs/domain-cross-v1` has 160 variants. CS contracts, original plain source and
650 evaluator inputs/answers are retained from `tasks/`; their earlier exposure is
explicit, and prior observations are not pooled. Golfed CS forms use shorter
identifiers, compressed layout and conservative expression/control contractions.
Business forms contrast named domain records/helpers with compact indexed expressions.
These are authored golf-style transformations, not claims of globally shortest code.
Authoring scripts and provenance retain the transformations and original source hashes.
Representation is the initial code condition. Models may rewrite the designated
solution file and introduce their own names; submitted code need not remain golfed.

Business families cover vehicle quotes, subscription invoices, return refunds,
freight billing, inventory promises, purchase approvals, loyalty redemptions,
warranty eligibility, order release, and hotel stay charges. Requests express the
business change or defect. Existing code and public account context supply every
rule required for an unambiguous answer. Domain distinctions include price versus
funding, requested versus fulfilled quantity, eligibility dates, and charge bases.
These are synthetic, small stateless service excerpts, not production incidents or
large codebases. Domain populations differ in content and public-context structure;
the domain contrast does not isolate domain knowledge or name informativeness alone.

Each family has 65 hidden cases and a separate public example population. The same
request, public context, caller, cases and expected behavior apply across all four
languages and both representations. Public examples belong to initial context;
the harness never returns public- or hidden-test correctness during implementation.
Only the designated solution file is submitted. Gold solutions, evaluator cases,
authoring provenance, axes labels, architectural guidance and skills remain outside
the solver workspace. All specimen execution happens in networkless Docker.

Required fixture controls are: every reference passes, every starter preserves all
regressions and fails a feature case, plain/golf baseline outputs agree across
languages, and independent hand calculations agree with the business oracles.
Gold and starter checks are instrument validation, not implementing-model results.

## Compiler completion gate

The new `completion=compile-gated` interaction preserves the agentic shell. Whenever
the model declares completion, the harness builds its exact current source using
a pristine trusted caller. C uses GCC C11; Rust uses Rust 2021 with short diagnostic
formatting to avoid long golfed lines amplifying warnings into output-limit errors.
Both forms and both domains use the same language-specific command. Python and
JavaScript receive syntax checks, not a claim of static type checking.

A build failure returns deterministic compiler diagnostics and continues the same
conversation while budget remains. A successful build permits completion but says
nothing about semantic correctness. No LLM judge or hidden/public-case outcomes
participate in this gate. Every check retains its compiled source hash, diagnostics
and feedback. Final hidden grading runs once, separately. Budget exhaustion remains
distinct from normal completion, including when its final source happens to work.

All cells use 12 accepted model turns, an 8,192-output-token cap narrowed by remaining
reported budget, nominal 24,000 reported tokens and 240 active implementation seconds,
20-second tool commands, 8,192-byte process capture and 10-second program execution.
Reported tokens are checked between turns, so a request's input usage may overshoot.
HTTP timeouts bound network-operation inactivity, not a strict total response deadline.
Those limits and any overshoots are recorded rather than silently treated as equal
compute. Every frozen plan binds the exact archived Docker image.

## Friendly provider recovery

The panel remains DeepSeek V3-0324/SiliconFlow FP8, Qwen3 14B and 32B/DeepInfra FP8
with reasoning explicitly disabled, and Mistral Small 3.2 24B/Venice FP8. Each route
is pinned with fallback disabled. Unspecified reasoning for the other models and
served-weight/provider-context uncertainty remain explicit. Configured price tables
are unavailable (`pricing=null`); observed per-request charges are a separate measure.

Transient HTTP 429/5xx, connection/timeouts and retryable empty failed envelopes are
retried until a usable response arrives, with no retry-count ceiling. Frozen policy
starts at two seconds, uses jittered exponential delay capped at 60 seconds, honors
valid server Retry-After, and limits each pinned route to two active requests.
Parallelism is eight overall; Qwen routes share the same host admission limit.
Retries reuse the unchanged request/conversation and never replay an already executed
tool action. Incorrect programs do not receive infrastructure retries or extra attempts.

Malformed native tool calls are rejected without execution. Their raw bytes remain
in the trace, but malformed function arguments are represented as rejected assistant
text plus validation feedback in subsequent requests, preventing the observed
Venice parser failure. No command prefix is extracted or repaired. A permanent
invalid request or incompatible response pauses for repair with transcript and public
workspace evidence, leaving the slot pending rather than a failed solution.

Every dispatch/failure/backoff is durably recorded before waiting. Failed exchange,
queue and backoff time is recorded as infrastructure time and excluded from the
active solver clock; all reported charges and token usage still count as expenditure.
Missing charges stay unknown. Successful reported model labels must match the
requested model for evidence verification. Failed empty retry responses with unavailable
identity remain explicitly unavailable, even when they report billable usage.

The controller monitors the original key-wide spend baseline during active batches,
not only between them. It retains the observed high-water mark across sessions.
Unavailable or decreasing billing readings are retained as unavailable or stale;
transient metadata requests back off and retry. They block the next batch admission
while the current admitted batch finishes. A permanent metadata error pauses new
admissions after that batch closes. A valid USD 10 high-water increase or explicit
user cancellation still stops the owned child. Runtime loss or a permanent model
request blocker remains an explicit pause. The baseline is carried forward from
earlier OpenRouter work, not reset. This is an admission proxy,
not a hard wallet cap or allocated invoice: other consumers, billing lag and in-flight
requests can affect it. Metadata captures numeric usage/time only, never credentials.
Cancellation closes recovering sessions before workers drain; an active synchronous
HTTP request can delay closure. A live child is never falsely reported closed.

Recorded attempts are never rerun. Partial paid conversations are not silently
restarted by `--existing resume`; inspection/repair is required. All paused work,
unknown accounting and interrupted definitions remain evidence. Old completed or
interrupted cohorts retain their original policies and scores.

## Analysis and admission

Before live calls, freeze and register the catalog, exact source/dependencies/runtime,
model/route/mode/recovery settings, compiler policy, metrics and calculation code.
The completed eight-attempt integration control from `domain-cross-control-v1`
uses one plain Rust CS and business family across all four models. Its solver,
compiler-gate and archive path is unchanged in this revision. All eight attempt
archives and the definition were independently verified without audit issues.
Those outcomes remain separate and never replace full-matrix repetitions. New
monitor regressions exercise stale/failed billing reads and admitted-child closure
without paid model calls. Semantic success is not an admission qualification.

Primary observations are saved full-source correctness and normally completed plus
correct, with explicit scheduled/recorded/graded/pending denominators. Keep compile,
execution, protocol, unchanged-source, refusal, truncation, budget and paused
infrastructure outcomes distinct. Partial fixture fractions do not establish feature
implementation. Provider recovery must not manufacture semantic failures.

Report all four axes and every task cell; paired plain/golf and language comparisons
use matched task/model/repetition factors with explicit available-grade and normal
completion denominators. Do not pair unrelated CS and business tasks. Available
subsets can be selected by outcome/environment, so no significance, population,
universal language-ranking or causal domain claim follows. Any 30/30 cell is a
ceiling to disclose, not evidence for silently changing cases after observing scores.

Expenditure includes all request traces, including failed retries and paused work:
reported Decimal charge subtotal, missing charges, token lower bounds and availability,
active implementation duration, infrastructure duration and wall time. The key-wide
counter remains separate. No configured-price zero is presented as actual free usage.
An independent byte/context/accounting audit precedes trusting the final summary.


## Prior interruption and revision boundary

`domain-cross-v1` stopped with 45 recorded results and 1,875 pending slots. Eight
unfinished checkpoints remain pending: seven had dispatched billable requests and
one was waiting for route admission. The key counter moved from USD 1.888365056
to USD 1.885870476; the earlier guard assumed every reading was monotonic and
interrupted its admitted child. The saved records establish the decrement but do
not establish whether it was replica staleness or a billing correction.

The 45 recorded attempt archives passed the independent partial audit. Their
results, partial conversations, unavailable accounting and original policy are
retained as an interrupted cohort. No source or score is regraded, no conversation
is restarted, and no observation is pooled into this fresh 1,920-slot cohort.
Only controller admission/recovery behavior changes; task bytes, solver context,
compiler policy, models, routes, budgets and original spending baseline remain
unchanged. Fresh attempt identities are preregistered before further calls.
