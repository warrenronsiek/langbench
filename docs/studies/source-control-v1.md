# Source contribution and compiler-feedback study

LangBench measures how code environments affect LLM implementation work. Fixed
model configurations act as instruments; the conditions are programming language,
existing source representation, problem domain, and compiler/syntax-check feedback.
The goal is to find conditions that help models produce correct changes under a
limited implementation budget.

The current **6,000-attempt source-control study is complete**: all attempts are
recorded, graded, and archived, with no pending slots or terminal provider or
infrastructure errors. **2,039/6,000 saved sources passed every evaluator case
(33.98%)**; **2,022/6,000 both completed normally and passed (33.70%)**.
The remaining operational statuses are 174 budget exhaustions and nine truncated
responses. A non-normal attempt can leave a correct saved source, which explains
the difference between the two outcomes.

**Interpretation limit: this measured requirement discovery as well as coding.**
All 6,000 initial user messages pointed to `TASK.md` without supplying its rules
inline. In 1,436 attempts that file was never successfully read. Business policy
was available in `README.md`, but 1,006/1,500 business attempts never requested it.
The tables below therefore describe the complete file-tool workflow, including
retrieval choices. They cannot establish intrinsic language or style superiority.

The main findings are:

- On fresh CS tasks, plain source scored **640/1,500**, golfed source **583/1,500**,
  and no implementation **545/1,500**. The matched plain-versus-golfed difference
  was 57 successes, or **3.80 percentage points**.
- Mandatory completion checking scored **1,030/3,000**, versus **1,009/3,000**
  without editing-time compiler or execution feedback: a pooled difference of
  **0.70 percentage points**, with substantial disagreement between paired runs.
- Language ordering varied by model and requirement-acquisition behavior. The
  strongest instrument reached ceiling cells while weaker instruments reached
  floor cells, limiting discrimination among environments.
- Of 389 failed completion checks, **356 had exact feedback in a subsequent
  solver request and a corresponding response from the configured model**.
  Thirty-three had no subsequent request. Haiku's 594 completion checks all passed,
  providing no failed-check repair opportunities for that instrument.

The [complete primary report](../../data/analyses/source-control-v1/report.md),
[observation table](../../data/recorded/), and
[source/feedback addendum](../../data/analyses/source-control-v1/addendum.md)
retain exact denominators, matched IDs, missing measurements, and evidence hashes.
The [prospective protocol](../source-control-v1.md) specifies the study before
inference; subsequent operational amendments and supplemental analyses remain
explicit in its history.

## Source contribution and feedback

Each fresh CS source condition has the same 1,500 model/task/language/feedback/
repetition coordinates. All matched pairs have both grades available.

| Fresh population | Saved source correct / scheduled | Normal completion and correct / scheduled |
| --- | ---: | ---: |
| CS, plain implementation | 640/1,500 | 636/1,500 |
| CS, golfed implementation | 583/1,500 | 581/1,500 |
| CS, no implementation | 545/1,500 | 539/1,500 |
| Business, no implementation | 271/1,500 | 266/1,500 |

| Matched comparison | Pairs | Left correct | Right correct | Left only correct | Right only correct |
| --- | ---: | ---: | ---: | ---: | ---: |
| CS: plain / golfed | 1,500 | 640 | 583 | 155 | 98 |
| CS: plain / no implementation | 1,500 | 640 | 545 | 209 | 114 |
| CS: golfed / no implementation | 1,500 | 583 | 545 | 183 | 145 |
| All: raw / checked | 3,000 | 1,009 | 1,030 | 191 | 212 |
| CS: raw / checked | 2,250 | 874 | 894 | 174 | 194 |
| Business: raw / checked | 750 | 135 | 136 | 17 | 18 |

For normal completion plus correctness, raw scored 1,004/3,000 and checked
1,018/3,000. These are separate conversations matched by design coordinate, not
the same answer graded twice. The differences are descriptive observations from
this fixed population; no statistical significance or universal source ranking
is claimed.

The strongest instrument, Haiku, solved 292/300 CS no-implementation controls,
versus 290/300 plain and 287/300 golfed CS attempts. Its business controls scored
259/300. Detailed public requirements can therefore suffice without the existing
implementation for many of these tasks. This constrains what the study can say
about source readability in broader maintenance work.

## Model and language variation

Each model contributes 1,200 attempts: 900 CS and 300 business. Each language also
contributes 1,200 attempts with that same domain mixture. Scores include file
discovery, requirement acquisition, model/route behavior, and the editing protocol.

