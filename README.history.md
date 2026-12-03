# LangBench: evaluating code environments for LLM implementation

LangBench asks **which programming languages, representations, and development tools
help an LLM make a correct code change, and at what expenditure?** The experimental
variables are the code environment. Smaller implementing models act as instruments;
we hold their configuration steady within each matched comparison.

The expanded study crosses **model × language × representation × problem domain**:
four non-GPT models, four languages, plain/golfed source, and business/CS problems.
There are ten task families per domain and three repetitions: **1,920 attempts**
over 160 source variants. Business features use domain records and business change
requests; golfed variants compress identifiers, expressions and layout. Golfing
replaces the previous naming treatment rather than adding another naming axis.

| Independent axis | Levels |
| --- | --- |
| Model | DeepSeek V3-0324, Qwen3 14B, Qwen3 32B, Mistral Small 3.2 24B |
| Language | Python, JavaScript, Rust, C |
| Representation | Plain, golfed |
| Problem domain | CS, business |

Every submission must pass a compiler or syntax check on its exact final revision.
Compiler diagnostics can prompt further work; evaluator correctness results remain
hidden. Transient provider requests retry with backoff until usable success;
permanent blockers retain pending work. Request charges and missing accounting are
recorded throughout. A separately frozen eight-attempt control verified the delivery
pipeline; all nine Nexus artifacts passed its independent audit. See the
[current prospective study protocol](docs/domain-cross-v2.md),
[fresh full matrix](experiments/domain-cross-v2/config.toml) and
[control configuration](experiments/domain-cross-control-v1/config.toml).
These cases remain synthetic, and domain populations differ in content and context;
the comparison does not isolate naming or establish a universal language ranking.

The fresh matrix is running with a repaired billing monitor: stale or unavailable
readings back off and block later admissions while admitted work finishes. The
[first expanded cohort](results/domain-cross-v1/reporting/interrupted-v1/report.md)
stopped on a decreasing key-counter reading, retaining 45 recorded attempts and
eight unfinished checkpoints. Seven checkpoints had dispatched requests; one was
waiting for route admission. Its [verified interrupted publication](results/domain-cross-v1/interruption/prepared/verification.json)
preserves all costs and unknown accounting. Those observations and the
[completed control](results/domain-cross-control-v1/completion/verification.json)
remain separate from the fresh full matrix.

**OpenRouter V3 execution is closed: all 960 scheduled attempts are recorded,
with no retries or infrastructure failures. All 960 Nexus attempt archives are
independently verified, with zero unresolved audit findings.** Saved grading reports 259 full source
successes; 239 also completed normally. There are 241 normally completed changed
programs with complete wrong outputs. Every one of the 32 model/language/naming
groups contains at least one such wrong output, and none is a perfect 30/30 cell.
Operational failures alone therefore do not account for every group's non-ceiling.

| Language | Full source successes / scheduled |
| --- | ---: |
| C | 35/240 |
| JavaScript | 77/240 |
| Python | 85/240 |
| Rust | 62/240 |

These are raw descriptive counts with uneven operational outcomes, not a universal
language ranking. The four qualified instruments are DeepSeek V3-0324 on
SiliconFlow FP8 (127/240), Qwen3 14B/32B on DeepInfra FP8 with explicit
`reasoning_effort=none` (31/240 and 66/240), and Mistral Small 3.2 24B on Venice FP8
(35/240). Existing GPT-authored tasks remain development calibration, not held-out
confirmation; ten constructed tasks are the sampling units. Tokens are not equal
compute, and matched available-pair differences have selection-bias caveats.

Known usage is 8,715,900 tokens as a lower bound over 5,574 calls. Reported charges
sum to USD 1.55359215125, with 76 request charges unavailable; the separate
USD 1.797325879 key-wide increase is an unallocated admission proxy, not a cohort
invoice. Terminal statuses include 771 completed, 110 budget exhausted, 76 provider
errors, two truncated and one submission error. V1/V2 remain separately interrupted.

See the [saved results](results/openrouter-language-naming-v3/reporting/final/report.md),
[paired appendix](results/openrouter-language-naming-v3/reporting/final/paired-appendix.md),
[matrix chart (PNG)](results/openrouter-language-naming-v3/reporting/final/results-matrix.png)
and [SVG](results/openrouter-language-naming-v3/reporting/final/results-matrix.svg).
The [study and operational limits](docs/openrouter.md),
[frozen configuration](experiments/openrouter-language-naming-v3/config.toml) and
[prospective protocol](experiments/openrouter-language-naming-v3/PROTOCOL.md)
retain the runtime backup/lease, original-baseline USD 10 admission guard and
network-timeout and between-turn token-admission limitations. The
[closed audit](results/openrouter-language-naming-v3/audit/resolved/primary-evidence-audit.json)
preserves seven failed-response identity findings as explicitly unavailable model
labels; no source, grade or benchmark attempt was rerun to resolve them.
The [Nexus publication verification](results/openrouter-language-naming-v3/completion/verification.json)
confirms exact record readback, downloaded evidence and the completed run lifecycle.

**The historical V14 GPT difficulty screen found separation: Terra passed 2/3 fresh
Python implementations.** The third passed 73/80 hidden feature requests and all
16 baseline checks, but returned complete, mathematically wrong results for seven
feature requests. Both other implementations passed all 96 hidden checks. All
26 tool calls succeeded, with no terminal operational failures. The
[single frozen analysis](results/control-v14-demand-screen/analysis.json) admits
V14 under its [prospective difficulty protocol](docs/control-v14-screen.md).

| Fresh implementation | Feature requests | Baseline checks | Complete semantic output |
| --- | ---: | ---: | --- |
| 7280b9d4042495036de0 | 80/80 | 16/16 | Yes |
| 0db3e720778d4a080392 | 80/80 | 16/16 | Yes |
| 1cecfb879497ee593d7f | 73/80 | 16/16 | Yes |

The seven disagreements fall in HAVING/SELECT and aggregate/empty-input cases.
The failing implementation also solves 42/45 independently designated nontrivial
positive requests; the two successful implementations solve all 45. This supplies
a semantic difficulty witness under the frozen rule, rather than a failure caused
by the tools. The [independent evidence audit](results/control-v14-demand-screen/identity-audit/primary-evidence-audit.json)
found no issues, and all three Nexus attempt archives/132 members were downloaded
and verified exactly. Known implementation usage is **409,460 tokens as a lower
bound**; full usage and allocated subscription USD remain unknown. Implementation
clocks total 164.83 seconds, excluding grading and archival.

This is a three-conversation development screen in Python, with requested
`gpt-6.1-terra` at medium reasoning. Provider-resolved model identity is unavailable.
It supports advancing to a fresh, separately preregistered confirmation; it does
not establish a language ranking or broad benchmark difficulty. These attempts
will remain separate from subsequent comparisons. Earlier ceilings and rejected
construction attempts are retained below.

**V10 is complete and rejected: Terra passed 36/36.** Every language is 9/9,
every task family is 12/12, and all twelve language/task cells are 3/3 on both
required-output and behavioral correctness. There are no substantive or calibrated
difficulty witnesses. The [single frozen analysis](results/control-v10-calibration/analysis.json)
rejects expansion under the [prospective protocol](docs/control-v10.md) and its
[prepublication packaging addendum](results/difficulty-v10-development/PACKAGING_REVISION_V2.md).

| Language | Terra required-output / behavioral | Known implementation tokens, lower bound |
| --- | ---: | ---: |
| C | 9/9 | 1,702,842 |
| JavaScript | 9/9 | 1,240,495 |
| Python | 9/9 | 1,323,409 |
| Rust | 9/9 | 1,887,506 |

All36 conversations completed, were graded once and passed the saved evidence
audit, with zero terminal provider/infrastructure/delivery/refusal/truncation or
exhausted-budget outcomes and no outer retries. All36 stored attempt archives
were downloaded and 6,804 members checked exactly. Twelve geometry submissions
produce valid alternative meshes: raw byte identity is24/36, while both primary
correctness measures are36/36. Calling those twelve raw differences failures
would manufacture discrimination.

The new features were constrained triangulation, linked trace/interpreter
handoffs and fairness-conditioned controller synthesis, implemented on complete
working modules. All12 references passed104 native checks, API/ownership and
legacy preservation checks; C sanitizers passed. The slowest ordinary reference
stream was1.10seconds. Harness validation passed353 unit and20 Docker integration
tests. Known implementation usage is6,154,252 tokens as a lower bound; complete
usage and allocated subscription USD remain unknown. Implementation clocks total
1,427.97seconds, excluding grading and archival.

This revision demonstrated that larger feature additions still did not establish
useful difficulty. It motivated the smaller development screens below, with more
interacting semantic obligations. These ceiling results remain retained evidence;
they are not a language ranking.

V10's separate unblinded Sol review returned24 assessments and12 provider errors
(all linked-trace review calls). It declared no contradictions among the24
returned assessments; this is not an independently verified agreement rate.
All801 protected primary files remained unchanged. Known secondary usage is
5,768,726 tokens as a lower bound; complete usage and USD are unknown. The exact
process exit was unavailable, while all36 final endpoints/traces and the finished
summary were verified. [Secondary archive verification](results/control-v10-calibration/secondary/archive/verification.json)
retains every failure without assigning an unverified cause or changing primary grades.

**V11 is complete and rejected: Terra passed 3/3.** All three new Python
implementations passed every one of the80 hidden feature cases and all21
nontrivial positive cases, with zero terminal operational outcomes. The
[single frozen analysis](results/control-v11-pattern-screen/analysis.json) records
a second clean ceiling. All14 tool calls exited successfully; all three stored
attempt archives and129 members were verified exactly. Known implementation
usage is141,956 tokens as a lower bound; complete usage and allocated USD are
unknown. Implementation time totals83.79seconds. The
[completion verification](results/control-v11-pattern-screen/completion-verification.json)
retains the rejected decision in Nexus.

