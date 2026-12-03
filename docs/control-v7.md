# V7: prospective semantic repair calibration

Status: ready for prospective preregistration. No V7 repair implementing-model calls
have occurred. This exact document, final sources, witnesses, calculator and plan
are fixed by their preregistration archives before calibration. Later observations
belong in README.md and docs/validation.md; this protocol remains unchanged.

## Motivation and scope

V6 is complete and rejected. Terra passed JavaScript6/6 and every graded Python
submission, while four ambiguous edit submissions remained ungraded. C and Rust
often had incomplete implementations. Those observations motivate changing both
the task and interaction: repair a small semantic defect in a complete working
module using Docker shell tools. Raw V6/V7 rate changes cannot isolate either
change. Prior definitions, failures, ceilings and decisions remain immutable.

The baseline is the complete V6 interpreter, compiler and VM. Its exact archived
source predates these fault ideas; an independent copy was held before actual
fault generation. The new archive is
`langbench-control-v7-baseline-3a74ab8eec15ea7cdf26bb86`. Semantic ideas preexisted
that copy, and agents share a workspace; no attested author isolation is claimed.

The fixed population is six related repair tasks × four languages × Terra/Luna
× two repetitions: **96 primary conversations**. These are six fault compositions in one
shared synthetic runtime, not six independent application domains. Each corrupted
starter independently derives from the same correct baseline with a prescribed
one-, two- or three-fault set. A task never derives from an earlier model output.
No new unsupported endpoint is introduced. No language receives a different fault
set or easier task.

| Tier | Task | Private seeded fault set |
| --- | --- | --- |
| One fault | snapshot-cell-alias | cell alias |
| One fault | snapshot-arena-lifetime | arena lifetime |
| Two faults | wind-activation-identity | activation identity + callback extent lifetime |
| Two faults | restored-transfer-payload | saved payload + captured administration |
| Three faults | callback-extent-lifetime | arena lifetime + saved payload + callback extent lifetime |
| Three faults | captured-transfer-administration | cell alias + activation identity + captured administration |

Fault count defines the ladder; an empirical difficulty order is not assumed. A
cached-common-prefix candidate originally proposed for tier3 appears equivalent
to the correct program. Preserve its invariant argument, sources and survival
evidence. The prospective replacement defers unlinking an exiting wind until its
after callback returns, incorrectly making that extent active inside the callback.
Independent witnesses and native checks establish a real defect in the replacement.
The earlier equivalent candidate and all construction corrections remain preserved.

## Construction requirements

Each component is a small coherent mutation; each task uses the same prescribed
composition in Python, JavaScript, Rust and C. Preserve attempts, exact diffs, hashes,
shared-generator relationships and any failed construction. A candidate that
cannot meet the requirements blocks this definition before calls; silently
substituting a language-specific fault or narrowing away failing inputs is forbidden.

Retain all300 original V6 hidden inputs and answers exactly, including64 legacy
regressions and the fixed C runner's internal-CR case. Add12 fresh hidden packets
per task and eight fresh public examples spanning all six modes. Public examples
include one representative reproducible symptom and neighboring/format examples;
they do not inventory seeded faults or name bad statements/repairs. The request
explicitly allows multiple issues and says examples are not exhaustive.
All behavior, input bounds, error/fuel order and complete APIs remain public.
Public and hidden stdin are disjoint. Candidate task size is312 hidden checks.

Independent hand derivations must precede oracle/native evaluation for the core
witnesses; retain mistakes and corrections. The correct reference must pass the
entire stream. Each faulted starter must build, normally exit the whole stream,
produce complete well-formed output and have an actual result/trace/heap error.
An IR rejection, malformed output, timeout, fuel-only difference, FUEL termination
with unchanged effects, opaque K/C identity or metadata-only mismatch is inadequate.
Neighboring countercases and the known small reference repair must pass. Check
components alone and partial repairs to establish that every seeded component is
reachable; one defect can mask another until repaired. Preserve that evidence
without claiming every component manifests in the unrepaired composition. Audit
source/output/runtime bounds and C sanitizers under equal limits.

## Instrument and engineering controls

All slots use the existing `agentic-shell` instrument. Only `langbench_shell`
executes, inside the public networkless Docker workspace. Models can inspect the
current files, edit the designated module, compile and run public/self-authored
inputs. Hidden fixtures, references, mutation code, repository guidance and skills
stay outside. Final grading reconstructs pristine fixed runners and uses only the
designated source. No native host execution, model-visible MCP, skills or host
workspace roots are permitted. Pin and audit the actual capability surface.

Use saved-login Codex Terra `gpt-6.1-terra` and Luna `gpt-6-luna`, medium reasoning,
CLI0.162.1 with SHA256
`74c6a6d263f40d65f99c27a815275f5b4ed0bcc2baecc396b4cf3255498bdfc0`.
There is no direct API route, credential copying or fallback. The immutable runtime
is `sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754`.