| Instrument | Saved source correct / scheduled | Normal completion and correct / scheduled | Raw correct / 600 | Checked correct / 600 |
| --- | ---: | ---: | ---: | ---: |
| DeepSeek V3-0324 | 577/1,200 | 575/1,200 | 282 | 295 |
| Claude Haiku 5.5 | 1,128/1,200 | 1,117/1,200 | 567 | 561 |
| Mistral Small 3.2 24B | 197/1,200 | 196/1,200 | 96 | 101 |
| Qwen3 14B | 1/1,200 | 1/1,200 | 0 | 1 |
| Qwen3 32B | 136/1,200 | 133/1,200 | 64 | 72 |

Requirement acquisition is a major limitation of this agent interaction. In the
Qwen3 14B population, **1,142/1,200 attempts never successfully read `TASK.md`**,
although 1,195 performed a successful source edit. The sole correct solution was
among the 58 TASK readers. The initial user message is only: “Implement the change
in TASK.md. The complete public module is in /work.” Models choose which files to
retrieve; business policy can additionally require `README.md`. The observed
floor includes widespread requirement-acquisition failure in this interaction,
and does not establish general coding ability or intrinsic language difficulty.
Only 1/58 TASK readers succeeded, so successful retrieval alone was also
insufficient; a direct-delivery control is needed to estimate its effect.
Successful chunks alone do not establish complete information delivery or
comprehension. The [saved-trace acquisition review](../../data/analyses/source-control-v1/qwen14-interaction-summary.json)
records the population and replay evidence. Direct delivery of task rules would
be a separately controlled future revision, rather than a silent rerun.

The [all-model acquisition table](../../data/analyses/source-control-v1/acquisition-summary.json)
shows that this concern extends beyond one instrument:

| Instrument | Successful TASK return / 1,200 | Successful business README return / 300 |
| --- | ---: | ---: |
| DeepSeek V3-0324 | 1,190 | 32 |
| Claude Haiku 5.5 | 1,200 | 300 |
| Mistral Small 3.2 24B | 1,161 | 39 |
| Qwen3 14B | 58 | 0 |
| Qwen3 32B | 955 | 123 |

All 2,039 correct sources had a successful TASK return. All successful TASK and
README returns covered their respective immutable files completely in this
dataset; no partial missing-chunk case was found. These are captured tool-return
observations, not independent proof that a later model request consumed the
return or that the model understood it. README exists only on the 1,500 business
attempts, so absent CS READMEs are not counted as a policy-retrieval failure.

| Language | Saved source correct / scheduled | Normal completion and correct / scheduled | Raw correct / 600 | Checked correct / 600 |
| --- | ---: | ---: | ---: | ---: |
| Python | 454/1,200 | 452/1,200 | 225 | 229 |
| JavaScript | 449/1,200 | 442/1,200 | 221 | 228 |
| Java | 404/1,200 | 402/1,200 | 198 | 206 |
| Rust | 404/1,200 | 403/1,200 | 203 | 201 |
| C | 328/1,200 | 323/1,200 | 162 | 166 |

The interaction matters. Each cell below has 240 scheduled attempts:

| Instrument | Python | JavaScript | Rust | C | Java |
| --- | ---: | ---: | ---: | ---: | ---: |
| DeepSeek V3-0324 | 132 | 131 | 109 | 89 | 116 |
| Claude Haiku 5.5 | 231 | 231 | 225 | 215 | 226 |
| Mistral Small 3.2 24B | 49 | 38 | 38 | 10 | 62 |
| Qwen3 14B | 1 | 0 | 0 | 0 | 0 |
| Qwen3 32B | 41 | 49 | 32 | 14 | 0 |

These pooled results describe the authored tasks and fixed instruments. They
combine syntax, representation, ecosystem, training, retrieval and protocol
effects; they do not isolate a language's type-system strength.

## Actual completion-check feedback exposure

Checked attempts must pass an automatic build/syntax check to complete normally.
Some budgets end before a check; some failed checks occur without a remaining
request. Counting configured checked slots or saved failures alone overstates
actual feedback exposure.

| Instrument | Scheduled checked | Attempts checked | Passing / failed checks | Failed feedback in later request and model response | Failed feedback without later request |
| --- | ---: | ---: | ---: | ---: | ---: |
| DeepSeek V3-0324 | 600 | 600 | 597 / 39 | 39 | 0 |
| Claude Haiku 5.5 | 600 | 594 | 594 / 0 | 0 | 0 |
| Mistral Small 3.2 24B | 600 | 589 | 548 / 166 | 149 | 17 |
| Qwen3 14B | 600 | 590 | 577 / 32 | 31 | 1 |
| Qwen3 32B | 600 | 580 | 540 / 152 | 137 | 15 |
| Total | 3,000 | 2,953 | 2,856 / 389 | 356 | 33 |

