# Compiler v5: staged authoring and execution-observable calibration

V4 completed 32 attempts with 27 full successes: Terra 16/16 and Luna 11/16. All 96
source revisions were applied exactly, with zero operational/source-protocol
outcomes. Four wrong-answer programs and one delivered-code execution timeout
remain recorded. Every Terra/language cell and Luna/Python reached 4/4. The fixed
gates rejected a larger v4 comparison; those observations and the rejection are
immutable. V4's completed secondary-review archive adds no lifecycle or grade.

The user continues to require substantially harder cases. A separate v4 scaffold
audit found dormant future-feature machinery in a type-checker starter. Compiler
v5 changes the construction procedure: build and freeze a complete existing module
before revealing its later compiler request to the delegated legacy author. It
also separates observable execution errors from differences confined to a canonical
compiler witness. This is adaptive instrument development, not an independent
confirmation of a language ranking.

## Frozen existing module and shared task dependence

Nexus artifact `langbench-compiler-v5-legacy-1ca432bafa505697f2ffc704` retains the
existing lexical interpreter, public API, author, emitter, baseline and random
QA, and recorded provenance. The future change request was withheld from its
delegated author according to that retained provenance. The 57 baseline witnesses
and 500 additional QA inputs passed in four native languages: 2,228 comparisons,
not 2,228 independent programming tasks. The separately written oracle uses
recursive value objects, mutable binding boxes and a reference store; the native
implementation uses integer handles and an explicit continuation machine.
Shared authorship/specification remains a limitation, despite different algorithms
and separate review. This authoring boundary is procedural evidence, not a claim
about the model's prior knowledge.

Every starter preserves the frozen interpreter bytes and appends only a normal
`UNSUPPORTED` compiler entry point. No future lowering, capture analysis, boxing,
or compiler pass is supplied as dormant starter machinery. Solver rewrites remain
valid if they preserve the specified legacy behavior. The complete source/API,
fixed caller, compiler ABI and read-only VM are public; references, evaluator
cases, authoring code and harness guidance remain evaluator-only.

The two levels are **related extensions of one existing interpreter**, not two
independent task families:

| Level | Mode 1 compiler input | Coupled requirements |
|---|---|---|
| closure-values | Frozen expression domain except lexical assignment (opcode 7) and recursive groups (`REC2`, opcode 8) | Lexical binder resolution, free and pass-through capture sets, canonical functions/instructions, direct captured values, references, control flow and exact effects/fuel |
| closure-cells | Entire frozen expression domain | All closure-values requirements plus assignment-aware shared private cells and simultaneous recursive-group initialization |

**Mode 0 on both levels retains the entire original interpreter domain**, including
ASSIGN and REC2. Mutable references and reference writes remain permitted in
closure-values mode 1: copying a captured reference identity must preserve its
visible heap updates. A binding's reassignment and mutation through a referenced
object are distinct. Both levels share the legacy core, runtime, ABI and much
feature code. Their cases, implementation conversations and repeated observations
are dependent. The pilot uses descriptive variants only; any identically supplied
short/descriptive starters do not establish a naming treatment.

The legacy domain has 1..48 AST nodes and 0..300 semantic fuel. Trees are complete,
child-before-parent, without shared/unreachable nodes. Application and binary
operations evaluate operands eagerly in source order before type checks. Closures
retain lexical mutable bindings; reference IDs, emissions, complete heap state,
closure source IDs, error order and remaining fuel are observable. Read the frozen
API for its full contract rather than substituting host-language behavior.

## Required compiler work and two outcome views

The public version 1 compiler ABI fixes lexical binding identities, owner functions,
sorted locals/captures, pass-through environments, static boxing, function order,
instruction templates, labels and source-node fuel ticks. Every source lambda,
including unreachable ones, has a descriptor. Captured assigned bindings share
private cells; REC2 cells exist before either lambda is created. Private storage
must not consume visible reference IDs. The fixed VM executes only returned IR;
it never falls back to interpreting the source AST.

