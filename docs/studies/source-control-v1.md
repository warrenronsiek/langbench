# LangBench: language choice and semantics in LLM code modification

**White paper · 5 December 2026 · retrospective analysis of the completed source-control-v1 study**

## Abstract

Does the programming language in which a system is expressed change the likelihood
that an LLM makes a correct modification? LangBench treats fixed model
configurations as measurement instruments and varies the code environment around
a matched behavioral task. This study records 6,000 implementation attempts across
five languages, five instruments, plain/golfed/no-implementation source conditions,
and editing with or without mandatory compiler or syntax feedback. Twenty authored
families provide ten computer-science (CS) and ten business-domain problems.

Saved-source correctness varies across languages: Python passed 454/1,200 attempts,
JavaScript 449/1,200, Java and Rust 404/1,200 each, and C 328/1,200. Those pooled
rates conceal model-specific differences; Java, for example, outperformed Python
for Mistral but not for DeepSeek. Plain CS source performed better in aggregate
than golfed or absent implementations. Mandatory completion checking produced a
small pooled difference. The analysis below reports matched effect sizes,
task-family uncertainty and explicitly retrospective significance tests. Python/C
and JavaScript/C remain detectable under the disclosed nineteen-test adjustment;
that is a bounded finding about these environments, not a general language ranking.

These observations concern **authored language environments**, not an isolated
causal effect of language semantics. Ports jointly change syntax, representations,
libraries and compiler/runtime behavior. The strongest instrument saturates part
of the CS suite, while weaker instruments hit floors that include requirement
retrieval failures. Initial public workspaces are only a few kilobytes; there is
no repository-scale or sequential-maintenance treatment. The results consequently
do not establish a universal best language, the irrelevance of source structure,
or transfer to larger or more capable models. Monetary accounting is an appendix,
not the objective or the basis for ranking environments.

## 1. Motivation and research questions

The engineering question is whether a developer can improve the reliability of
model-produced changes by choosing a language, encoding invariants differently,
or supplying compiler feedback. It is not which model wins a leaderboard or which
provider is cheapest. Model configurations are fixed within comparisons so the
code environment can be examined.

A language can communicate a domain through names and records, constrain legal
programs through types and ownership, and expose mistakes through its checker.
It can also require unfamiliar syntax, verbose plumbing or difficult library
idioms. These mechanisms may interact with model training and task complexity.
Neither concise syntax nor a stronger checker is assumed to win in advance.

The completed study addresses three questions:

1. **Language choice:** do equivalent task requests in the five authored language
   environments produce different correctness rates under the same model and
   interaction policy?
2. **Source representation:** does an ordinary implementation help more than a
   golfed implementation or a transport scaffold without an implementation?
3. **Feedback:** within a language, does mandatory completion checking improve
   saved-source correctness relative to editing without execution feedback?

A stronger question—**which semantic properties cause the differences?**—requires
more focused interventions than this study provides. The distinction is central
to interpreting its findings:

| Comparison | What changes | What it can inform | What it does not isolate |
| --- | --- | --- | --- |
| Language A / language B | Authored language, port, representations, libraries, compiler/runtime and tokenization | Reliability of choosing that complete environment for these tasks and instruments | Types, ownership, evaluation strategy or another semantic feature by itself |
| Plain / golfed | Names, layout, expressions/control flow and sometimes record representation | Effect of the authored representation bundle | Naming alone, code length alone, or functional versus imperative style |
| Existing / no implementation | Algorithmic helpers and domain structure in the starter | Contribution of existing source when public rules remain available | Undocumented invariants in a mature codebase |
| Raw / checked within a language | Mandatory build/syntax feedback and completion gate under the original budget | Effect of this checking policy | Presence of a type system or the isolated value of type-error messages |

Python, JavaScript, Rust, C and Java are the languages actually measured. Other
languages, formal proof systems, and independent functional/imperative-style
contrasts were motivations for a broader program, not completed factors in this
experiment.

## 2. Design and outcome definition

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

The primary outcome is **saved-source correctness**: every private evaluator case
passes for the last saved program, regardless of whether the conversation completed
normally. **Normal completion and correctness** is a separate outcome. Passing
syntax or compilation alone is never counted as behavioral correctness. The 65
cases within a task are assertions about one solution, not 65 independent attempts.