The 356 response-linked feedback items occurred in 226 distinct attempts.
All 2,856 passing checks bind the final submitted source. The supplemental
[compiler table](../../data/analyses/source-control-v1/compiler-exposure.json)
also groups exposure by language, domain and source condition and preserves each
check's source hash, after-turn position and first matching request/response index.

Linkage requires the exact failed completion-check feedback as a subsequent user
message. Repeated history counts once; quoted assistant/file content does not
count. A matching terminal response is checked separately from a captured request.
Nonempty, unique failed-feedback strings are validated within every attempt;
ambiguous duplicates stop analysis. This is a dataset precondition, not a
guarantee of the original protocol.

Failed completion-check feedback can concern syntax, types, build timeouts or
other build outcomes. Its presence does not establish that the model used it or
that it caused a repair. Python and JavaScript receive syntax checks; C, Rust and
Java receive their authored native builds. A successful check establishes
buildability. Behavioral correctness is measured separately.

## Experimental design

Twenty self-contained families represent ten CS and ten business problems.
Implementers receive a public workspace containing the feature request, policy,
fixed caller, examples and designated solution file. The initial message points
to `TASK.md`; models choose which public files to retrieve.

| New population | Cross product | Attempts |
| --- | --- | ---: |
| Corrected CS rerun | 10 families × 5 languages × 2 source conditions × 5 models × 2 feedback policies × 3 repetitions | 3,000 |
| No-implementation controls | 20 families × 5 languages × 1 source condition × 5 models × 2 feedback policies × 3 repetitions | 3,000 |

The complete fresh population contains **4,500 CS and 1,500 business attempts**.
Fresh source contribution comparisons use matched CS coordinates. An unadjusted
comparison of the two 3,000-attempt populations would mix different domains.

Plain starters use ordinary helpers, named records and domain variables. Golfed
starters shorten names/layout and compress expressions or control flow; business
versions also use indexed records. These are authored transformations, not claims
of globally shortest code. Golfed/plain bundles several representation changes
and is distinct from the older identifier-only short-name treatment.
No-implementation starters retain the entry point and constant placeholder plus
necessary transport headers. They remove parsing, records and algorithmic helpers
while retaining the same public requirements and caller. Models may rewrite the
designated solution file in every condition.

All attempts are offered the same four file operations: `list_files`,
`read_file`, `replace_text` and `write_solution`.
Raw arms withhold all compiler, interpreter and execution feedback during editing.
Checked arms automatically check a completion request and return deterministic
failed-check feedback while budget remains. No semantic test result is returned
to an implementer. After editing, every saved source is graded in a fresh Docker
workspace with the fixed runner and 65 evaluator cases. Correctness requires every
case; no LLM judge is used. Engineering guides, skills, references, private cases
and credentials stay outside solver workspaces.

The instrument budgets are 12 accepted turns, an 8,192-token requested API output
cap, and nominal thresholds of 24,000 reported tokens and 240 active seconds.
Provider waits and infrastructure clocks retain their recorded definitions. These
are not strict wall-clock ceilings: a final response can overrun token/time
thresholds, and an HTTP read-inactivity timeout is not a total-response deadline.
CLI cap availability and reasoning settings are recorded separately in the plans.

| Instrument | Configured model ID | Route / runtime | Reasoning setting |
| --- | --- | --- | --- |
| DeepSeek V3-0324 | `deepseek/deepseek-chat-v3-0324` | OpenRouter, `siliconflow/fp8` | Unspecified |
| Qwen3 14B | `qwen/qwen3-14b` | OpenRouter, `deepinfra/fp8` | `none` |
| Qwen3 32B | `qwen/qwen3-32b` | OpenRouter, `deepinfra/fp8` | `none` |
| Mistral Small 3.2 24B | `mistralai/mistral-small-3.2-24b-instruct` | OpenRouter, `venice/fp8` | Unspecified |
| Claude Haiku 5.5 | `claude-haiku-5-5` | Subscription CLI, Claude Code 2.1.319 | `medium` |

OpenRouter provider fallback is disabled and FP8 routing is pinned. The
[study](../../data/analyses/source-control-v1/study.json),
[release](../../data/analyses/source-control-v1/release.json), and eight plans bind complete
settings, model identities, source/catalog digests and the exact Docker image.
Request/response model labels do not independently attest model weights or private
provider context.

## Public/private separation and historical business comparisons

The follow-up replaced 21 CS grading inputs that duplicated public examples.
All ten CS families received fresh calls under new identities; original
studies and grades remain preserved. Replacement cases retain case IDs,
regression/feature kinds and requirement labels, with independently derived
expected answers. The separation guard rejects overlapping inputs even when
expected outputs differ. All 300 variants passed native reference validation
before inference. Evaluator-only provenance is in the
[corrected catalog](../../catalogs/source-control-v1).