Mode 0 returns the original complete legacy output. Mode 1 returns
`IR <entire normalized integer IR> RUN <full legacy output>` when the fixed VM
accepts and executes the compiler result. A normal starter response is
`UNSUPPORTED`; invalid metadata or malformed/dynamically invalid IR returns
`IR_ERROR <reason>`. Source-language errors such as TYPE or FUEL remain complete
legacy observations, with prior emissions and final visible heap preserved.
All witnesses are complete; no hashes, truncated values or scalar summaries replace
the IR, traces, heap or result.

Retain two distinct attempt-level outcomes from the same saved grading traces:

- **Exact full success:** every mode 0 and mode 1 output exactly matches the frozen
  expected output, including the complete canonical integer IR and execution.
- **Behavioral full success:** every mode 0 legacy output is correct and every
  mode 1 returned RUN observable matches the expected legacy output, while ignoring
  numeric differences in the IR witness. The fixed runner must actually return
  a valid IR/RUN result. Build failures, timeouts, malformed IR, IR_ERROR and
  UNSUPPORTED do not count as behavioral successes.

Separately report valid IR/RUN results, witness-only differences, VM rejections,
UNSUPPORTED responses, legacy regressions, and actual returned RUN-observable
mismatches. These case/attempt diagnostics can overlap; state their denominators
and do not force them into an unexplained exclusive sum. A valid-run mismatch
requires an actual mode 1 RUN observation different from the expected complete
legacy observation. A different canonical serializer, rejection, build failure or
timeout alone cannot satisfy that requirement. Saved traces alone determine these
diagnostics; do not execute or repair a candidate again to classify it.

For that semantic-hardness gate, the whole saved execution must have exited
normally with exit code zero and no output-protocol error, following a successful
normal build. Partial RUN-like text from a timeout, output-limit failure or
incomplete output stream is an unconfirmed difference. Preserve those differences
as diagnostics, but do not count them as confirmed observable mismatches.

## Fixed 48-attempt pilot and prospective gates

The prospective configuration is
`experiments/compiler-v5-calibration/config.toml`. Freeze 48 attempts:
two related levels × four languages (Python, JavaScript, Rust, C) × two
implementers (Terra/Luna) × three independent conversations, indexed 0, 1, 2.
All use descriptive source. Fresh conversations are repeated observations on the
same tasks, not fresh independent problem samples.

Keep the validated exact-source interaction unchanged: strict complete-source
JSON, deterministic exact application, three revisions even after public success,
compiler/public-example feedback only, and one final hidden grade. Each conversation
has 600 seconds and 360,000 reported tokens; response limits are provider defaults.
Keep four-way bounded parallelism and the existing Docker/compiler/runtime limits.
Generated programs execute only in Docker. Use saved Codex subscription
authentication with no API-key fallback or credential extraction. Pin native
CLI 0.162.1 and SHA
`74c6a6d263f40d65f99c27a815275f5b4ed0bcc2baecc396b4cf3255498bdfc0`,
models `gpt-6.1-terra`/`gpt-6-luna`, medium reasoning. Complete token totals and
allocated subscription USD remain unknown; preserve reported lower bounds.

The reported-token ceiling doubles V4's 180,000 ceiling to avoid accounting-driven
context starvation from larger public packets and repeated complete-source history.
The final regenerated public-packet JSON measured 71,012–123,718 bytes. The retained
`tiktoken o200k_base` proxy measured 17,155–24,126 tokens across these variants,
excluding native provider framing, additional host context and later revisions.
This proxy is neither billed usage nor the exact implementing-model tokenizer.
The retained packet-size artifact gives every variant and its measurement scope.
Time, revision count and provider-default response limits stay fixed, but budgets
are not identical across tiers. Raw outcome rates across changed tasks and token
ceilings cannot isolate a causal effect of either change.

Every admission gate is mandatory and declared before implementing-model calls:

1. Exactly 48 frozen scheduled attempts cover both levels, four languages,
   Terra/Luna and repetitions 0, 1, 2 under the stated naming, interaction and budgets.
2. All 48 observations are recorded and integrity-validated as graded outcomes.
   There are zero provider/infrastructure/source-protocol/refusal/truncation
   outcomes and zero source/prompt/feedback/final-application artifact issues.