Fixed budgets are60 agentic turns,1200seconds,720000 reported tokens and
provider-default response output. A shell command receives90seconds, bounded by
the remaining attempt time; the existing per-provider-turn deadline is120seconds.
Programs run with one CPU/768MiB,40second grading build,30second grading execution,
1MiB combined capture and262144-byte final source. Four conversations run in
parallel. These limits differ from V6's three structured edits and are explicit
experimental conditions. Runtime failures remain explicit, never semantic proof.

Before primary calls, run eight separately frozen trivial controls: four complete
large modules × Terra/Luna. A `transport_probe(value)` change exercises actual
read/edit/build/run tools; retain300 baseline regressions and eight probe checks.
Require8/8 fully correct final programs, changed source, retained read/edit/build/run
traces, exact archived bytes, verified capability isolation and zero operational
or routing failures. Interpreted syntax checks count as builds when explicitly
declared in the public toolchain. Failed controls block primary calls and are never
retried or discarded. Perfect controls are expected and do not measure difficulty.

## Measurements and admission

Keep all96 scheduled slots, including missing grades and unavailable usage. Grade
the final submitted module once. Record exact full-output correctness separately
from complete-observable behavioral correctness. Preserve per-mode diagnostics,
normal state/effect disagreements, source changes, unchanged starters, tool errors,
build/run failures, IR rejection, delivery/provider/infrastructure outcomes, time,
known tokens and accounting availability. There are no outer retries, manual
repairs, fallback sources or post-result regrades. Ordinary shell errors can be
observed and corrected by the model within its original budget.

Terra is the primary instrument. Luna is diagnostic; every floor remains visible
and cannot support a Luna language comparison. The primary estimand uses the
entire predefined six-task mixture, equally weighted in every language. Admission
requires every Terra/language pooled cell to have1..11/12 exact successes and
1..11/12 behavioral successes, plus at least one normally completed state/effect
failure in a changed final module. Every Luna/language pooled cell must have fewer
than12 exact and fewer than12 behavioral successes; zero remains an explicit floor.
An unchanged starter, serialization-only discrepancy or incomplete execution cannot
supply the state/effect witness. Every96 slot must be recorded and graded, evidence
integrity must hold and there must be zero provider, infrastructure or terminal
delivery failures. No operational failure is treated as semantic difficulty.

Report every task and tier separately, including their ceilings and floors. Also
report any common tier with1..3/4 Terra exact and behavioral successes plus a
state/effect witness in every language. This is a secondary descriptive filter,
not the primary admission rule. The same full mixture is used for all languages;
no easier C/Rust tier is substituted for a harder Python/JavaScript tier. Easy
boundary tasks and engineering controls may pass perfectly; a perfect pooled
implementing-model/language cell rejects admission.

These are development filters, not statistical power calculations or language
rankings. If the fixed pooled admission rules fail, reject expansion. Never
select a different task mixture by language. No task, fault,
sample count, budget or gate changes after implementing-model outcomes. Any further
revision receives new motivation and preregistration. Admission permits further
development, not an automatically expanded study.

Preserve full sources, cases, independent witness provenance, engineering controls,
tool/CLI/image identities, raw available traces, graded output and the exact tested
calculator before calls. Known usage is a lower bound when native accounting is
incomplete; allocated subscription USD is unknown, not zero. After primary evidence
is held, secondary Sol interpretation receives full background separately. It is
unblinded and cannot change executable grades or the primary decision.

## Construction and control evidence held before primary calls

The final catalog digest is
`0b96197558bedc9fd47763fd0f3cff4d30f44cdaee9a7350e47092a30d47894b`.
All112 whole320-case reference/starter/partial-repair streams build and exit normally
with complete well-formed outputs. All24 references pass every check; all24 main
starters retain strict state/effect errors. Forty-eight isolated component checks
and64 proper partial-repair checks demonstrate fresh hidden witnesses, including
components masked in an unrepaired composition. All28 C subset configurations
pass ASan/UBSan checks. These construction results establish reachability and
runner health, not implementing-model difficulty. Maximum source is228288 bytes,
captured output68593 bytes and observed stream execution10.676seconds. All24
public workspaces contain exactly nine files. The final public toolchain names
available grep/sed/python3 and unavailable rg; engineering controls retain their
original documentation. No source, runner or case changed for that clarification.

The eight separately frozen shell controls completed8/8 with exact grades, actual
read/edit/build/run evidence and28 recorded tool calls. One missing-rg diagnostic
was corrected within the original conversation using grep. The independent audit
and all eight exact attempt archives passed. Nexus accepted engineering-only
decision:
`langbench-shell-controls-final-b7d7c5dd77eaa387bbd6c898-decision`.
The successful controls cannot establish semantic difficulty.

The fixed calculator is scripts/repair_analysis.py, SHA256
`8843368a69f496843dfd00ecb7b2027ebc07a2656a3a9c1c3aa823cbfa495043`.
Review corrected saved-stdout/Grade binding, terminal-status consistency and known
token accounting. Both original and corrected evidence are retained. Independent
checks accept all eight actual controls/28 tools and reject seven contradictory
evidence probes while preserving three coherent program-failure shapes. The
complete harness checks pass282 tests with20 Docker tests deselected; full native
fixture streams and sanitizers above validate the changed specimens separately.
The unchanged Docker harness previously passed its20 integration tests.