Business cases and public documents/callers are byte-equivalent to the historical
catalogs. Existing-source business comparisons are therefore **secondary
historical comparisons**, rather than fresh reruns of the full business product.
The [matched table](../../data/analyses/source-control-v1/business-secondary.json)
retains 3,000 pairs: 2,040 have matching file interfaces, and 960 old checked
non-Java OpenRouter pairs are shell-confounded.

Among the 1,020 file-interface-matched pairs for each old source condition,
historical plain scored 484/1,020 and historical golfed 303/1,020; the shared new
controls scored 266/1,020. Those differences span separate execution periods.
The same control appears in both comparisons, so these are not 2,040 independent
new controls. The shell-confounded pairs remain visible and are excluded from a
clean source-effect interpretation.

## Costs and operational history

| API instrument | Captured HTTP requests | Known tokens, lower bound | Reported USD subtotal | Requests missing tokens and charges |
| --- | ---: | ---: | ---: | ---: |
| DeepSeek V3-0324 | 6,161 | 6,795,521 | 2.403390500 | 87 |
| Mistral Small 3.2 24B | 6,328 | 7,767,829 | 0.779464225 | 65 |
| Qwen3 14B | 6,319 | 5,489,054 | 0.701930160 | 101 |
| Qwen3 32B | 9,829 | 9,621,987 | 0.920724560 | 2,105 |
| Total | 28,637 | 29,674,391 | 4.805509445 | 2,358 |

These are new-cohort provider-reported charge subtotals, with missing accounting
retained. They are not complete fee totals when request charges are unavailable.
Every attempt has a saved transport trace. These records do not independently
capture provider-internal activity. Haiku has 5,377 captured CLI invocations and
22,181,468 known tokens; its CLI-reported price estimate subtotal is approximately
USD 4.273101. Subscription billed USD is unavailable. CLI estimates are separate
from API charges, and request counts use different transport units.

The original key-wide guard remained **USD 50**. Its final usage delta was
**USD 13.305675111** from the inherited baseline. That guard includes retained
key history and off-matrix activity; it is a different accounting scope from the
new-cohort subtotal. Credit availability and the spending guard are separate.

The retained pilot contributes its original 20 attempts. Host-sleep and funding
interruptions received explicit, sealed continuation amendments: original IDs,
wire prefixes, accepted tools, known usage and remaining budgets were preserved.
Three already-received API responses were consumed once rather than dispatched
again. Original interruption records and superseded preparations remain linked.
Zero final terminal provider/infrastructure errors does not mean zero retries or
protocol anomalies; malformed tool responses can also affect a saved source's
grade without establishing whether the model or provider translation caused them.

The original shared admission pool later drained cleanly. A
[registered scheduling amendment](../../data/analyses/source-control-v1/scheduling-amendment.md)
partitioned the remaining 3,089 IDs into three route queues with two case workers
each, sharing the original guard, session group and per-route request caps.
Within-route case admission remained FIFO; global ordering and queue/infrastructure
timing changed. Timing comparisons must retain these execution epochs. The
[final closure gate](../../data/analyses/source-control-v1/closure-verification.json)
binds all 6,000 terminal slots and the compatible controller/scheduling closures.

## Interpretation limits

This is a population of 20 authored synthetic families. Language translations,
source variants, three repeated conversations and 65 checks per solution are
related observations, not thousands of independent problems. The 200
model/domain/language/source/feedback cells each contain 30 attempts; 13 scored
30/30 and 69 scored 0/30. All 13 ceiling cells belong to Haiku. Floors and ceilings
weaken discrimination among environments.

Public policy and schema remain available even when source is golfed or absent.
The current task design can therefore reward reconstructing a documented program.
It does not require understanding and preserving a large codebase's undocumented
invariants. Retrieval choices and native tool use also contribute to outcomes.
Broader maintenance, independently isolated naming/functional-style effects, and
languages beyond C, Java, JavaScript, Python and Rust need separate studies.

Mandatory checking is a controlled feedback intervention within a language;
cross-language scores still combine multiple environmental differences. Failed
check exposure alone is not a causal estimate of type-system benefit, especially
for an instrument that receives no failed-check feedback.


## Git data and rerunning

The [recorded dataset](../../data/recorded/) preserves structured results and
measurement provenance without the complete implementer programs or conversations.
[Historical puzzle and harness snapshots](../../data/definitions/) retain the
recorded definition revisions. [Published analyses](../../data/analyses/source-control-v1/)
retain the tables and exact pair/exposure measurements discussed above.

Use the [portable rerun guide](../REPRODUCING.md) for a new execution from a clone.
The original frozen release, recovery controllers and machine-pathed receipts
describe historical execution; they are not the fresh-clone entry point. Detailed
solution/transcript archives remain in local/Nexus storage outside Git.