All 6,000 scheduled slots were recorded and graded: 2,039 saved sources were correct
(33.98%); 2,022 also completed normally (33.70%). Operational status was 5,817
normal completions, 174 budget exhaustions and nine truncated responses. No final
slot was left pending or labeled as a terminal provider/infrastructure error.
Transient failures and recovery still occurred; they are retained rather than
turned into wrong-answer judgments or omitted from accounting.

The public [primary report](../../data/analyses/source-control-v1/report.md),
[compact observations](../../data/recorded/) and
[prospective protocol](../source-control-v1.md) retain the original evidence.
The statistical analysis introduced in this white-paper revision is **post hoc**;
it was not part of the prospective inferential plan. It does not replace original
observations, grades, or reports.

## 3. Language choice: the observed outcome differences

Each language has 1,200 attempts: 900 CS and 300 business, using the same fixed
five-model panel. Each model × language cell has 240 attempts. The 75% CS / 25%
business mixture is a design weight, not a sample of software-industry prevalence.

| Language | Saved source correct / 1,200 | Rate | Normal completion and correct / 1,200 | Raw correct / 600 | Checked correct / 600 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Python | 454 | 37.83% | 452 | 225 | 229 |
| JavaScript | 449 | 37.42% | 442 | 221 | 228 |
| Java | 404 | 33.67% | 402 | 198 | 206 |
| Rust | 404 | 33.67% | 403 | 203 | 201 |
| C | 328 | 27.33% | 323 | 162 | 166 |

The largest pooled gap is Python versus C: 126 additional correct saved programs,
or 10.50 percentage points. Python versus Rust is 4.17 points. Equal totals for
Java and Rust do not imply that they solved the same coordinates or behaved alike.

### Model-specific language outcomes

| Fixed instrument | Python / 240 | JavaScript / 240 | Rust / 240 | C / 240 | Java / 240 |
| --- | ---: | ---: | ---: | ---: | ---: |
| DeepSeek V3-0324 | 132 | 131 | 109 | 89 | 116 |
| Claude Haiku 5.5 | 231 | 231 | 225 | 215 | 226 |
| Mistral Small 3.2 24B | 49 | 38 | 38 | 10 | 62 |
| Qwen3 14B | 1 | 0 | 0 | 0 | 0 |
| Qwen3 32B | 41 | 49 | 32 | 14 | 0 |

Java exceeds Python for Mistral (62 versus 49), whereas Python exceeds Java for
DeepSeek (132 versus 116). Qwen3 32B's Java floor contrasts with 49 JavaScript
successes. Thus the pooled language ordering is a summary for these particular
instrument weights; it is not a recommendation that transfers unchanged to another
model. These descriptive reversals are not, on their own, a formal interaction test.

### Matched language comparisons and uncertainty

For every pair of languages, slots are matched on task, model, source condition,
feedback policy and repetition. Each comparison has 1,200 pairs. Conversations
are separate fresh executions matched by design coordinate, not the same generated
answer translated or graded twice. Let `Y(A,c)` be saved-source correctness (0/1)
for language A at coordinate c. The reported difference is
`100 × sum_c[Y(A,c) − Y(B,c)] / 1,200` percentage points.