3. At least 44/48 attempts receive all three verified source revisions.
4. Each of the eight model × language groups has 1..5 exact full successes
   among its six conversations, combining both related levels with equal weight.
5. Each of those same eight groups has 1..5 behavioral full successes among six.
6. Each of the eight model × language groups has at least one **actual returned
   RUN-observable mismatch** across its two levels and three conversations. Build
   failures, timeouts, unsupported/invalid IR and witness-only differences cannot
   satisfy this separate semantic-hardness gate.

There is no independent-family diversity gate: both levels deliberately share one
core. Publish exact and behavioral counts for all 16 model × language × level
cells, all eight pooled groups and all eight mismatch counts. Prominently report
every level-cell ceiling and floor as an instrument-tuning diagnostic; passing
the pooled rule does not establish that either level is individually calibrated.
For example, three successes on closure-values and none on closure-cells can
provide an informative difficulty bracket while satisfying the pooled mixture
rule. These development filters can still reject either an overhard or an
underhard tier and do not constitute a power calculation. Neither three successes
out of three nor six out of six establish an underlying probability of one.

Before freezing or observing V5 attempts, an unpublished draft required a mixture
of successes and failures in every three-conversation level cell. That draft was
rejected prospectively because it selects for a particular small-sample random
pattern: under an illustrative independent Bernoulli probability of one half,
the probability that all 16 cells contain both outcomes is `(3/4)^16`, about 1%.
The pooled six-conversation mixture rule alone has illustrative probability
`(62/64)^8`, about 78%, under the same assumptions. These illustrations concern
one outcome measure only, omit the other gates, and are not estimates for this
dependent shared-task experiment. Retain the unpublished draft and amendment
evidence; there were no V5 implementing-model observations when it changed.
Always retain and report raw observations; do not reinterpret tooling failures as
language or semantic errors to obtain a desired calibration pattern. Admission
does not automatically authorize a larger comparison.

Before any primary call, complete independent VM/ABI/safety review, cross-language
oracle/reference and starter-regression checks, typed normally executing mutant
checks, retained deterministic/differential QA, explicit full-domain storage and
output bounds, and `./scripts/check.sh integration`. Measure the complete case
stream as well as individual outputs against the unchanged 131,072-byte capture
bound. Keep gold comfortably below the 10-second runtime limit. Bound finite source
fuel and dispatch costs explicitly; no witness truncation or hidden execution
shortcut is allowed. Freeze only after the concrete catalog, protocol,
configuration and root-owned calculator have been reviewed together.

## Evidence, decisions and later work

Record the motivating user escalation, frozen legacy provenance, new catalog and
ABI/VM definition, exact matrix, source tool surface, runtime identity and
calculation code/dependencies before observations. Define distinct correctness,
behavioral/difficulty and delivery metrics with explicit scheduled/graded/case
denominators and missing-data rules. Keep read-only derived classification separate
from executable grades; no diagnostic silently rescales or replaces the original
exact-output result.

Nexus stores immutable definitions and exact uploaded artifacts while LangBench
executes the experiments. Retain every source revision, public feedback, attempt
archive, case verdict, failure classification, known/unknown usage and gate result.
Preserve all prior cohorts and rejected decisions. Record the root's final decision
against the declared gates; do not automatically authorize a larger comparison
from pooled success rates. Any further level or difficulty revision requires its
own prospective rationale, catalog and plan. Do not resample a fixed cell until
it fails or remove successful observations to manufacture difficulty.

Strong-model reviews, if run, remain separate, unblinded secondary assessments.
Their packets include public source/API/ABI/VM, all hidden inputs/answers, gold,
submission and saved executable evidence. Retain exact caller packets and normalized
results, and disclose unavailable raw/provider-added context. A judge's declared
contradiction field is not independent agreement validation and cannot repair or
replace exact or behavioral measurements.

Native translations share authoring machinery and algorithms; the legacy authoring
boundary does not make the oracle and reference independently authored. Two related
levels and three conversations cannot establish general language rankings, broad
task coverage, idiomatic ecosystem effects or independent confirmation. Any such
claim requires separately authored held-out problems and wider language/model
coverage.