Its
[prospective protocol](docs/control-v11-screen.md) tests principal unification of
scoped contextual patterns. Pattern unification is a known deterministic fragment
used in typed reasoning systems; the benchmark's explicit contextual presentation
and fixtures are its own construction ([primary background](https://www.cs.cmu.edu/~fp/papers/optunif03.pdf)).
It must retain all solution freedom, handle contextual permutations and support
restrictions, and accept equivalent principal substitutions. It prescribes no
solving algorithm. This remains a hypothesis about difficulty.

All80 hidden and8 public inputs were held before derivation. Fourteen hand proofs,
an independent named-term oracle, a separate native implementation and a smaller
independent one-way principality checker agree on all88 reference cases. Native
runtime is0.147seconds. Forty checker controls,88 missing-output boundaries,
API/framing checks,391 unit and20 Docker integration tests pass. The final
prospective positive map excludes trivial fallback solutions and has21 hidden
eligible cases. Definitions and construction evidence were published and
verified before calls. The prospective3/3 rejection rule was applied unchanged;
these screen attempts will never be pooled into a later comparison.

**V12 is complete and rejected: Terra passed 3/3.** All three implementations
passed all 80 hidden feature requests and all 16 baseline checks. All 20 tool
calls exited successfully; there were no terminal operational failures. The
[single held analysis](results/control-v12-relational-screen/analysis.json) applies
the unchanged ceiling rejection. All three attempt archives/132 members and the
[completion](results/control-v12-relational-screen/completion-verification.json)
were verified exactly in Nexus. Known implementation usage is 271,258 tokens as
a lower bound; full usage/USD remain unknown. Implementation time totals 136.52
seconds.

This version changed the kind of work: extend an existing
relational compiler to lower nested correlated subqueries into a closed flat
algebra. The candidate compiles without database access; a fixed target engine
executes its plan on several databases. Independent SQLite evaluations established
expected bags before calls. NULL, duplicates, lexical scopes, outer
joins and aggregate empty-input behavior create coupled obligations. This is a
difficulty hypothesis that also saturated on the primary instrument.

The [V12 protocol](docs/control-v12-screen.md) specifies 80 hidden feature requests,
16 baseline requests and 8 public examples, spanning 504 database executions.
Inputs and then exact expected bags were held before reading any reference
output. The independently written native compiler matches all 504 results on its
first blind run and passes the actual pristine caller on all 104 requests in
2.32 seconds. Its largest compiled plan has 669 nodes and occupies 18,847 bytes,
well below the public limits. The caller keeps compilation and database execution
in separate processes and preserves later checks after an unsupported query.

The working starter preserves all 16 baseline checks; its missing correlated
feature produces explicit non-results. Twenty-four fixed-runtime/caller controls,
two independently authored sets of 19 hand controls, and the input/scope audit
pass. The original oracle and caller defects, their first failures and corrections
are retained. SQLite's documented [expression](https://www.sqlite.org/lang_expr.html)
and [query semantics](https://www.sqlite.org/lang_select.html) provide the external
oracle basis; scalar-cardinality promises are proved separately rather than relying
on SQLite's first-row choice. These are procedural, shared-workspace authoring
separations, not formal proofs or independent human validation.


**V13 is a separate test-only density diagnostic.** It ran the three fixed V12
programs against 20 new composition recipes expanded into 80 feature requests,
plus 16 retained controls and 8 public checks (520 database results). Inputs and
new truth were held before execution; no new implementing calls were made and
no V12 score changed. The reference passes all 104 in 10.79 seconds. The three
old programs hit plan/resource failures at the 30-second limit, with 33, 36 and
0 non-result/absent output lines. No complete semantic counterexample was found.
This is not a usable semantic difficulty interior. Its
[protocol](results/difficulty-v13-development/DIAGNOSTIC_PROTOCOL.md) and
[closed evidence](results/difficulty-v13-development/diagnostic-execution/HOLD.json)
retain that distinction and verify protected V12 bytes unchanged.

**V14 is complete and admitted at 2/3.** The
[prospective protocol](docs/control-v14-screen.md) extends the complete working
correlated compiler with demanded cardinality errors. It must distinguish an
actually evaluated multirow scalar from one masked by CASE, WHERE, HAVING,
empty aggregate membership or an unobserved EXISTS projection. Ordinary binary
operators are explicitly eager. This is a deterministic source-language demand
contract, rather than a SQL optimizer's discretionary evaluation order.

Its direct source-data oracle and independently written native compiler agree
on all 504 results, including 87 required CARDINALITY results, before model calls.
Thirty root hand controls and 34 separate-author controls pass; the old total
fragment independently matches 128 SQLite checks. The fixed runtime passes 32
Docker controls, the native passes 12, and the full harness passes 472 unit and
20 Docker integration tests. Native full-stream runtime is 4.085 seconds, with
11,088 output bytes. Positive eligibility requires both a correct error and a
nonempty successful bag within one full request vector: 45 hidden cases qualify.
The three fresh implementing attempts and the unchanged admission rule are
reported above. All source, context and accounting checks passed; the single
held analysis has SHA
`76fe629cb4614063caf2f99538adb05837eba5a8b872dc8e1c8c7b12e97e619d`.
Definitions, construction and the first expected answers were held and published
before calls; the final completion preserves the actual admitted decision in
Nexus. Secondary explanations are kept separate and cannot override primary grades.

**V9 is complete and rejected: stronger fixtures did not remove the ceiling.**
All 48 fresh conversations completed, were graded once, and passed the saved-evidence
integrity audit. There were no terminal provider, infrastructure, delivery,
refusal, truncation or exhausted-budget outcomes and no retries.

| Language | Terra exact / behavioral | Luna exact / behavioral |
| --- | ---: | ---: |
| C | 4/6 | 1/6 |
| JavaScript | 6/6 | 0/6 |
| Python | 6/6 | 0/6 |
| Rust | 6/6 | 0/6 |

Terra remains **22/24**, with three perfect language rows; controller synthesis is
still **8/8**. Geometry and trace are each 7/8. Luna remains at a diagnostic floor,
1/24. The [fixed analysis](results/control-v9-calibration/analysis.json) rejects
expansion under the [prospective protocol](docs/control-v9.md). Exact required-output
and behavioral counts are identical; unrestricted compiled IR spelling stays a
separate diagnostic.

The two Terra failures explicitly retain incomplete C functionality: one geometry
implementation returns empty output for nonempty arrangements, and one trace
compiler returns a constant PATH error. Only the latter qualifies as a strict
witness under the frozen classifier. The [source audit](results/control-v9-calibration/source-audit.json)
records that distinction without changing grades. Six Luna controller programs
time out and two Luna Python trace programs raise exceptions; those are generated
program outcomes, separate from tool delivery. Five Luna sources equal their starters.

Known primary usage is **5,755,074 tokens as a lower bound**; complete accounting
and allocated subscription USD are unknown. All [48 attempt archives](results/control-v9-calibration/completion-attempt-archives.json)
were downloaded and 6,624 members checked exactly. Independent source/context/tool/accounting
reviews retain every slot. The harness passed 313 unit and 20 Docker integration
tests; every reference passed all 104 hidden/public checks, with full-stream
runtime at most 3.18 seconds and capture at most 446,417 bytes. C sanitizers passed.

V10 subsequently promoted these complete working modules into its baseline and
added new features. Its completed36/36 ceiling is recorded above. Adding more
fixtures or one more isolated algorithm to a correctly implemented generic module
was insufficient; both revisions remain rejected development calibrations.

**V8 is complete and rejected: Terra passed 22/24, with three perfect language cells.**
[The fixed protocol](docs/control-v8.md) replaced compact repairs with substantial
planar overlay/topology, trace compilation/deoptimization, and finite-memory
controller synthesis. All 48 scheduled conversations were completed, graded once,
and archived. There were no terminal provider, infrastructure, delivery or
exhausted-budget outcomes and no retries. Exact required-output and behavioral
success counts are identical in this cohort.

| Language | Terra | Luna |
| --- | ---: | ---: |
| C | 4/6 | 0/6 |
| JavaScript | 6/6 | 1/6 |
| Python | 6/6 | 0/6 |
| Rust | 6/6 | 0/6 |

Terra remains perfect on geometry (8/8) and controller synthesis (8/8), and passed
6/8 trace tasks. Its two C failures leave compilation as a constant PATH error;
they do not demonstrate subtle defects in completed compilers. The frozen
classifier counts these complete legal-but-false answers as semantic errors;
the [source audit](results/control-v8-calibration/source-audit.json) preserves
that distinction without changing scores. Luna passed 1/24; four generated
controller programs timed out and one failed during execution. These program
outcomes remain separate from instrument failures.

The [fixed analysis](results/control-v8-calibration/analysis.json) retains all
48 slots, all task/language cells, per-case classifications and zero integrity
issues. Known implementation usage is **5,135,814 tokens as a lower bound**;
complete accounting and allocated subscription USD remain unknown. All
[48 attempt archives](results/control-v8-calibration/completion-attempt-archives.json)
were downloaded and checked against 6,624 exact members. The updated harness
passed 311 unit tests and 20 Docker integration tests; all 12 references passed
96/96 hidden checks and every starter preserved 16/16 legacy checks.

The V9 coverage-only revision above keeps these V8 results and artifacts intact.

V8's separate unblinded Sol review completed all 48 assessments, declared no
contradictions, and preserved all 755 protected primary files byte-for-byte.
This is not an independently verified agreement rate. Its known usage is
9,610,431 tokens as a lower bound; complete usage and allocated USD are unknown.
[Secondary archival verification](results/control-v8-calibration/judge-secondary-archive/verification.json)
links the stored exact packets, responses and traces. Primary grades and the
rejected decision remain authoritative.

**V7 semantic repairs are complete and rejected: Terra still passed 48/48.**
Each language remains perfect at 12/12, so one-, two- and three-fault compositions
failed to escape its ceiling. Luna passed 8/48. One Luna C provider request hit the
existing 120-second response deadline and has no grade; that operational failure
also rejects admission. The other four unadmitted slots were started once under
the unchanged definition; the failed conversation was never retried.

| Language | Terra exact / behavioral | Luna exact / behavioral | Luna graded |
| --- | ---: | ---: | ---: |
| C | 12/12 | 2/12 | 11/12 |
| JavaScript | 12/12 | 3/12 | 12/12 |
| Python | 12/12 | 2/12 | 12/12 |
| Rust | 12/12 | 1/12 | 12/12 |

The [fixed analysis](results/control-v7-calibration/analysis.json) retains all 96
scheduled conversations: 95 graded, 56 exact and behavioral successes, 38 normally
executing wrong answers, one generated Rust build failure and one provider failure.
Fifteen wrong answers retain unchanged starters; only 23 changed Luna programs
provide substantive state/effect disagreements. No Terra failure supplies difficulty
evidence. Known implementation tokens total **14,058,257 as a lower bound**;
complete usage and subscription USD allocation remain unknown.

The [fixed protocol](docs/control-v7.md) and all outcomes remain unchanged. All
[eight shell controls](results/shell-controls-v1/completion-verification.json)
passed, and all [96 attempt archives](results/control-v7-calibration/completion-attempt-archives.json)
were downloaded and checked against 25,727 exact members. This is development
calibration on one shared runtime, not a language ranking. The separate Sol review retained 24 valid assessments, 71 provider errors and one
unreviewable primary slot. No failed review was retried. Its generic provider
errors lack upstream detail, and its zero declared contradictions do not establish
an agreement rate. All 1,386 protected primary files stayed byte-identical. V8 must
introduce a substantive reasoning challenge and correct deadline handling before
fresh calls.

**Difficulty development continues: runtime-v6 is rejected.** Terra passed
13/24 scheduled conversations exactly and behaviorally, but JavaScript remains
6/6 and all five graded Python conversations passed. Luna passed0/24. Four Terra
conversations have correctly rejected ambiguous edit submissions and no hidden
grade; those are delivery failures, not semantic-hardness evidence. The
[fixed v6 analysis](results/control-v6-calibration/analysis.json) retains all48slots.
V7 tests compact semantic repairs rather than requiring still larger
feature implementations. Earlier, Terra still passed24/24 in compiler-v5; Luna
passed4/24 exactly and5/24 on execution behavior. The
[completed v5 calibration](results/compiler-v5-calibration/analysis.json)
does not resolve Terra's ceiling, and its larger comparison was rejected.
All 144 source revisions were delivered exactly, with no provider, harness or
submission failures. A source-backed audit identifies one old-compiler compatibility
failure among Luna's outcomes; it is not evidence of algorithmic hardness.
V6 starts from a separately frozen combination of the working interpreter,
compiler and VM and introduces reusable continuations and reentrant entry/exit
callbacks. Its results remain a development calibration. The
[fixed v5 protocol](docs/compiler-v5.md) separates
exact compiler IR from execution behavior and checks every calibration cell.
Every earlier result remains preserved. V4's four families
test polymorphic types, regex capture backtracking, recursive proof provenance and
SSA construction under the [fixed protocol](docs/depth-v4.md).
Pre-call checks passed 161 unit tests and 16 Docker integration tests, all 32
gold/starter variants, 96 public gold checks and 21 normally executing semantic
mutants. An additional 4,560 random AST/CFG comparisons passed against independent
oracles. Full evidence is in [validation](docs/validation.md).

**Challenge v2 calibration is complete: 39/40 fully correct attempts**, with
Terra 20/20 and Luna 19/20. All 120 source revisions were applied exactly, with no
provider, infrastructure, or submission-protocol failures. The preregistered
[difficulty gates](docs/challenge-v2.md) rejected the 480-attempt confirmation;
[the completed analysis](results/challenge-v2-calibration/analysis.json) preserves
that decision. The separate **maintenance-v3 pilot is complete: 25/32 fully correct attempts**
(Terra 16/16; Luna 9/16) across four source-defined maintenance families. Its
[fixed protocol](docs/maintenance-v3.md) permits 192 replication attempts only if
that pilot passes. Terra again reached the ceiling, so those gates withheld all
192 replication attempts for that revision. Later user requests authorized new
difficulty tiers; the earlier rejection and all its observations remain unchanged. Earlier
observations below remain unchanged.

A task begins with working code and a public feature request. Together, the source,
visible interfaces, and request define every required behavior. The first
cohort let an agent read, edit, compile, execute, and test through a Docker-backed
shell. Challenge v2 has the harness apply each complete source submission and return
compiler/public-example feedback. The evaluator keeps references and hidden inputs
private and grades the resulting program independently. A separately configured
stronger model can review a result with complete evaluator context.

The completed first-cohort matrix contains **10 task families × 4 languages × 2 naming
treatments = 80 variants**, with **650 evaluator inputs shared across the variants of
their respective task**. With two smaller implementing models and three independent
attempts per cell, the first full matrix scheduled **480 attempts**. This matrix
tests language and naming. Other paradigms, density, proof assistance, tool ablations,
and additional languages remain follow-up experiments.

**First-cohort fixture evidence:** all **80 gold solutions pass all 65 cases** for their family.
All 80 starters pass all 13 regressions and fail at least one feature case; starter
outputs agree across languages and naming treatments. Independent oracles checked
all 650 language-neutral cases. The original direct-API cohort was frozen and
preregistered; model-access checks returned HTTP 401 and its run command stopped at
**480 planned, 0 recorded, 480 pending**.

The **Codex cohort is complete: 480/480 attempts graded, 441 full successes and 39
correctness failures**. Terra passed 240/240; Luna passed 201/240. No provider or
infrastructure failure interrupted the batch, and no attempt failures were retried.
All **480 separate Sol assessments** returned valid structured assessments with zero
declared contradictions. This is a judge-reported field, not an independently verified
agreement rate or proof of correctness.

Reported token lower bounds are **10,343,329 for implementation** and **4,465,945 for
judging**. Complete token totals and subscription USD allocation remain unknown.
That cohort's harness revision passed **92 unit tests and 5 Docker integration tests**;
the prior API revision's checks remain historical evidence in [validation](docs/validation.md).

## Results from the completed Codex cohort

**The observed failures are failures to apply edits.** An artifact audit found all
39 failed submissions byte-identical to their starters, with valid build, execution,
and output protocol. All 441 changed submissions passed their complete suites.
Some unsuccessful Luna attempts read the task/source and then returned a raw patch
or completion message without writing the solution through the supplied shell.
For example, [workflow attempt 37ccf19d6f91894d47a0](results/language-naming-codex-v1/attempts/37ccf19d6f91894d47a0/result.json)
retained its starter while its [final turn](results/language-naming-codex-v1/attempts/37ccf19d6f91894d47a0/turns.json)
contained patch text.

The cohort therefore materially measures edit application and compliance with this
agent/tool protocol. The failures remain valid outcomes under the declared harness;
they are not dropped, reclassified as infrastructure failures, or retrospectively
rescored by applying text from final messages.

Each table cell contains 30 attempts: ten synthetic task families × three repetitions.
All attempts used the same frozen budgets, runtime, task cases, and managed Codex route.

| Language | Terra descriptive | Terra short | Luna descriptive | Luna short |
|---|---:|---:|---:|---:|
| C | 30/30 | 30/30 | 28/30 | 28/30 |
| JavaScript | 30/30 | 30/30 | 25/30 | 23/30 |
| Python | 30/30 | 30/30 | 19/30 | 23/30 |
| Rust | 30/30 | 30/30 | 28/30 | 27/30 |

These are conditional exploratory observations from ten authored task families, not a
universal language ranking. Terra reached the suite's ceiling in every condition, so
it cannot distinguish these treatments here. Luna's descriptive/short totals are
100/120 and 101/120, with directions varying by language; that does not establish a
general naming advantage. Task-level uncertainty and independent holdouts remain
necessary for broader claims. This finding motivated the source-application controls and challenge-v2 calibration
below before attempting further language comparisons.
See the [final primary report](results/language-naming-codex-v1/report.json)
and [secondary-assessment summary](results/language-naming-codex-v1/assessment-summary.json).

## Challenge v2: submission controls and interacting requirements

The follow-up separates two problems revealed by the first cohort: applying a
proposed edit and implementing the specified semantics. The `source-revision`
interaction supplies the contract, starter, fixed transport adapter, and explicit
public input/output examples as a complete packet. A model returns strict JSON
with one `source` field containing the replacement file. The harness writes those
exact UTF-8 bytes and records their digest. It then builds and runs only the public
examples in Docker and sends that feedback to the next revision. The model has no
shell or other tools in this interaction; no patch interpretation is involved.

Every attempt receives up to three source revisions, including when public examples
already pass, subject to 600 seconds and 180,000 reported tokens. After normal
completion or a budget limit, the last valid source, if available, is hidden-graded
once. Invalid source envelopes,
refusals, truncations, provider failures, and infrastructure failures remain explicit
terminal outcomes; they are not silently converted into semantic failures or retried.
A valid source file that fails compilation is a programming outcome. Subscription
response limits remain provider defaults, and complete usage/USD allocation is unknown.

The new catalog is separate from the immutable first-cohort specimens under `tasks/`:

| Challenge family | Hidden inputs | Main interacting requirements |
|---|---:|---|
| Transaction store | 110 | Nested snapshots, read/write conflicts, savepoints, atomic commit |
| Resource scheduler | 110 | DAG dependencies, two capacities, completion ties, retries, blocked descendants |
| Temporal join | 109 | Per-side watermarks, late admission, retractions, complete ordered pair witnesses |
| Expression language | 110 | Full parsing, unary/comparison precedence, lazy Boolean evaluation, error priority |
| Optimal allocation | 110 | Global reward/cost optimization, capacity/budget limits, lexicographic assignment |
| Interval pipeline | 100 | Composed priority maps, interval splitting, canonical image and source preimage |
| Reservation engine | 100 | Atomic multiasset requests, expiry, idempotent commands, priority scheduling |
| Inherited policy | 100 | Dynamic cyclic inheritance, anchored segment globs, revocation, deny witnesses |
| Causal set | 100 | Out-of-order replicated delivery, observed removal, tombstones, state merge |
| Dependency resolution | 100 | Conditional versions/exclusions, backtracking, active cycles, canonical build order |

Each family has three additional public examples and eight language/naming variants:
Python, JavaScript, Rust, and C, each with descriptive or short lexical naming.
Hidden inputs are shared within a family, so the 1,049 inputs give 8,392 hidden
variant-case checks per reference pass; they are not 1,049 independent software tasks.
The 30 public examples give another 240 reference checks. Naming changes identifiers
while preserving the algorithm, public entry point, quoted text, and transport.

Retained [Group A](catalogs/challenge-v2/author_group_a.py) and
[Group B](catalogs/challenge-v2/author_group_b.py) generators preserve seeds, cases,
contracts, native references/starters, lexical transforms, and expected-result
oracles. Oracle algorithms differ from the references: for example, allocation
uses dynamic programming versus assignment enumeration, expressions use Pratt
parsing versus shunting-yard AST construction, and scheduling uses tick/subset
simulation versus event-driven resource counters. Known-wrong native Python
mutations are Docker-graded against hidden cases. References must pass hidden and
public inputs; starters must pass regressions, miss features, and agree across all
eight variants. These checks are finite evidence, not a proof of complete coverage.
Native fixture checks passed all **80 references** on hidden and public populations,
all **80 starters** on their regressions with feature failures, and **20 executable
Python fault mutations**. These are 8,632 passing reference variant-case checks;
they are fixture QA, separate from implementing-model observations.
The pre-calibration `./scripts/check.sh integration` passed **130 unit tests and
8 Docker integration tests** (165.03 seconds), strict mypy for 47 files, the feature
graph for 51 harness files, Ruff, and whitespace checks. The
[validation record](results/challenge-v2-calibration/validation.json) retains these
counts. The [80-variant verification](results/challenge-v2-calibration/fixture-verification.json)
records 8,392 hidden gold checks and 1,592 starter-regression checks; its
[Nexus receipt](results/challenge-v2-calibration/fixture-verification.nexus.json)
identifies run `langbench-1ddf19945624c2ca0e190384-run`.

The engineering controls reused the old expression/workflow tasks in a separate
copied catalog: two tasks × four languages × two models, descriptive naming, one
repetition. All **16/16 attempts passed**, all used three revisions, and all **48
source applications** matched returned bytes exactly. Every final file equals its
third revision, every starter changed, and there were zero model tool calls,
protocol/refusal/truncation outcomes, provider/infra failures, or retries. The
[control audit](results/source-controls-v2/control-audit.json) and
[completion receipt](results/source-controls-v2/completion-receipt.json) retain this
proof. These controls verify this source path on simple tasks; they do not establish
hard-task discrimination or a language advantage.

The registered calibration completed **40/40 graded attempts**, ten families × two
assigned languages × two models. Each language appeared in five families. All 40
attempts used all three revisions, all 120 applications matched the returned source
bytes, and no provider, infrastructure, protocol, refusal, or truncation outcomes
occurred. **Terra passed 20/20; Luna passed 19/20.** The one failed Luna/Rust
reservation-engine submission omitted the required output-count prefix; its snapshot
payloads otherwise matched all 100 cases. This remains a failed executable grade;
that diagnosis does not change its score or establish deep semantic difficulty.

Admission required at least two successes and two graded semantic failures per model,
and failures in at least four families overall. Those difficulty gates failed:
Terra had zero failures, Luna one, and only one family contained a failure. The
**480-attempt confirmation was not admitted and was not run**. The result is a
near-ceiling calibration under these conditions, not evidence for a general language
ranking. Reported implementation usage has a 1,091,207-token lower bound; complete
usage and allocated subscription USD remain unknown.

Nexus run `langbench-052ff773a7371f4d7c5489c2-run` retains the separate
[frozen plan](results/challenge-v2-calibration/plan.json),
[registration receipt](results/challenge-v2-calibration/_definition/nexus-plan.json),
[final primary report](results/challenge-v2-calibration/report.json),
[admission analysis](results/challenge-v2-calibration/analysis.json), and
[completion receipt](results/challenge-v2-calibration/completion-receipt.json).
Calibration observations are preserved as their own population.

These synthetic contracts and implementations were authored by collaborating LLM
agents from the researcher's requirements, with cross-agent review and deterministic
fixture checks. Shared authorship and a common explicit-flow source renderer can
introduce systematic bias despite algorithmically separate oracles. The small
bounded tasks, supplied parser/transport scaffolds, three public examples, and
non-idiomatic translations constrain what the study measures. The first cohort
motivated this revision; challenge fixtures are reviewed before its implementing
observations. Task and interaction both change between cohorts, so their raw success
rates cannot identify the effect of either change or support a universal language
ranking. See [the fixed protocol](docs/challenge-v2.md) and
[validation evidence](docs/validation.md).

## Maintenance v3: existing behavior defined by public source

The completed predeclared pilot uses a separate catalog under
[catalogs/maintenance-v3](catalogs/maintenance-v3). Its public source and fixed
callers define each service's existing behavior; the change request specifies the
new feature and explicit bounds. This tests a maintenance setting in which a
complete prose specification cannot replace reading the existing implementation.
Every retained obligation is still derivable from public material. Correct wholesale
rewrites remain valid, and source reuse or edit size is never a grading criterion.

| Maintenance family | Existing visible core | Requested extension |
|---|---|---|
| Workspace index | Stable file identities, path/dependency indexes, dirty and rebuild state | Atomic subtree moves preserving identities and propagating cache state |
| Chunked decoder | Incremental framing, escaping, checksums, offsets, recovery and partial buffers | Channel-local fragment assembly, sequence and duplicate handling, reset and overflow |
| Partial refunds | Invoice pricing, rounding, allocation, tenders and receipts | Partial item refunds conserving original charges |
| Incremental sheet | Formula/error semantics, generations, dependency and evaluation caches | Atomic guarded multi-cell patches with rollback |

All four families have Python, JavaScript, Rust and C under descriptive/short lexical
naming, giving 32 variants sharing 428 hidden inputs and 12 separate public examples.
Retained authors, independent oracles, hand-computed witnesses and native mutation
checks accompany the fixtures. Pre-call verification passed all 32 references on
3,424 hidden variant-case checks and all starters on 1,344 legacy-regression checks,
with missing-feature failures and matching baselines. The complete pre-call check
passed 151 unit tests and 12 Docker integration tests (194.13 seconds).
The old catalog bytes and completed grades remain preserved.

The pilot is frozen under Nexus run `langbench-70323f3bac19f14779c248e0-run`:
[frozen plan](results/maintenance-v3-calibration/plan.json),
[registration receipt](results/maintenance-v3-calibration/_definition/nexus-plan.json),
[ready model preflight](results/maintenance-v3-calibration/preflight.json), and
[execution log](results/maintenance-v3-calibration/run.log).
The [fixture verification](results/maintenance-v3-calibration/fixture-verification.json)
and [Nexus receipt](results/maintenance-v3-calibration/fixture-verification.nexus.json)
identify fixture run `langbench-98572e312e34919a15dc9755-run`.
**All 32 primary attempts are complete: 25 successes and seven graded program
failures.** Every attempt used all three revisions; all 96 source applications
matched exactly. There were no provider, infrastructure, source-protocol, refusal
or truncation outcomes, no attempt retries, and no primary regrading. All seven
failed programs compiled, executed, and followed the line-output protocol. They
failed behavior checks in three families, including preserved wire-error recovery,
path-length rejection, generation propagation, and cached spreadsheet values.
These are maintenance-behavior failures; they are not another edit-application
failure cohort.

| Language | Terra descriptive | Luna descriptive |
|---|---:|---:|
| C | 4/4 | 2/4 |
| JavaScript | 4/4 | 3/4 |
| Python | 4/4 | 3/4 |
| Rust | 4/4 | 1/4 |

Each cell is four authored families with one conversation per family, using only
descriptive naming. Luna passed 9/16 and Terra 16/16. Those conditional observations
supply neither a naming comparison nor a general language ranking. Although Luna's
failures span three families, Terra's zero failures violate the gate requiring at
least two program failures for each model. The fixed decision is
**DO-NOT-ADMIT: the 192-attempt replication was not run**. No further primary calls
or successive difficulty-escalation suite is scheduled under this protocol.
See the [complete primary report](results/maintenance-v3-calibration/report.json)
and [admission audit](results/maintenance-v3-calibration/analysis.json).

Primary reported usage has a **1,617,133-token lower bound**; complete token totals
and allocated subscription USD remain unknown. All **32 separate Sol reviews** are
complete with valid structured assessments: zero invalid responses, provider errors,
or declared contradictions. Their reported usage has a **7,490,622-token lower bound**,
separate from implementation usage; complete tokens and subscription USD allocation
remain unknown. The [assessment summary](results/maintenance-v3-calibration/assessment-summary.json)
records these denominators and the unchanged before/after 514-file hash manifest.

Every review received the exact public source/API/caller packet, all hidden inputs
and expected outputs, public examples, reference, submission and unchanged grade.
The [retained caller](results/maintenance-v3-calibration/judge_batch.py),
[configuration](results/maintenance-v3-calibration/judge-config.toml),
[exact caller packets](results/maintenance-v3-calibration/judge-packets),
[normalized results](results/maintenance-v3-calibration/assessments), and
[batch log](results/maintenance-v3-calibration/judge-batch.log) remain separate evidence.
These reviews are **unblinded**: they see the executable grade and implementing-model/
treatment identities. Zero declared contradictions is a judge-reported field, not
an independent agreement validation or proof of correctness. Raw app-server RPC
streams and the complete provider-added context were not retained; normalized turns
and caller packets cannot reconstruct all provider-internal behavior. No review
repaired, retried, rescored, or changed a primary submission. The separate
[secondary archive receipt](results/maintenance-v3-calibration/secondary-receipt.json)
and [download verification](results/maintenance-v3-calibration/secondary-verification.json)
retain all 32 exact packets and assessments in Nexus with their caller/configuration,
audits and primary archive linkage. This is durable artifact capture, not 32 indexed
judge-grade records, and does not change the rejected replication decision.

The fixed **32-attempt pilot** crosses every family and language with Terra/Luna,
using descriptive naming and one independent conversation per cell. It keeps the
same three-revision source protocol, 600-second and 180,000-reported-token budgets,
subscription authentication and provider-default response limits. Admission requires
all 32 observations and exact delivery, no operational/protocol/refusal/truncation
outcomes, at least 29 attempts using all three rounds, at least two successes and two
graded program failures for each model, and failures in at least two distinct
families. Compilation, execution, formatting and behavioral failures are reported
separately. These gates are fixed in the [maintenance protocol](docs/maintenance-v3.md).

The preregistered design reserved a separately frozen **192-attempt exploratory
replication**, conditional on pilot admission: four families × four languages × two naming treatments × two models ×
three conversations. Pilot and replication observations stay separate. Reusing these
four families in fresh conversations supplies no independent problem holdout.
This pilot reached a ceiling for one instrument, so this escalation stops and the
limitation is retained. A new instrument, context/tool ablation, or independent task
population would need a separately justified experiment; no successor suite is
automatically constructed until failures appear. Shared LLM authorship, common native emission, lexical naming,
small synthetic populations, and changed public information limit interpretation.
Raw rates across v1/v2/v3 cannot isolate the cause of a difference or establish an
intrinsic language ranking.


## Algorithmic-depth v4 development calibration

The previous maintenance tasks still permitted straightforward reconstruction of
bounded state machines. Terra's 16 first submissions already passed all public
examples and every subsequent revision returned identical source. The new
[depth-v4 catalog](catalogs/depth-v4) changes algorithmic interactions:

| Family | Required feature |
|---|---|
| Let polymorphism | Fresh schemes, recursive groups, occurs checks, mutable-reference value restriction |
| Prioritized regex | Backtracking capture/history rollback, backreferences, lazy priority and atomic lookahead |
| Datalog provenance | Recursive minimal-support antichains and minimal retraction sets under updates |
| Pruned SSA | Liveness-driven phi placement, canonical renaming, edge witnesses, copy and SCC normalization |

The 32 variants share 572 hidden inputs and 12 public examples, with full canonical
witnesses rather than lossy output summaries. Native references use different data
representations or algorithms from expected-result oracles. Peer review corrected
type-output truncation, an understated capture-work bound, and native Rust bitwise
complement emission before any implementing calls. Additional random AST/CFG checks
are retained as fixture QA, separate from LLM observations.

The first frozen calibration has 32 attempts: four families × four languages × two
models × one conversation, descriptive naming. The same 600-second/180,000-reported-
token/three-revision source protocol and saved Codex login apply. A strict development
filter requires both a success and a delivered-program failure in every model/language
cell, alongside all source-integrity/operational gates. Four observations per cell
are weak evidence: 4/4 does not establish perfect underlying ability, and a failed
filter is not a statistical power result. This is adaptive difficulty development,
not independent confirmation or evidence of an intrinsic language ranking.

See the [frozen plan](results/depth-v4-calibration/plan.json),
[Nexus registration](results/depth-v4-calibration/_definition/nexus-plan.json),
and [prospective analysis](scripts/depth_analysis.py). Earlier cohorts and decisions
remain unchanged. Any further revision retains its own rationale, catalog and plan;
never discard successes or resample until a failure appears.

The v4 pilot completed **32/32 graded attempts: Terra 16/16 and Luna 11/16**.
All 96 source revisions were exact, every attempt used all three rounds, and no
provider, infrastructure, refusal, truncation or source-protocol outcome occurred.
Five delivered programs failed: one C Datalog implementation exceeded the existing
10-second runtime through dense mask-product processing; four others had type
freshening/sharing or SSA quotient defects. The JS type-checker failure additionally
includes three canonical-DAG-only mismatches whose expanded type meaning agrees;
these remain failed exact-output grades and are explicitly separated in the
[failure audit](results/depth-v4-calibration/failure-audit.json).

| Language | Terra successes | Luna successes |
|---|---:|---:|
| C | 4/4 | 1/4 |
| JavaScript | 4/4 | 3/4 |
| Python | 4/4 | 4/4 |
| Rust | 4/4 | 3/4 |

Every Terra language cell and Luna/Python remain perfect. The predefined development
filter rejects a larger v4 comparison. These four-task cells cannot establish a
general language ranking. Primary reported usage has a **1,431,257-token lower bound**;
complete totals and subscription USD allocation remain unknown.

A post-run [scaffold audit](results/depth-v4-calibration/scaffold-audit.json) found
that the monomorphic type-checker starter supplied dormant scheme-instantiation and
nonexpansiveness machinery. It still required real generalization and recursive-group
work, but this future-feature scaffolding reduced the difficulty. Keep its scores and
all other v4 outcomes unchanged. The next development stage isolates legacy-module
authoring from its later change request and requires a multi-pass compiler change.
The [primary Nexus receipt](results/depth-v4-calibration/completion-receipt.json)
preserves this completion and rejection separately from future tasks.

All **32 full-background Sol reviews** completed with schema-valid assessments,
zero invalid/provider/wrapper outcomes, zero outer retries, and zero declared
contradictions. Their known-token lower bound is **4,051,054**, separate from the
primary implementation accounting; complete totals and allocated subscription USD
remain unknown. The [exact caller packets](results/depth-v4-calibration/judge-packets)
include all hidden inputs/answers, public source/API/callers, examples, reference,
submission and unchanged executable grade. The
[context audit](results/depth-v4-calibration/judge-context-audit.json) checked all
32 reviews and confirmed **514 guarded primary files unchanged**. These reviews
are unblinded to grades, expected answers, implementing-model and treatment
identities; declared agreement is secondary interpretation. Raw app-server RPC and
full provider-added context were not retained. The
[summary](results/depth-v4-calibration/assessment-summary.json),
[caller](results/depth-v4-calibration/judge_batch.py),
[configuration](results/depth-v4-calibration/judge-config.toml) and
[batch log](results/depth-v4-calibration/judge-batch.log) preserve the separate
review evidence. The [Nexus archival receipt](results/depth-v4-calibration/secondary-receipt.json)
and [exact download verification](results/depth-v4-calibration/secondary-verification.json)
confirm durable retention of all32 packets and assessments with their provenance.
This is artifact capture without indexed judge-grade records. No review changes
the primary grade or admission decision.

## Compiler v5 development

V5 asks the implementer to turn a working lexical interpreter into a compiler for
a fixed, visible bytecode VM. The legacy module was authored without the future
request, frozen in Nexus, and checked on 57 baseline plus 500 random inputs in four
languages: **2,228 comparisons**. Each editable starter contains those exact legacy
bytes plus an unsupported compiler entry point. The compiler, reference solutions
and evaluator inputs remain private.

| Related feature level | New implementation work |
|---|---|
| `closure-values` | Lexical binding resolution, nested capture propagation, lifted functions, local/environment layouts, control flow, bytecode and exact observable execution |
| `closure-cells` | The same pipeline plus assignment analysis, shared private cells, escaping mutable bindings and mutually recursive closures |

Both preserve the full original interpreter in legacy mode. The first level permits
mutation through references but excludes lexical reassignment and recursive groups
from compiler mode. These are two related levels on **one legacy core**, so their
results cannot establish independent task-family coverage.

The [48-attempt plan](experiments/compiler-v5-calibration/config.toml) uses both
levels, four languages, Terra/Luna and three conversations per cell. The completed
calibration records **28/48 exact successes and 29/48 behavioral successes**:
Terra 24/24 on both, Luna 4/24 exact and 5/24 behavioral. All 144 exact source
applications were retained, with zero provider, harness or submission failures.
The [source-backed failure audit](results/compiler-v5-calibration/failure-audit.md)
distinguishes wrong execution, canonical-IR differences, delivered-code loops and
compile failures, including one unsupported Rust syntax feature in the frozen old
toolchain. The preregistered gates rejected admission. These are two related levels
on one core, not independent task families. Pre-call checks
passed 178 unit tests, 18 Docker integration tests, all 16 fixture variants and nine
normally executing behavioral faults. Exact canonical-IR success and complete execution success are separate
metrics. Neither formatting differences nor rejected IR alone can establish semantic
hardness. Any perfect or all-failing model/language group rejects admission; all
three-conversation feature-level ceilings and floors remain explicit under the
[fixed development gates](docs/compiler-v5.md).

## Runtime control v6 development

V6 asks for multi-shot abortive continuations, shared lexical mutation and fully
reentrant entry/exit callbacks across a working interpreter, compiler and VM.
The module was frozen before its assembly author received this request. Starters
append only unsupported endpoints; evaluator-only source and fixtures stay private.
The [public feature contract](catalogs/runtime-v6/CONTROL_API.md) defines direct
evaluation, compiled execution, direct IR, and compile-once execution with two
different late-input packets. All old behavior remains a regression obligation.

The [prospective protocol](docs/control-v6.md) schedules48 conversations: four
languages, Terra/Luna and six repetitions, with descriptive naming only. Each has
three structured-edit rounds,1200seconds and720000reported tokens. Exact anchor
edits commit atomically and are independently replayed. The explicit updated
toolchain,1MiB output capture and30second program deadline are frozen in the plan;
historical defaults remain unchanged.

The separate [large-module delivery controls](docs/source-edits-controls-v1.md)
passed8/8, with all24source applications exact. The final feature inventory has
300hidden checks and8public examples, independently checked against native gold
in four languages. A pre-call review found and repaired a fixed C runner crash
on valid internal carriage-return whitespace. All8normally executing semantic
mutants have actual result/trace/heap differences. These finite checks establish
an engineering prerequisite; they do not establish task difficulty.

Terra is the primary calibration instrument: each language must show both exact
and behavioral successes and failures, plus a normally completed state/effect
disagreement. Every perfect Luna cell also rejects admission; Luna floors remain
explicit diagnostics. IR-only, fuel-only, metadata/opaque-identity-only differences,
partial output and operational failures cannot establish semantic difficulty.
This is one synthetic feature family; no broad language ranking follows from it.
The48-conversation primary cohort is complete, with13exact and13behavioral
successes among44graded submissions. All136accepted revisions replay exactly;
four revision2answers were rejected atomically because their anchors were not
unique. Independent replay confirms those are invalid model edits, with no
anchor-matching defect found. No failed slot was retried or repaired.

| Language | Terra exact / scheduled | Terra graded | Luna exact / scheduled |
| --- | ---: | ---: | ---: |
| C | 1/6 | 6/6 | 0/6 |
| JavaScript | 6/6 | 6/6 | 0/6 |
| Python | 5/6 | 5/6 | 0/6 |
| Rust | 1/6 | 3/6 | 0/6 |

Behavioral success counts equal exact counts. Two Terra C conversations have
normally completed result/trace/heap disagreements; no other Terra language has
such a witness. Unsupported endpoints and rejected edits cannot substitute for
one. The fixed gates therefore reject expansion: JavaScript still has a ceiling,
Python's graded population is perfect, Rust has substantial delivery confounding,
and Luna has floors in every language. The calculator's difficulty gate flags also
require the complete graded population; their failure does not imply Luna reached
a ceiling. These observations do not establish a language ranking.

Known primary usage is5,937,905tokens as a lower bound. Complete usage and allocated
subscription dollars are unknown. The
[saved analysis](results/control-v6-calibration/analysis.json),
[independent delivery audit](results/control-v6-development/delivery-audit-final.md)
and [exact48-archive verification](results/control-v6-calibration/completion-attempt-archives.json)
retain the evidence. Further task and instrument revisions receive fresh definitions;
this rejected cohort remains unchanged.

The separate full-background Sol review retained all48slots:43valid assessments,
one provider deadline failure and four unreviewable primary delivery failures.
No valid assessment declared a contradiction; this unblinded field is not proof
of independent agreement. All1,448protected primary file hashes matched. Known
secondary usage is13,996,319tokens as a lower bound. Its
[exact archive verification](results/control-v6-calibration/judge-secondary-verification.json)
and [hold](results/control-v6-calibration/judge-secondary-hold.json) preserve the
provider failure without retry or primary regrading. The
[V7 construction draft](docs/control-v7.md) defines the next matched repair ladder;
it has no implementing-model results yet.

## Motivation and research questions

Most coding benchmarks ask how well a model performs on a population of programs.
LangBench turns attention to the programs and their environment: can changing the
language, naming, structure, expression density, or available feedback make the same
requested change more reliable or less expensive?

These factors are related but distinct. Descriptive names add semantic cues and consume
tokens. Compact expressions fit more code into a context window but may hide intermediate
state. Static types and compiler diagnostics may reveal mistakes before execution.
Functional and imperative representations may express the same behavior through
different reasoning steps. None of these observations establishes a winner. The initial
hypotheses are nondirectional: a treatment may help, harm, or have no detectable effect.

The principal questions are:

- Which environments produce more fully correct changes under a fixed attempt budget?
- Within a language, which code representations change reliability or expenditure?
- How much do compiler, type-checker, and execution feedback contribute?
- Which findings recur across smaller implementing models and new task families?

The quantity of interest is conditional on a task population, implementing model,
budget, and tool policy. A language comparison includes syntax, libraries, diagnostics,
model training exposure, and our implementation choices. It does not identify an
intrinsic quality score for a language. Two instrument models help reveal model-specific
effects; they do not eliminate that dependence. The initial instruments are both from
OpenAI, so this batch cannot establish generalization across provider families.
The transport and agent host are also part of the environment: a Codex-hosted cohort
and a direct-API cohort are separate experimental populations.

Related work already studies multilingual coding. [MultiPL-E](https://arxiv.org/abs/2208.08227)
translates unit-test-driven generation problems across languages and examines language
features and frequency. [SWE-PolyBench](https://amazon-science.github.io/SWE-PolyBench/)
uses multilingual repository-change tasks, including fixes, features, and refactors.
LangBench focuses on deliberately matched changes to representation and feedback,
combined with implementation expenditure. This is an experimental direction, not a
claim that language or style effects have never been studied.

## Experimental units and controls

One **attempt** is one independent agent conversation on one task variant with one
configured implementing model. It starts from a fresh public workspace and ends with
a saved submission, an explicit terminal state, and an independent grade when a
submission is available. Attempts share neither conversation history nor modified files.

A **task family** defines observable behavior independently of language. A **variant**
is its starter code and transport adapter in a particular language and naming treatment.
All variants of a family use the same contract and evaluator inputs. A repetition adds
evidence about sampling variability, not another independent software problem.

We specify requirements before representations. The implementer knows all behavior
needed to solve the request, including edge rules and valid input bounds. We withhold
answers and grading inputs rather than scoring undisclosed business rules. The present
pilot provides a complete small module. Bounded excerpts from larger codebases are a
later treatment.

Harness architecture rules govern the harness alone. Specimens under `tasks/` and `catalogs/` are
experimental data and exempt from harness style rules. Implementers do not receive
AGENTS.md, architectural skills, feature annotations, gold solutions, or evaluator cases.

## Completed first-cohort matrix

| Factor | Completed agentic cohort |
|---|---|
| Task families | Cache, configuration, expressions, intervals, inventory, ledger, planner, policy, streaming, workflow |
| Languages | Python, JavaScript, Rust, C |
| Naming | Descriptive internal identifiers; short internal identifiers |
| Structure | Explicit control flow, held steady within each naming pair |
| Context | Public contract and complete small starter module with transport adapter |
| Feedback | Shell inside Docker; installed compiler/interpreter; agent-authored tests |
| Evaluation | Shared external inputs; exact output; regression and feature groups |
| Models | `gpt-6.1-terra` and `gpt-6-luna`, both with `medium` reasoning |
| Replication | 3 conversations per variant/model; seeded shuffle; 4 concurrent attempts |

Each first-cohort family has 65 evaluator inputs: 13 regressions and 52 feature-designated
cases. The 650 inputs are distinct task inputs, not 650 independent tasks and not 650
cases per language. Feature-designated inputs can sometimes pass on the starter;
fixture validation requires every starter to miss at least one requested feature case.

| Family | Existing behavior | Requested change | Obligations exercised |
|---|---|---|---|
| Event ledger | Sum uniquely identified additions | Reversals and duplicate event IDs | Ordered effects, idempotency, ineffective reversals, signed amounts |
| Availability intervals | Compute union length | Subtract exclusion windows | Half-open bounds, overlap, adjacency, duplicates, empty ranges |
| Access policy | Evaluate exact/global scopes | Descendant resource scopes | Segment boundaries, wildcard actions, deny precedence, default deny |
| Layered configuration | Resolve integer overrides | Explicit null and deletion | Layer/entry precedence, missing/null distinctions, restoration |
| Dependency planner | Order constrained dependencies | Stable ordering and cycle detection | Lexicographic ties, duplicate edges, disconnected cycles |
| Streaming aggregation | Accumulate admitted events | Sliding windows and bounded lateness | Watermarks, inclusive admission, query boundaries, signed values |
| Expression evaluator | Evaluate addition/multiplication | Right-associative exponentiation | Precedence, parentheses, zero exponent, exact bounded integers |
| Inventory allocation | Fulfill unique requests | Partial fulfillment and cancellation | Conservation, active IDs, zero allocations, reuse |
| Bounded cache | Apply LRU eviction | Absolute expiry from puts | Expiry boundary, replacement, recency, zero capacity |
| Workflow engine | Track single-attempt jobs | Bounded retry and cancellation | Valid transitions, attempt counts, terminal states |

The naming treatment changes internal identifiers while preserving the public entry
point and algorithm. It is separate from code golf, functional style, richer domain
types, and expression density. Naming pairs and translations require review:
behavioral equivalence alone cannot prove that every incidental difference is controlled.

## Expansion matrix

We expand in stages rather than taking an uncontrolled Cartesian product of every
factor. Each new treatment should answer a declared question with a matched baseline.

| Axis | Planned conditions | Necessary control |
|---|---|---|
| Language | Python, Rust, C, Java, Kotlin, Go, JavaScript, TypeScript, Clojure, Haskell, Bend | Equivalent behavior and cases; pinned runtime; reviewed translation |
| Structure | Explicit iteration/mutation; functional transformations; native idioms | Same obligations; disclose algorithmic changes |
| Naming | Descriptive; short | Same logic, public API, and formatting density |
| Density | Intermediate bindings; compact expressions; deliberate code golf | Declare transformations; keep naming separate |
| Types/contracts | Ordinary interfaces; richer domain constraints | Distinguish supplied information from feedback |
| Tools | Full access; selected compile/diagnostic/execution ablations | Hold remaining capabilities and budgets steady |
| Context | Complete module; bounded excerpt with dependency interfaces | Distinguish equal information from equal token capacity |
| Proof assistance | Supplied checked contract; requested proof construction | Equivalent behavior; explicit proof obligations |

Some combinations are unavailable or unnatural. Record their absence instead of forcing
every language into the same paradigm. Closely matched structures help isolate particular
differences; idiomatic versions test practical language environments with their customary
strengths. Those tracks answer complementary questions and should be reported separately.

The [Bend project's current description](https://github.com/bendlang/bend) includes
proof checking. A Bend experiment must pin the implementation/version and declare the
proof capabilities actually supplied. Selecting the language name does not make a task
formally verified.

All ten first-cohort families are implemented in the four selected languages. Their requirements
and validation status are tracked in the [protocol](docs/protocol.md). Additional
languages and treatment axes need equivalent fixtures and independently checked
evaluator evidence before entering a frozen model batch.

## Oracle construction and primary evaluation

Each family retains its contract, public examples, starters, references, and versioned
evaluator cases. Verification runs every reference and starter through the same external
execution path. Every reference must pass all cases, every starter must preserve
regressions, and every starter must miss some requested feature behavior.

Cases combine authored boundaries with fixed-seed generated inputs. Expected interval
results were constructed using integer-point set difference, policy results using path
segments, and ledger results using accepted additions and reversed identities. These
constructions differ from their reference algorithms; they remain finite authored
evidence. Those case files are fixed artifacts, not runtime-generated tests. The
first catalog's finite coverage remains a limitation; challenge v2 adds retained
native fault mutations and deterministic generation for every new family, without
retroactively changing that cohort's inputs or claims.

Primary full success requires successful build/load and process exit, valid output,
and correct results for **all** regressions and feature cases. A submission need not
resemble the reference patch. Partial case results support diagnosis; a high case pass
fraction is not full task success.

Grading extracts the submitted solution and executes it in a separate disposable
container with evaluator-controlled transport. Modifying the public runner cannot
replace the evaluator's invocation. Provider failures, infrastructure failures, build
failures, crashes, timeouts, malformed output, and wrong answers remain distinguishable.
All generated programs execute inside Docker, including reference verification.

## Secondary expert assessment

A separately configured stronger model sees the contract, reference, submission, and
executable evidence. It has no tools and returns a validated assessment of requirements,
supporting evidence, limitations, and disagreements. Implementer identity and treatment
labels are withheld where possible; language cannot be reliably hidden.

The judge's opinion never rewrites the executable grade. Matching the reference's style
is not a correctness requirement. Sampled assessments and disagreements need manual
audit before judge conclusions support research claims. Judge costs remain separate
from implementation costs.

## Metrics, denominators, and analysis

| Observation | Definition and interpretation |
|---|---|
| Observed success | Fully passing submissions / all recorded attempts, retaining provider and infrastructure failures |
| Graded success | Fully passing submissions / attempts with executable grades; inspect failure composition alongside it |
| Regression/feature results | Per-case evidence retained for coverage and failure diagnosis |
| Tokens | Reported input/output totals, with cache and reasoning subsets preserved |
| Dollar estimate | Direct API: usage × configured dated prices; Codex subscription allocation: unknown |
| Cost per successful task | Includes failed attempts; undefined with zero successes or any unknown cost |
| Implementation time | Attempt duration, interpreted with toolchain and API latency |
| Tool trajectory | Turns, shell commands, feedback, and terminal state retained in artifacts |

Reports show planned, recorded, pending, graded, successful, and distinct-task counts.
Pending attempts do not become observed failures. Complete token/cost totals remain
unknown when any request lacks accounting. Separate known-token and exactly priceable
dollar subtotals include earlier turns even when a later request fails; they are lower
bounds, counted once, alongside unknown-coverage counts. Missing pricing remains
unavailable. Cache and reasoning counts are subsets, not extra tokens to add twice. Estimates are not
provider invoices, and different tokenizers do not measure a common unit of computation.
Codex reports thread-scoped usage counters, which can arrive after tool events. The
adapter retains the latest progress counter; budget/lower-bound accounting uses the
larger of accumulated emitted usage and the largest cumulative counter. It never adds
the counter to that usage. These counts are not assumed identical to direct-API request
accounting. Subscription
access consumes account entitlements even when no API-key request is made. Its dollar
allocation is unknown, not zero, and API price estimates do not describe that billing.

The pilot report is descriptive. Examine each model separately, task-by-task outcomes,
and naming pairs before interpreting aggregates. Uneven partial groups cannot support
a balanced language ranking. Ten authored task families remain an exploratory sample;
repeated conversations do not fix that limitation. Provider failures remain visible
alongside conditional code-generation results.

Later analysis should estimate paired effects within families, model-by-treatment
interactions, and uncertainty at the task-family level. Choose larger sample sizes from
pilot variability and a declared practically meaningful effect. After exploration,
freeze follow-up hypotheses and analysis choices and test new holdout task families.
Multiple comparisons, floor/ceiling effects, and task-author choices need explicit
treatment. Do not select a universal winning language from a small exploratory batch.

## Reproducibility and evidence

Freezing saves the schedule, model settings, budgets, task and harness digests, and
immutable local Docker image ID. Harness evidence includes `src/langbench`, `uv.lock`,
`pyproject.toml`, and `containers/Dockerfile`; the identical inventory is archived.
Mutable documentation, tests, and results do not alter the frozen harness digest.
The scheduling seed does not promise deterministic
provider sampling. Changed inputs require a new plan. Each attempt retains its prompt,
normalized turns, raw request/response trace without authentication headers, tool
results, source, timing, usage, and executable grade.

Existing attempts are never overwritten. Explicit resume skips validated existing
results and preserves recorded failures; interrupted directories require inspection.
An image ID alone is not an image archive: save/export the runtime
for reproduction elsewhere, since rebuilding package-manager layers later can change
bytes. Evidence archives identify the image without including its full contents.

Nexus stores caller-run evidence and explicit metric observations after local artifacts
are saved. It does not pick treatments, execute implementers, determine success, or fill
missing values. Content-addressed archives contain the plan, attempt, transcripts,
catalog, and harness. An archival outage leaves results local; publication retries do
not repeat paid model calls. Judge assessments remain separate from primary grades;
this completed cohort additionally retains their exact JSONs in a durable final archive.

The completed first Codex cohort's frozen artifacts are available locally:

| Evidence | Artifact |
|---|---|
| 480-attempt schedule and exact runtime configuration | [Codex frozen plan](results/language-naming-codex-v1/plan.json) |
| 160 treatment cells and repetition indices | [CSV matrix](results/language-naming-codex-v1/matrix.csv), [JSON matrix](results/language-naming-codex-v1/matrix.json) |
| Exact archive identity and occurrence time | [Nexus registration receipt](results/language-naming-codex-v1/registration/nexus-plan.json) |
| Keyless authentication/model preflight | [Both instruments ready](results/language-naming-codex-v1/preflight.json) |
| All 480 primary outcomes and explicit denominators | [Final primary report](results/language-naming-codex-v1/report.json) |
| All 480 structured secondary assessments | [Assessment summary](results/language-naming-codex-v1/assessment-summary.json) |
| Batch execution and per-attempt Nexus receipts | [Batch log](results/language-naming-codex-v1/batch.log) |
| Durable final outcomes, assessments, and lifecycle | [Completion receipt](results/language-naming-codex-v1/nexus-completion.json) |
| Primary run IDs and exact artifact digests | [Completion manifest](results/language-naming-codex-v1/completion-manifest.json) |
| Complete Nexus index and source audit | [Index verification](results/language-naming-codex-v1/nexus-index-verification.json) |

Preregistered Nexus run `langbench-9501fc0399fd3c6285d2b922-run` retains the Codex definitions.
Its 785,041-byte archive has SHA-256
`9501fc0399fd3c6285d2b922e989e7b03cc5a14d7582bcd0eafd677f3088e67b`;
downloaded bytes matched the local archive exactly. Registration and preflight are
pre-run evidence, not successful implementation observations.
The final report records 480 planned, 480 recorded, and zero pending attempts. Every
attempt has an executable grade and a saved Nexus receipt; complete paginated index
inspection verified all 480 primary run IDs, every saved source hash, and the unchanged
frozen plan.

The original preregistration's `planned` assertion remains immutable. Lifecycle record
`langbench-a01cf8acfcaeaf6bc2eaf2f1-cohort-completed` reports completion; Nexus now derives
a `completed` frontier for that run. The durable completion artifact is
`langbench-a01cf8acfcaeaf6bc2eaf2f1-completion-evidence`: **741,943 bytes**, SHA-256
`a01cf8acfcaeaf6bc2eaf2f14f36462c02667b12b3016cd11087afa21e148e3b`.
Its downloaded bytes matched the local [archive](results/language-naming-codex-v1/completion-evidence.zip)
exactly. The 486 files include all 480 exact assessment JSONs, final reports, plan,
index verification, and a manifest of the primary archive digests. Judges are durable
inside this artifact; they are not 480 separately indexed Nexus grade records.

The original direct-API cohort's artifacts remain available separately:

| Evidence | Artifact |
|---|---|
| Exact configuration and 480-attempt schedule | [Frozen plan](results/language-naming-v1/plan.json) |
| Treatment cells and repetitions | [CSV matrix](results/language-naming-v1/matrix.csv), [JSON matrix](results/language-naming-v1/matrix.json) |
| Successful fixture checks | [80-variant fixture report](results/language-naming-v1/fixture-verification.json) |
| Pre-run archive identity and occurrence time | [Nexus registration receipt](results/language-naming-v1/registration/nexus-plan.json) |
| Read-only model-access failures | [Preflight report](results/language-naming-v1/preflight.json) |
| Explicit experiment denominators | [Archived API report: 480 / 0 / 480](results/language-naming-v1/report.json) |

Nexus planned run `langbench-c53cb7a58441f297189c9c19-run` registers ten task-family
cases and the frozen suite, grader, configured instruments, and metrics. It contains
no implementing-model observations. Its 757,608-byte archive has SHA-256
`c53cb7a58441f297189c9c192bb50c07a13db0d1486973db552c1e84cefd1158`;
downloaded bytes matched the local archive exactly. The pinned runtime image is
`sha256:68a14ed255183884a34c196c2816d2444b21da66117798d72dd9947726479626`.
These artifacts retain the exact prior harness revision. Adding the Codex transport
changes the current harness digest, so the old plan is historical evidence and is
not executable against the changed checkout without restoring its archived inputs.
The Codex route has its own frozen plan, archive, and Nexus registration above.

## Start

Install [uv](https://docs.astral.sh/uv/) and Docker with a running engine, then run from
this checkout:

```sh
uv sync --locked
docker build -t langbench-runtime:pilot containers/
uv run langbench catalog
uv run langbench verify --output results/fixture-verification.json
./scripts/check.sh integration
```

The default catalog is the first-cohort `tasks/` directory. Select challenge v2
explicitly with the global `--tasks` option before every subcommand:

```sh
uv run langbench --tasks catalogs/challenge-v2 catalog
uv run langbench --tasks catalogs/challenge-v2 verify \
  --output results/challenge-v2-fixture-verification.json
```

Maintenance-v3 also requires its explicit catalog. The existing frozen pilot can be
inspected without executing attempts:

```sh
uv run langbench --tasks catalogs/maintenance-v3 catalog
uv run langbench --tasks catalogs/maintenance-v3 matrix \
  results/maintenance-v3-calibration/plan.json --format csv
uv run langbench --tasks catalogs/maintenance-v3 report \
  results/maintenance-v3-calibration/plan.json \
  results/maintenance-v3-calibration/attempts --format json
```

For a separate reproduction, choose an unused output directory. The following uses
`results/maintenance-v3-reproduction`; its `run` command starts 32 fresh model
conversations through saved Codex authentication. It does not admit or execute the
192-attempt replication. Run the gate audit only after the reproduction finishes:

```sh
uv run langbench --tasks catalogs/maintenance-v3 verify \
  --output results/maintenance-v3-reproduction/fixture-verification.json
uv run langbench --tasks catalogs/maintenance-v3 freeze \
  experiments/maintenance-v3-calibration/config.toml \
  --output results/maintenance-v3-reproduction/plan.json
uv run langbench --tasks catalogs/maintenance-v3 register \
  results/maintenance-v3-reproduction/plan.json \
  --output results/maintenance-v3-reproduction/_definition
uv run langbench --tasks catalogs/maintenance-v3 preflight \
  results/maintenance-v3-reproduction/plan.json \
  --output results/maintenance-v3-reproduction/preflight.json
uv run langbench --tasks catalogs/maintenance-v3 run \
  results/maintenance-v3-reproduction/plan.json \
  --output results/maintenance-v3-reproduction/attempts --existing reject
uv run langbench --tasks catalogs/maintenance-v3 report \
  results/maintenance-v3-reproduction/plan.json \
  results/maintenance-v3-reproduction/attempts --format json
uv run python -m scripts.maintenance_analysis \
  results/maintenance-v3-reproduction/plan.json \
  results/maintenance-v3-reproduction/attempts \
  --catalog catalogs/maintenance-v3 \
  --output results/maintenance-v3-reproduction/analysis.json
```

The calculator returns status 0 for admission and 1 when any admission gate fails. Its module invocation is required because it imports the shared source-audit
module. A gate failure remains a result; it does not trigger retries or a new suite.

Use fresh output paths for new evidence; existing results are never overwritten.
Verification executes every gold solution and starter in Docker. A valid fixture has
all gold cases passing, all starter regressions passing, and a missing starter feature.
Fixture checks are separate from implementing-model performance.

## Authentication routes, instruments, and prices

LangBench has two distinct execution routes:

| Route | Authentication | Output bound | Dollar accounting |
|---|---|---|---|
| `responses` / `anthropic` | Explicit provider API key in the parent process | Per-response configured token cap | Dated configured-price estimate, subject to complete accounting |
| `codex` | Existing saved Codex ChatGPT session via local app-server | `max_output_tokens = "provider-default"`; no equivalent app-server cap | Subscription allocation unknown; no API price substitution |

Official OpenAI documentation describes [ChatGPT versus API authentication](https://learn.chatgpt.com/docs/auth),
[saved CLI authentication in non-interactive workflows](https://learn.chatgpt.com/docs/non-interactive-mode),
and the [app-server protocol](https://learn.chatgpt.com/docs/app-server). The existing
sign-in is reused through Codex itself. LangBench does not extract a bearer token or
copy a credential file into a specimen or evidence archive.

The agentic Codex interaction exposes a dynamic shell tool backed by the same disposable Docker
workspace as API attempts. The source-revision interaction exposes no model tools;
its compiler/execution feedback is run by the harness. Native filesystem/shell access, apps, plugins, MCP, skills,
and hooks are suppressed; every new thread and turn requests `environments = []`.
The model-visible capability is disabled with `features.code_mode = false`. The trusted
internal Codex dispatch host (`features.code_mode_host = true`) is required for dynamic
tools; it is
distinct from enabling a model-visible host-execution tool.
Benchmark execution is gated on metadata checks confirming the expected model,
instruction sources, and isolated tool surface. The recorded engineering probes
established connectivity and the dynamic Docker path for the completed first cohort.
The separate source controls above establish exact source application for that route;
the completed challenge calibration failed its difficulty gates. The maintenance
pilot has a separate fixed admission rule.

The runtime is pinned to `codex-cli 0.162.1`, executable SHA-256
`74c6a6d263f40d65f99c27a815275f5b4ed0bcc2baecc396b4cf3255498bdfc0`, with
`serviceTier = "default"`. Successful no-tools proofs are retained for
[Terra](results/codex-compatibility/terra-no-tools.json),
[Luna](results/codex-compatibility/luna-no-tools.json), and
[Sol](results/codex-compatibility/sol-no-tools.json). They report zero instruction-source
paths, zero enabled skills, no active MCP tools, and no workspace roots. Nevertheless,
the trivial requests each reported 4,017 input tokens: Codex adds context beyond the
caller prompt. These are not byte-identical prompts to the HTTP cohort. Earlier failed
dynamic-tool probes are retained as engineering evidence, outside benchmark denominators.
The successful [Docker roundtrip proof](results/codex-compatibility/terra-docker-roundtrip-v4/proof.json)
records one dynamic shell call, a program executed only in Docker, independent output
`42` with exit code 0, and final `DONE`. No native execution or rerouting events were
observed. Its 8,501 reported cumulative tokens are engineering-smoke expenditure,
separate from benchmark attempts.

Codex contributes its own instructions, protocol, and internal retry behavior. Pinning
the local executable does not freeze the remote service or capture its complete prompt.
The harness cannot equate those with raw API messages or claim to disable every internal
retry. Outer turn, cumulative reported-token, wall-time, and Docker-command controls
remain; there is no per-response output-token cap for this route. Keep route-specific
results separate and disclose this difference when comparing efficiency or success.

The original API matrix is configured in
[experiments/language-naming-v1/config.toml](experiments/language-naming-v1/config.toml).
Terra and Luna implement changes independently with `medium` reasoning. The stronger
secondary judge is `gpt-6.1-sol` with `medium` reasoning, configured separately in
[experiments/language-naming-v1/judge.toml](experiments/language-naming-v1/judge.toml).
All 480 session-authenticated Sol assessments completed in the Codex cohort;
their configuration and artifacts are described below. Anthropic is supported by
the adapter; no usable Anthropic
credential is configured for an alternate Haiku instrument in this batch.

Standard text prices below were verified on **2026-10-31** in the official OpenAI
documentation: [Terra](https://developers.openai.com/api/docs/models/gpt-6.1-terra),
[Luna](https://developers.openai.com/api/docs/models/gpt-6-luna), and
[Sol](https://developers.openai.com/api/docs/models/gpt-6.1-sol).

| Instrument | API model ID | Input / 1M | Cached read / 1M | Cache write / 1M | Output / 1M |
|---|---|---:|---:|---:|---:|
| Implementer Terra | `gpt-6.1-terra` | $1.00 | $0.05 | $1.25 | $5.00 |
| Implementer Luna | `gpt-6-luna` | $0.10 | $0.01 | $0.125 | $0.50 |
| Secondary judge Sol | `gpt-6.1-sol` | $2.00 | $0.10 | $2.50 | $10.00 |

This price table applies only to direct API accounting. The cache-write schedule uses
the documented standard 30-minute rate where applicable.
These configured estimates assume standard service and this bounded-context workload;
different retention, service tiers, regions, and provider adjustments can change billing.
The model pages do not separately list dated snapshots for these IDs. We record the
requested identifier and retain the model reported by the provider on actual turns;
we do not claim snapshot immutability or verified account availability.

The older [pilot template](experiments/pilot/config.toml) remains an editable template.
There is no automatic model substitution. Changing an instrument or setting requires
a new frozen plan.

Export `OPENAI_API_KEY` and/or `ANTHROPIC_API_KEY` in the parent shell. Credentials are
never passed into specimen containers. Optional dated pricing belongs in each model's
`pricing` table: `input_per_million`, `cached_input_per_million`,
`cache_write_per_million`, `output_per_million`, and `as_of`. Missing prices remain unknown.

The API files below already exist for the prior batch. The commands illustrate the lifecycle
for a fresh output location; freeze/verification never overwrite existing evidence.

```sh
uv run langbench freeze experiments/language-naming-v1/config.toml \
  --output results/language-naming-v1/plan.json
uv run langbench matrix results/language-naming-v1/plan.json --format csv \
  > results/language-naming-v1/matrix.csv
uv run langbench register results/language-naming-v1/plan.json \
  --output results/language-naming-v1/registration
uv run langbench preflight results/language-naming-v1/plan.json \
  --output results/language-naming-v1/preflight.json
# Paid implementing calls begin only after preflight succeeds.
uv run langbench run results/language-naming-v1/plan.json \
  --output results/language-naming-v1/attempts
uv run langbench report results/language-naming-v1/plan.json \
  results/language-naming-v1/attempts --format json
# Explicit continuation preserves existing results and recorded failures.
uv run langbench run results/language-naming-v1/plan.json \
  --output results/language-naming-v1/attempts --existing resume
```

The configured matrix schedules 480 attempts. Freezing makes no model calls and binds
task bytes, harness bytes, and the local immutable Docker image ID. Changes after
freeze require a new plan. Save/export that image for reproduction elsewhere.

Reported-token budgets stop between responses, so a response's input usage may cross
the threshold. Turn/output/time bounds also apply; there is no hard pre-request dollar
ceiling. Usage and price estimates are retained for failed as well as successful attempts.
Run performs credential preflight and pre-run Nexus registration automatically. Bounded
parallel dispatch stops admitting new work on provider or infrastructure errors; already
active attempts retain their observations. There are no automatic retries of failures.
Explicit resume skips validated existing result IDs; incomplete directories remain
available for inspection and are not silently overwritten.

The session-authenticated cohort uses
[experiments/language-naming-codex-v1/config.toml](experiments/language-naming-codex-v1/config.toml),
with `provider = "codex"` and no API key or API price table. Its plan, registration,
and preflight below already exist. For a fresh cohort, the same lifecycle is:

```sh
codex login status
uv run langbench freeze experiments/language-naming-codex-v1/config.toml \
  --output results/language-naming-codex-v1/plan.json
uv run langbench register results/language-naming-codex-v1/plan.json \
  --output results/language-naming-codex-v1/registration
uv run langbench preflight results/language-naming-codex-v1/plan.json \
  --output results/language-naming-codex-v1/preflight.json
uv run langbench run results/language-naming-codex-v1/plan.json \
  --output results/language-naming-codex-v1/attempts
uv run langbench report results/language-naming-codex-v1/plan.json \
  results/language-naming-codex-v1/attempts --format json
```

The Codex cohort is complete. Its first four attempts were retained as part of the
same frozen schedule, with no task or model tuning before execution continued for
the remaining 476 using `--existing resume`, at most four concurrently. No correctness
failures were retried. Native
Codex authentication and subscription quotas apply; there is no API-key fallback.
If local sign-in is needed, complete `codex login` outside chat. Returning to direct APIs requires valid
API credentials and a new plan matching the current harness. A changed model selection,
budget, task, or harness always requires a new frozen plan.

## Store evidence in Nexus

Nexus stores caller-run results; it does not run the benchmark or select models.
Install the current Nexus release and bind this checkout with `nexus install`.
The model runner saves local artifacts first, then automatically records exact
archives and explicit metrics through `nexus eval`. An outage leaves the local
result and an archival-error file; it never causes another model execution.

```sh
nexus config check
nexus doctor
uv run langbench publish-verification results/fixture-verification.json
# Retry archival only, using an existing attempt directory:
uv run langbench publish results/language-naming-v1/plan.json \
  results/language-naming-v1/attempts/ATTEMPT_ID
nexus eval list --kind run --limit 32
nexus eval get RECORD_ID
nexus tui
```

The machine setup for this project verified Nexus 0.2.0 at revision
`ce53dc58087586a785f2399435a96fcc4320310f`. The bootstrap fixture run is
`langbench-3ffd2959c2cb09ffe76c3481-run`. Its uploaded bytes were downloaded and
compared exactly. Existing agent MCP companions need reconnection to load a newly
installed Nexus binary; a fresh connection was verified to expose `nexus_evals`.
The expanded 80-variant fixture report is stored as
`langbench-08ea3dedb80b40b92f6ebba5-run`; all 2,881,662 uploaded bytes were downloaded
and compared exactly. Its SHA-256 is
`08ea3dedb80b40b92f6ebba56b35e7adf481df095906224a040aa41ff224915a`.

## Add a secondary judge

The completed first cohort's Codex judge used
[experiments/language-naming-codex-v1/judge.toml](experiments/language-naming-codex-v1/judge.toml).
One example Sol assessment is retained at
[13eee7ede1af30d61c34.json](results/language-naming-codex-v1/assessments/13eee7ede1af30d61c34.json).
It reports `assessed` with no disagreement with the executable grade; this is one
secondary interpretation, not an independent proof or a treatment comparison.
All 480 assessments are complete; the [summary](results/language-naming-codex-v1/assessment-summary.json)
records no malformed outputs and zero declared contradictions. The command for a
fresh, unassessed attempt is:

```sh
uv run langbench judge results/language-naming-codex-v1/plan.json \
  results/language-naming-codex-v1/attempts/ATTEMPT_ID \
  experiments/language-naming-codex-v1/judge.toml \
  --output results/language-naming-codex-v1/assessments/ATTEMPT_ID.json
```

The judge sees the contract, reference, submission, and executable evidence. It has no
tools and returns a schema-checked assessment. Its opinion never rewrites a primary
grade. Judge costs and artifacts remain separate. The per-assessment CLI does not
archive automatically; this cohort's final archive explicitly retains all 480 JSONs.
The destination is reserved before calling the judge. Interrupted assessments leave
an inspection sentinel that blocks accidental repeat calls.
Secondary assessment collection is complete without a provider or infrastructure
outage. Existing failures are preserved. Exact assessment JSONs are durable in the
completion artifact above; no primary grade was replaced and no fully indexed Nexus
judge-grading pipeline is claimed.

## Develop

```sh
uv run python scripts/feature_map.py --list
uv run python scripts/feature_map.py --feature execution
./scripts/install-hooks.sh
./scripts/check.sh
```

Read [AGENTS.md](AGENTS.md), the [protocol](docs/protocol.md), and the owning feature
specification before making changes. Ruff explicitly excludes `tasks/`: specimen
formatting is experimental data. Source type checks and harness rules never redefine
which specimen conventions are considered correct.

Tests remove inherited provider credentials, require mocked provider HTTP, and reject
unmocked Nexus CLI calls. Docker integration executes actual specimen programs while
model transport and Nexus publication stay isolated from real accounts. See
[validation evidence](docs/validation.md) for fixture results and rejected test artifacts.

