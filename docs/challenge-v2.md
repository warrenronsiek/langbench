# Challenge v2: difficulty and submission controls

This revision responds to the completed `language-naming-codex-v1` cohort.
Terra passed 240/240 attempts. All 39 Luna failures retained byte-identical
starters; every changed submission passed. These observations motivate two
separate changes: harder semantic tasks and deterministic source application.
The earlier cohort remains immutable and is not rescored.

## Submission and feedback

The frozen `source-revision` interaction supplies the complete public contract,
starter, fixed transport runner, and explicit public examples. A model returns
strict JSON with one field, `source`, containing the complete replacement file.
The harness writes those exact UTF-8 bytes, records their SHA-256 digest, and
builds and runs the public examples in Docker with a pristine fixed runner.
The next turn receives compiler and public-example feedback. No model shell,
patch parser, inferred edit, or manual application step is involved.

Every attempt gets three revision opportunities, including when public examples
already pass. The final valid source receives one hidden grade after revision
ends. A declared time or reported-token cap can end revision early; that outcome
is retained, including its last valid candidate. Invalid JSON, a refusal,
truncation, provider failure, or infrastructure failure is reported separately
and does not receive an ordinary semantic-failure grade. No silent retry or
model substitution is permitted. A complete source that does not compile is a
programming failure, with its diagnostics retained.

The common budgets are three revisions, 600 seconds, and 180,000 reported tokens.
The subscription transport has provider-default response limits; an actual
truncation is visible, never interpreted as a language weakness. Native Codex
tools, inherited skills, MCP services, host workspaces, and repository guidance
remain disabled. Compiler/interpreter and execution feedback are supplied by the
harness. All generated programs execute only in network-disabled Docker.

## Harder task population

Ten new bounded service excerpts require interacting rules and complete witnesses.
They use Python, JavaScript, Rust, and C under descriptive and short lexical
naming treatments, with shared contracts and hidden inputs per family.

| Family | Main interactions |
|---|---|
| transactional-kv | Nested snapshot transactions, savepoints, conflicts, atomic commit |
| resource-scheduler | Dependency admission, resource capacity, completion ties, retries |
| temporal-join | Event-time joins, watermarks, lateness, retractions, ordered witnesses |
| expression-language | Parsing, precedence, unary operations, lazy evaluation, errors |
| optimal-allocation | Global assignment, capacity/budget constraints, canonical optimal witness |
| interval-pipeline | Composed interval maps, first-match priority, noninjective inverse images |
| reservation-engine | Atomic multiasset allocation, priority, expiry, idempotency, rollback |
| inherited-policy | Dynamic inheritance, cycles, glob matching, deny and rule revocation |
| causal-set | Observed-remove causal state, out-of-order delivery, merge, tombstones |
| dependency-resolution | Conditional version constraints, exclusions, backtracking, cycle rejection |

Difficulty comes from the specified semantics. Contracts state all valid bounds,
ordering, tie rules, and failure behavior. Hidden answers include full canonical
states or witnesses where appropriate, rather than count summaries or hashes.
Independent retained oracles, deliberate incorrect mutations, and gold/starter
Docker checks precede implementing-model calls. Starters must preserve all
regressions and miss feature behavior. Public examples form a separate population;
they are never selected by inspecting model failures.

## Gates fixed before model calls

1. **Engineering controls:** copy the old workflow and expression specimens into a
   separate control catalog. Use only their already-visible examples as typed
   feedback. Run both models on four languages, descriptive naming, one repetition:
   16 attempts. Check exact source application and three-round feedback artifacts.
   Require zero infrastructure, source-protocol, refusal, or truncation outcomes.
   Semantic outcomes are reported; these controls are not a new language ranking.
2. **Difficulty calibration:** freeze the new catalog and run 40 attempts: ten
   families, two languages per family, both models, descriptive naming, one
   repetition. Each language occurs in five families. The fixed language pairs,
   assigned in alphabetical family order, are Python/JavaScript,
   JavaScript/Rust, Rust/C, C/Python, Python/JavaScript, JavaScript/Rust, Rust/C,
   C/Python, Python/Rust, and JavaScript/C.