The resampling unit is the **whole authored task family**, retaining its models,
ports, representations and repetitions together. There are ten CS families with
90 pairs each and ten business families with 30 pairs each per language contrast.
A stratified family bootstrap resamples ten families within each domain, retaining
the 75/25 CS/business mixture. It uses 20,000 draws, seed `20261205`, and linear
percentiles at 2.5% and 97.5%. Source comparisons use the ten CS families only.
Models are fixed: these intervals do not account for sampling other model families
or future model revisions. Dependence and few-cluster limitations motivate this
choice; ordinary independent-attempt errors can overstate precision
([Cameron and Miller, 2015](https://cameron.econ.ucdavis.edu/research/Cameron_Miller_JHR_2015_February.pdf)).

For a separate test, sum paired correctness differences within family t to obtain
`D(t)`. Enumerate all `2^G` family sign patterns and compute the fraction with
`abs(sum_t sign(t) × D(t)) >= abs(sum_t D(t))`. This is a two-sided exact sign-flip
calculation **conditional on independent, sign-symmetric family differences under
the null**, not a randomized-assignment causal test. Those assumptions are not
established by the data or by a large attempt count. Related sign-invariance
conditions are discussed by [Winkler et al. (2014)](https://pmc.ncbi.nlm.nih.gov/articles/PMC4010955/).

We report all ten language contrasts and apply [Holm's procedure](https://www.jstor.org/stable/4615733)
within that declared post-hoc comparison family. Four source/pooled-feedback
contrasts and five within-language feedback contrasts form separately disclosed
secondary families. An additional Holm correction across **all nineteen** reported
contrasts is a sensitivity check. Separate-family adjustment does not control
error across every result in the paper or the historical development process.

The intervals below are **pointwise percentile-bootstrap intervals**, not
simultaneous confidence intervals and not inversions of the sign-flip test. They
can exclude zero while a sign-flip test or multiple-comparison adjustment does
not reject its null. Such disagreement is a reason for caution with few families,
not a reason to select the more favorable method. A result above `p = 0.05` does
not show equivalence; no equivalence margin was prospectively specified.

| Comparison (left minus right) | Difference (pp) | Pointwise 95% family-bootstrap interval (pp) | Family sign-flip p | Holm p (10 language contrasts) | Holm p (all 19) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Python / JavaScript | +0.42 | [-2.42, +3.25] | 0.818665 | 1 | 1 |
| Python / Rust | +4.17 | [+0.83, +7.50] | 0.0517578 | 0.310547 | 0.724609 |
| Python / C | +10.50 | [+6.83, +14.25] | 0.00158691 | 0.0142822 | 0.0285645 |
| Python / Java | +4.17 | [+0.08, +8.58] | 0.102112 | 0.510559 | 1 |
| JavaScript / Rust | +3.75 | [+0.08, +7.67] | 0.106689 | 0.510559 | 1 |
| JavaScript / C | +10.08 | [+6.00, +14.25] | 0.00125122 | 0.0125122 | 0.0237732 |
| JavaScript / Java | +3.75 | [-0.42, +8.50] | 0.170044 | 0.510559 | 1 |
| Rust / C | +6.33 | [+3.08, +10.42] | 0.00561523 | 0.0449219 | 0.0898438 |
| Rust / Java | +0.00 | [-3.92, +4.17] | 1 | 1 | 1 |
| C / Java | -6.33 | [-9.17, -2.83] | 0.0112305 | 0.0786133 | 0.168457 |

For comparison, an exact pair-level McNemar calculation that ignores family
clustering gives Python/Rust `p ≈ 0.000379`; the family sign-flip value is
`0.051758`, and its ten-language Holm value is `0.310547`. Treating repeated
conversations as independent tasks would therefore materially change the inference.
Those pair-independence sensitivities remain in the generated tables, not as the
paper's primary significance claims.

At the conventional 0.05 threshold, Python/C, JavaScript/C and Rust/C survive
Holm adjustment within the ten-language family. With all nineteen reported tests
adjusted together, only Python/C (`p = 0.0285645`) and JavaScript/C
(`p = 0.0237732`) remain below that threshold; Rust/C rises to `0.0898438`.
Thus even the list of detectable differences depends on the disclosed comparison
family. These are conditional, exploratory tests of environment bundles, not proof
of a semantic mechanism or of transfer beyond the sampled families.

## 4. Source representation and the contribution of existing code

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
the same answer graded twice. The original report described these fixed-population differences without
a significance claim. This revision adds explicitly retrospective family-level
sensitivity analyses; it does not retroactively preregister them.

The strongest instrument, Haiku, solved 292/300 CS no-implementation controls,
versus 290/300 plain and 287/300 golfed CS attempts. Its business controls scored
259/300. Detailed public requirements can therefore suffice without the existing
implementation for many of these tasks. This constrains what the study can say
about source readability in broader maintenance work.

The secondary contrasts use matched coordinates and the same whole-family
approach: ten families for source comparisons and twenty for pooled feedback.
Intervals are pointwise and the four Holm-adjusted tests form a separate,
retrospectively declared family.

| Comparison (left minus right) | Difference (pp) | Pointwise 95% family-bootstrap interval (pp) | Family sign-flip p | Holm p (4 secondary contrasts) | Holm p (all 19) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Plain / Golfed | +3.80 | [+1.93, +5.80] | 0.00390625 | 0.015625 | 0.0664062 |
| Plain / No implementation | +6.33 | [+0.60, +11.80] | 0.0742188 | 0.222656 | 0.964844 |
| Golfed / No implementation | +2.53 | [-2.07, +7.13] | 0.347656 | 0.694397 | 1 |
| Checked / Raw | +0.70 | [-0.60, +1.97] | 0.347198 | 0.694397 | 1 |

Plain/golfed has a positive observed difference, but any inference must retain the
bundled nature of that intervention. Plain/no-implementation illustrates method
sensitivity: its percentile interval excludes zero while the family sign-flip
`p ≈ 0.0742` does not reject even before multiple-comparison correction. Plain/golfed survives the four-comparison correction but rises to `p = 0.0664062`
when all nineteen tests are adjusted. The pooled
checking contrast remains unresolved and cannot support a claim that checking has
no value. The cross-all-nineteen sensitivity further limits which differences can
be described as statistically detectable.

No-implementation success is evidence that public rules and the retained caller
can be sufficient for reconstruction. It is not evidence that existing code has
no information value in general. Golfed source also retains complete public rules;
a model can avoid interpreting the starter by writing a replacement.

## 5. Compiler feedback and the unresolved semantics question

Within-language comparison holds the authored language fixed while changing the
checking policy. It is therefore more informative about feedback than comparing
raw Python directly with checked Rust. It still changes both the information
available after a completion request and the gate for declaring normal completion.

| Language | Raw correct / 600 | Checked correct / 600 | Checked minus raw (pp) | Pointwise 95% family-bootstrap interval (pp) | Holm p (5 feedback contrasts) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Python | 225 | 229 | +0.67 | [-2.84, +4.33] | 1.00 |
| JavaScript | 221 | 228 | +1.17 | [-1.17, +3.83] | 1.00 |
| Rust | 203 | 201 | -0.33 | [-2.67, +2.00] | 1.00 |
| C | 162 | 166 | +0.67 | [-2.50, +3.67] | 1.00 |
| Java | 198 | 206 | +1.33 | [-1.67, +4.33] | 1.00 |

These small descriptive differences do not identify an ordering of type-system
benefits. Raw Rust still exposes Rust's types and ownership structure during code
generation, and still compiles for private final grading. Checked Rust can report
syntax and other build errors as well as typing errors. Python and JavaScript
receive syntax checks, not a Python annotation/type-checker treatment or TypeScript.
Pooling C, Java and Rust as one uniform "strong type system" treatment would also
collapse substantially different mechanisms.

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

A small pooled checking effect is compatible with several mechanisms: already
buildable code, semantic mistakes outside what the checker proves, failed feedback
arriving too late, or a model failing to repair a diagnosed error. This experiment
does not distinguish those explanations causally. In particular, Haiku's zero
failed checks mean this instrument supplies no observation of repairing a failed
completion check; its high success cannot establish that diagnostics were useful
or useless on harder programs.

## 6. Requirement acquisition is part of the measured environment

All initial messages referred to `TASK.md` rather than supplying its rules inline:
“Implement the change in TASK.md. The complete public module is in /work.” Models
chose which files to retrieve. Business policies were additionally available in
`README.md`. Of the 6,000 attempts, 1,436 never successfully read TASK; 1,006 of
1,500 business attempts never requested their policy README.

| Instrument | Successful TASK return / 1,200 | Successful business README return / 300 | Correct saved source / 1,200 |
| --- | ---: | ---: | ---: |
| DeepSeek V3-0324 | 1,190 | 32 | 577 |
| Claude Haiku 5.5 | 1,200 | 300 | 1,128 |
| Mistral Small 3.2 24B | 1,161 | 39 | 197 |
| Qwen3 14B | 58 | 0 | 1 |
| Qwen3 32B | 955 | 123 | 136 |

All 2,039 correct sources had a successful TASK return. Successful TASK/README
returns covered their complete respective files in the captured evidence; no
partial missing-chunk case was found. A successful tool return nevertheless does
not independently prove that the model consumed or understood it.

Qwen3 14B successfully edited source in 1,195 attempts but retrieved TASK in only
58; only one of those 58 succeeded. The observed floor therefore includes both
requirement-acquisition and implementation failure. Removing all non-readers and
calling the remainder "coding ability" would condition on behavior affected by
the instrument/protocol. Such a subset can diagnose the workflow, but cannot
repair causal identification or replace the scheduled denominator.

The [acquisition summary](../../data/analyses/source-control-v1/acquisition-summary.json)
and [Qwen interaction review](../../data/analyses/source-control-v1/qwen14-interaction-summary.json)
retain exact identities and audit evidence. A direct-delivery control, using the
same requirements inline, is needed to distinguish retrieval/interface effects
from language implementation effects.

## 7. Validity, shortcomings and generalization

### 7.1 Ceiling and floor effects: a mismatch between instruments and tasks

Across the 200 model/domain/language/source/feedback cells of 30 attempts each,
13 scored 30/30 and 69 scored 0/30. All 13 ceiling cells belong to Haiku, all in
CS: five plain, four golfed and four no-implementation. That is 13 of Haiku's
40 cells. Its CS no-implementation score is 292/300, compared with 290/300 plain
and 287/300 golfed. Its business no-implementation score is 259/300; no complete
business cell reaches 30/30.

This is the precise sense in which the strongest instrument was **too capable
for part of this task suite to discriminate environments well**. There is little
headroom for a language or readable starter to help when an instrument already
reconstructs the program reliably. The opposite problem occurs at a floor: a
model that does not acquire the rules cannot meaningfully distinguish subtle
semantic affordances. The 69 floor cells include eight DeepSeek, ten Mistral,
39 Qwen3 14B and twelve Qwen3 32B cells.

The panel is therefore not uniformly "too smart," and reducing model capability
alone is not a sufficient fix. Useful measurement needs models that can operate
the protocol and tasks difficult enough to avoid ceiling, yet feasible enough to
avoid floor. Selecting tasks for that range is calibration; confirmatory results
must then use a separate held evaluation set.

### 7.2 Tiny modules and limited context pressure

The 200 distinct variants actually used in the fresh study contain only three to
five initial public files and **1,135–4,137 UTF-8 bytes** in total, including the
materialized task instructions and public examples. This is the initial workspace,
not a measurement of actual context-window occupancy, token counts, hidden provider
instructions, tool schemas or the growing conversation.

| Fresh condition | Distinct variants | Initial editable source | Initial public workspace |
| --- | ---: | --- | ---: |
| Plain CS | 50 | 261–2,067 bytes; 8–57 lines | 1,517–4,137 bytes |
| Golfed CS | 50 | 125–841 bytes; 1–16 lines | 1,281–2,798 bytes |
| No implementation | 100 | 42–103 bytes; 2–7 lines | 1,135–3,909 bytes |

The [separate materialization audit](../../data/analyses/whitepaper-context-v1/audit.json)
uses `Catalog.materialize`, sums regular public-file sizes (including TASK and
public examples), and counts source lines with `splitlines()`. Its
[reproduction command](context-audit.md) records the selected variants and input
digests without executing generated programs. The statistical calculator does not
produce this catalog-size audit.

These are small, self-contained puzzles. The experiment has no large-context or
context-pressure arm and does not establish how results change when relevant code
cannot all be supplied together. A language's explicit structure might become
more helpful as context grows, or a stronger model might compensate for its
absence. Both are plausible; neither is established here.

### 7.3 Bounded sequences are not sequential software maintenance

Some tasks execute bounded sequences, such as cache events or workflow operations.
Each evaluator input starts from fresh state. There is no sequence of dependent
repository changes in which one accepted implementation becomes the next task's
starting point. There are no large dependency graphs, distributed lifecycle
constraints, schema migrations, cross-service compatibility obligations or months
of undocumented invariants to preserve.

Replacing a few-kilobyte solution file is consequently different from understanding
why a large system behaves as it does. No-implementation success on these puzzles
must not be used to claim that clear names, domain types or existing source cease
to matter in maintenance. A multi-step benchmark should measure accumulated
regressions and invariant preservation, not only a final isolated function.

### 7.4 Model scale and capability do not extrapolate automatically

Five fixed instruments do not span model architectures, training distributions,
reasoning policies or capability levels. Parameter counts are not a common
capability scale, and Haiku's weights/size are not independently attested here.
The experiment does not test progressively larger versions of one model while
holding all other choices fixed. Scores on the weaker open-model configurations
therefore need not predict the behavior of larger or more capable models.

Likewise, this strongest instrument's near-ceiling CS result does not establish
how a different frontier model would react to types, golfing or feedback on harder
work. A small or statistically unresolved effect here cannot establish an absence
of effect elsewhere. Effects can grow, shrink or reverse with model, task and
context regime.

### 7.5 The language treatment bundles many properties

The same behavioral contract and 65-case oracle do not prove that ports are
universally equivalent, equally idiomatic, equally natural for the task, or equally
familiar from training. Syntax, data modeling, standard libraries, numerical and
string behavior, error handling, memory management and build behavior vary together.
There is no factorial manipulation of individual semantic features.

A statistically detectable language contrast would support a difference between
these environment bundles under the stated assumptions. It would not identify
which semantic property explains it. The same applies to the bundled golfed
transformations: their differences are not a clean estimate of identifier naming,
functional programming or concision alone.

### 7.6 Few authored families, adaptive development and possible contamination

There are twenty families, not 6,000 independent software systems. Related ports,
models, source variants, feedback arms and three repetitions share tasks and
harness decisions. Family clustering addresses some of that dependence, not all
possible common authoring, oracle or provider effects. The families are a
convenience sample, not a random sample of industrial software.

Earlier calibration prompted harder tasks and changed instruments after ceilings
were observed. The authoring manifests describe model-generated synthetic tasks
and do not claim held-out status. Using models outside the authoring model family
reduces one obvious shared-family concern, but does not establish independent
problem authorship or absence of common training examples and familiar templates.
No training-set decontamination proof or independent human-port audit is available.
Independent oracle algorithms and public/private separation reduce specific risks;
they do not establish novelty or eliminate every form of answer leakage.

The new significance analysis was chosen after the observed study. Its declared
multiple-comparison correction does not account for every possible historical
analysis path or task-selection decision. The results are exploratory evidence,
not a preregistered confirmatory test of a universal language preference.

### 7.7 Incomplete fresh domain cross product and historical interface changes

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

### 7.8 Finite grading and operational boundaries

Passing all hidden cases is operational correctness under this oracle, not a
formal proof, a security review or evidence of acceptable architecture and long-term
maintainability. Failures also include build, timeout and output-limit outcomes,
not only incorrect business logic. Reference validation checks the recorded
runtime/oracle together; an undiscovered shared oracle error remains possible.

Model labels and pinned routes do not independently attest served weights or
provider-internal context. Context acquisition, API translation, CLI behavior,
resource limits and the checker completion policy remain part of the environment.
Zero terminal provider errors means every selected slot eventually reached a
recorded final outcome, not that tooling played no role in performance.

## 8. What would identify semantic mechanisms more directly?

The next study should preserve the central question while improving measurement:

| Intervention | Hold fixed | What it would clarify |
| --- | --- | --- |
| Within Python: plain code / explicit domain annotations with type-checker feedback | Algorithms, requirements, runtime behavior and editing budget | Whether this explicit type information and checker intervention help this model |
| Within Rust: weak primitive/string representations / domain enums and newtypes | Intended behavior, public contract and algorithm where possible | Whether encoding invariants in types changes outcomes beyond using Rust at all |
| Cross those representations with raw / checked editing | Source representation and final private oracle | Separate generation-time structure from available diagnostic feedback |
| Inline requirements / file discovery | Identical public rules and code treatment | Separate requirement acquisition from implementation |
| Independently reviewed idiomatic ports and independently authored held-out tasks | Behavioral requirements and grading criteria | Reduce author/translation/selection effects in language comparisons |
| Larger multi-file systems with controlled context pressure | Matched semantic requirements and information budget | Test whether code structure matters when all relevant information cannot be held together |
| Dependent change sequences on persistent repositories | Initial repository and ordered feature requests | Measure accumulated regressions and preservation of prior invariants |
| Multiple capability levels with non-saturated calibration | Language/task matrix and protocol | Test model × language interactions without relying on ceilings or protocol floors |

These interventions would still need careful definitions: annotations and domain
types change source information as well as checking, and "same algorithm" is not
guaranteed by shared tests. Report both correctness and mechanisms such as diagnosis
exposure, verified repair and invariant violations. Keep monetary accounting as
operational context rather than the research objective.

## 9. Related work and scope

[MultiPL-E](https://arxiv.org/abs/2208.08227v4) already studies code generation across
many languages using translated benchmark problems and examines language features.
LangBench is not the first language-oriented coding evaluation. Its contribution
here is a recorded set of matched source-modification, source-absence and checking
conditions, together with evidence about the actual file-tool workflow.

[SWE-bench](https://arxiv.org/abs/2310.06770v3) evaluates real repository issues that
can require coordinated changes across functions, classes and files. That setting
illustrates a major scale and maintenance dimension absent from this experiment;
its model scores are not directly comparable with LangBench's.

[Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) studies long-context
retrieval/use in question answering and key-value tasks. It motivates testing
information placement and context pressure separately. It is not evidence that
the particular coding instruments in this study would fail in the same way.

## 10. Reproduce the observations and this analysis

The [recorded dataset](../../data/recorded/) preserves structured results and
measurement provenance without the complete implementer programs or conversations.
[Historical puzzle and harness snapshots](../../data/definitions/) retain the
recorded definition revisions. [Published analyses](../../data/analyses/source-control-v1/)
retain the tables and exact pair/exposure measurements discussed above.

Use the [portable rerun guide](../REPRODUCING.md) for a new execution from a clone.
The original frozen release, recovery controllers and machine-pathed receipts
describe historical execution; they are not the fresh-clone entry point. Detailed
solution/transcript archives remain in local/Nexus storage outside Git.

Reproduce the new statistical tables **without model credentials, Docker, Nexus
or the original private operational files**:

```sh
uv sync --locked
uv run python -m scripts.export_dataset --verify data/recorded
uv run python -m scripts.whitepaper_analysis --output results/whitepaper-reproduction
```

The destination must be fresh. `analysis.json` retains all family vectors, paired
discordances, effect sizes, resampling assumptions, both Holm corrections,
model/language accuracy and the separately labeled resource summaries.
`tables.md` renders the statistical contrasts; `manifest.json` records input,
calculator and output hashes. Compare these three files with the committed
[white-paper analysis](../../data/analyses/whitepaper-v1/).
The output has no generated solver programs or conversations.

The selector reads the committed compact projection of the final observation
table, identified by original SHA-256
`5ed84e776b01cd955d2ce3f9ca662d1c5bd545c915fa695dd55c0ba32fc54c9f`.
The original report has SHA-256
`60e3aceddc2d36a4a844e80161d2a112c8abe82424b98b62a201a499f4877527`.
The generator requires those recorded versions and verifies projection shard
bytes against the dataset manifest. It does not pool all historical attempt
revisions, draft plans or recovery prefixes. Changing an input/version creates a
new analysis; the original measurement files are not overwritten.

The committed compact tables permit new outcome analyses and verification of
retained measurement bytes. Full implementer programs and conversations are
intentionally outside Git, so a clone cannot independently regrade those old
programs. A fresh rerun records new stochastic observations; it cannot promise
identical scores. Provider availability, model routing, CLI versions and rebuilt
toolchains can change and must be recorded as new instrument identities.

The original evidence also exists in Nexus: metric
`langbench-2ceb2b96f643c37d63e04770-metric-outcomes` and its linked arm measurements
bind the exact 6,000 new observations. A live read of the metric and the
`measurement-outcomes-cs-existing-raw-openrouter` arm confirmed the recorded
population and 306/1,200 correct sources for that arm. Nexus preserves the submitted
evidence and calculation definition; it does not independently execute or endorse
the analysis. Reproduction from Git does not require Nexus.

## 11. Conclusion

Language environments produced different observed correctness rates in this fixed
study, and their ordering depended on the instrument. That makes language choice
a plausible engineering variable worthy of controlled evaluation. It does not
establish that one language is universally better for LLMs, nor identify an
isolated semantic mechanism behind the differences.

The strongest limitation is a mismatch between this question's breadth and the
measurement regime: small, explicitly specified modules, a partly saturated
strong instrument, protocol-sensitive weaker instruments, and no large-scale or
sequential-maintenance treatment. Future work should test semantic interventions
and repository-scale tasks directly. Until then, the appropriate finding is a
bounded comparison of authored environments, with uncertainty and competing
explanations retained.

## Appendix A. Resource accounting, separate from the research objective

Language/semantic effects are evaluated by correctness, not by dollars. These
figures document execution and coverage; they do not define an environment ranking.
Each model contributes 1,200 attempts. Dispatches are HTTP requests for API models
and CLI invocations for Haiku, so their units differ.

| Instrument | Dispatches | Known tokens | Reported API USD subtotal | Requests missing API tokens/charges | CLI USD estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| DeepSeek V3-0324 | 6,161 | 6,795,521 | 2.403390500 | 87 | — |
| Mistral Small 3.2 24B | 6,328 | 7,767,829 | 0.779464225 | 65 | — |
| Qwen3 14B | 6,319 | 5,489,054 | 0.701930160 | 101 | — |
| Qwen3 32B | 9,829 | 9,621,987 | 0.920724560 | 2,105 | — |
| Claude Haiku 5.5 | 5,377 | 22,181,468 | — | — | 4.273100620 |

API totals are 28,637 captured requests, 29,674,391 known tokens and a reported
charge subtotal of USD 4.805509445. There are 2,358 requests with unavailable
usage and charges; the subtotal is not a complete bill. Haiku's subscription
billed USD is unavailable. Its CLI estimate is a different accounting basis and
must not be added to API subtotals as a total billed cost. Missing values are not
zero. Estimates and subtotals describe recorded execution, not current prices.

| Slice | All attempts | API known tokens | API USD subtotal | Missing API requests | CLI known tokens | CLI USD estimate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Raw | 3,000 | 13,498,386 | 2.23413357375 | 1,162 | 11,043,353 | 2.129066070 |
| Checked | 3,000 | 16,176,005 | 2.57137587125 | 1,196 | 11,138,115 | 2.144034550 |
| CS plain | 1,500 | 8,855,323 | 1.39524144500 | 536 | 5,390,859 | 0.986982600 |
| CS golfed | 1,500 | 8,428,124 | 1.35968070875 | 907 | 5,358,200 | 1.026438520 |
| CS no implementation | 1,500 | 6,643,754 | 1.15170299500 | 459 | 5,278,601 | 0.999095360 |

Feedback rows each contain 2,400 API and 600 CLI attempts; CS-source rows each
contain 1,200 API and 300 CLI attempts. The two sets of rows overlap and must not
be summed together. Known API input/output totals are 26,496,665/3,177,726;
86,528 cache-read tokens are already a subset of input. Haiku's inclusive
input/output totals are 17,280,059/4,901,409; input includes uncached, cache-read
and cache-write usage. Count native final-result usage once, not again from the
assistant-event layer.

There are 31,655 accepted turns and 34,014 captured dispatches across the two
transport types. API failure evidence includes 2,136 HTTP 429s, 221 transport
failures and one HTTP 402; the first two categories carry 2,357 retry annotations,
while the funding interruption required recovery. These are captured incidents,
not independently observed provider-internal work.

Active implementation clocks sum to 184,274.803 seconds and infrastructure clocks
to 137,962.108 seconds. They are accumulated worker durations, not elapsed study
wall time, CPU time or intrinsic language execution speed. Haiku's adapter records
zero infrastructure duration, which does not prove an absence of waiting. Retry
delay annotations overlap route-wait/cooldown duration and must not be added to it.

## Appendix B. Execution history and provenance

The original key-wide guard was USD 50; its final usage-counter delta was
USD 13.305675111 from an inherited baseline. That scope includes retained key
history/off-matrix work and is distinct from the new-cohort API subtotal.
Credit availability and the spending guard are separate concepts.

The retained pilot contributes its original twenty attempts. Host-sleep and funding
interruptions received sealed continuation amendments that preserved original IDs,
wire prefixes, accepted tools, known usage and remaining budgets. Three already
received API responses were consumed once instead of dispatched again. A continued
child's cumulative trace is counted once, with retained parents added separately;
old checkpoint prefixes are not charged a second time.

A [scheduling amendment](../../data/analyses/source-control-v1/scheduling-amendment.md)
partitioned the remaining 3,089 IDs into three route queues with two case workers
each, retaining the original guard and per-route caps. Within-route admission
remained FIFO; global ordering and queue/infrastructure timing changed. The
[closure gate](../../data/analyses/source-control-v1/closure-verification.json)
binds all 6,000 terminal slots and compatible controller closures. Timing must
retain these execution epochs rather than being interpreted as a clean language
performance experiment.

Original report/row hashes, archive audits and the Git dataset preserve result
revisions, failures and logical-slot lineage. The source observations remain
unchanged by this paper's revised interpretation and new analysis.

## References

- Cassano, F. et al. (2022). [MultiPL-E: A Scalable and Extensible Approach to Benchmarking Neural Code Generation](https://arxiv.org/abs/2208.08227v4).
- Jimenez, C. E. et al. (2024). [SWE-bench: Can Language Models Resolve Real-World GitHub Issues?](https://arxiv.org/abs/2310.06770v3). ICLR.
- Liu, N. F. et al. (2024). [Lost in the Middle: How Language Models Use Long Contexts](https://aclanthology.org/2024.tacl-1.9/). TACL.
- Cameron, A. C. and Miller, D. L. (2015). [A Practitioner's Guide to Cluster-Robust Inference](https://cameron.econ.ucdavis.edu/research/Cameron_Miller_JHR_2015_February.pdf). Journal of Human Resources, 50(2).
- Winkler, A. M. et al. (2014). [Permutation inference for the general linear model](https://pmc.ncbi.nlm.nih.gov/articles/PMC4010955/). NeuroImage, 92, 381–397.
- Holm, S. (1979). [A Simple Sequentially Rejective Multiple Test Procedure](https://www.jstor.org/stable/4615733). Scandinavian Journal of Statistics, 6(2), 65–70.