3. **Admission decision:** require zero infrastructure, source-protocol, refusal,
   or truncation outcomes; at least 90% of attempts use all three revision
   opportunities. For each model require at least two full successes and two
   semantic failures among its 20 attempts, with semantic failures across at
   least four distinct task families in the pooled pilot. These are exploratory
   anti-ceiling/anti-floor gates, not statistical power claims.
4. **Confirmation:** if admitted, freeze a separate 480-attempt plan covering
   ten families × four languages × two naming treatments × two models × three
   independent repetitions. Do not combine calibration attempts with confirmation.
   Do not change cases, contracts, budgets, or feedback after confirmation starts.
   This is fresh-conversation replication on the same frozen families, not an
   independent problem holdout or confirmation of a universal language effect.

If a gate fails, retain all observations and diagnose the cause. Harness repairs
require a new frozen plan. Difficulty revisions require a new catalog revision and
fresh calibration, with the earlier pilot retained. Do not discard difficult
cases or repeatedly rerun failed attempts to improve a reported score. A pilot
that remains at ceiling is evidence that this revision still lacks discrimination.

## Measurement and interpretation

Report all planned and recorded attempts, terminal states, full-task success,
regression/feature performance, source changes, compilation failures, revision
counts, elapsed time, and reported-token lower bounds. Separate harness failures
from correctly delivered source that fails specified semantics. Report success
both per scheduled attempt and per valid graded submission, with both denominators.
Language comparisons are matched within task and model; repetitions do not add
independent task families. The ten authored families support exploratory effects,
not a universal language ranking or a well-powered causal claim.

The old and new cohorts change both task population and interaction. Their raw
success rates cannot isolate either change. Engineering controls specifically
check the new interaction on old simple tasks. An optional stronger-model review
remains secondary to executable grading and cannot override it silently.

Use the saved Codex/ChatGPT login without extracting credentials or falling back
to API keys. Complete subscription usage and allocated USD remain unavailable;
never label unknown costs as zero or apply direct-API prices. Register exact plans,
catalogs, graders, and harness bytes in Nexus before observations, then preserve
every revision and terminal result with its evidence. The immutable runtime image
ID is recorded; its bytes are not uploaded by the current archive workflow.

## Engineering control observation

The 16-attempt source-submission control cohort completed with 16 full successes,
48 exact source applications, and all three revisions per attempt. Every final
submission equals revision three byte-for-byte; every attempt changed its starter.
There were zero model tool calls, protocol/refusal/truncation outcomes, provider or
infrastructure failures, retries, or pending attempts. The engineering gate passed.
These are new controls on copied old tasks, not rescored old observations.

The [control audit](../results/source-controls-v2/control-audit.json) retains exact
source and prompt digests, individual outcomes, and Nexus archive identities.
The preregistered Nexus run is `langbench-278921c88f5a1f81b028b939-run`.
Reported implementation tokens total at least 295,189; complete token totals and
allocated subscription USD are unavailable.

## Completed difficulty calibration

The frozen 40-attempt pilot completed with **39 full successes**: Terra **20/20**,
Luna **19/20**. All 120 source revisions passed exact application and feedback
integrity checks. There were no artifact, source-protocol, refusal, truncation,
provider, or infrastructure failures, and every attempt used all three revisions.
The [predeclared analyzer](../results/challenge-v2-calibration/analysis.json)
therefore passed the delivery gates and **rejected admission of confirmation**:
both instruments lacked the required two program failures, and failures occurred
in only one family. The 480-attempt configuration remains unadmitted.

The sole failure, Luna on the Rust reservation engine, compiled and ran normally.
It omitted the required leading snapshot-count token. Its remaining snapshot
payload matched every expected payload across all 100 hidden inputs. This is a
delivered program serialization error, despite visible feedback, rather than
evidence of a difficult state algorithm or a broken submission tool. The original
grade remains unchanged; no prefix was inserted and no attempt was retried.

The reported implementation-token lower bound is **1,091,207**; complete totals
and allocated USD are unavailable. Exact results, analysis, validation, the primary
archive manifest, a rejected admission decision, and a completed run lifecycle
are retained in Nexus and the [completion receipt](../results/challenge-v2-calibration/completion-receipt.json).
The [maintenance v3 protocol](maintenance-v3.md) addresses the separate measurement
concern that complete prose specifications permit rewriting without understanding
the supplied code. V2 remains a documented ceiling result.
