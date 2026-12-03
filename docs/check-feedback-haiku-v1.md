# Haiku 5.5 feedback companion

| Field | Definition |
| --- | --- |
| Model | Claude Haiku 5.5, exact ID `claude-haiku-5-5` |
| Transport | Claude Code 2.1.319 with the saved first-party Claude login |
| Reasoning | Medium effort |
| Languages | C, Java, JavaScript, Python, Rust |
| Tasks | 10 business and 10 computer science families |
| Initial source | Plain and golfed |
| Feedback | Raw and compiler-checked |
| Repetitions | Three per task, language, representation, and feedback setting |
| Matrix | 600 matched pairs, 1,200 attempts |

Haiku joins as a companion to the four OpenRouter instruments. Both Haiku arms
use the expanded catalog and the same Java-enabled runtime. The 160 pre-Java
variants match the original files byte for byte. The Java image adds one layer
and preserves the original Python, Node, Rust, and GCC toolchains.

Both Haiku arms use the same four public file operations. Claude Code starts
each turn in an empty directory with its native tools and MCP disabled.
Its structured output requests file operations, which LangBench validates and
applies to the public workspace. The checked arm returns syntax or compiler
diagnostics when an attempted completion fails its build. The raw arm receives
its first build and execution during private grading. Hidden inputs, expected
outputs, and reference code stay with the grader.

The harness applies the same nominal 12-turn, 8,192-output-token,
24,000-reported-token, and 240-second implementation budgets to both arms.
Each CLI request resends the preceding transcript, which affects tokens and
latency. Report Haiku's paired feedback effects separately from cross-model
comparisons. The latter include differences in the model, transport, and
provider request settings. The run stores reported tokens and leaves billed
USD unavailable. Claude Code's API-equivalent estimate does not establish a
subscription charge.

[Claude Haiku 5.5 model documentation](https://platform.claude.com/docs/en/models/haiku-5-5/overview) ·
[Claude Code CLI reference](https://code.claude.com/docs/en/cli-reference) ·
[Claude subscription usage](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan)

## Results

All 1,200 scheduled submissions received an executable private grade against
65 grading cases. A source passes only if its build, execution, protocol, and
every expected result pass. No secondary LLM judge was used.

A subsequent leakage review found that 21 of the 650 CS grading cases are also
shown with answers in the public contracts. No business public-example overlap
was found among the 650 business grading cases. Excluding these 21 CS cases from
the saved outcomes changes none of the 1,200 Haiku source verdicts: raw remains
580/600 and checked 575/600. Original grades are preserved. The earlier claim
that all 65 cases per family were hidden was incorrect.
[Public-example overlap and sensitivity proof](../results/domain-check-feedback-haiku-v4/leakage-review-20261122/public-example-sensitivity.json)

| Language | Raw correct / 120 | Checked correct / 120 |
| --- | --- | --- |
| C | 116 (96.67%) | 112 (93.33%) |
| Java | 114 (95.00%) | 114 (95.00%) |
| JavaScript | 119 (99.17%) | 116 (96.67%) |
| Python | 115 (95.83%) | 118 (98.33%) |
| Rust | 116 (96.67%) | 115 (95.83%) |
| **All languages** | **580/600 (96.67%)** | **575/600 (95.83%)** |

The matched checked-minus-raw difference is −5/600, or −0.83 percentage points.
Of 600 pairs, 555 passed in both arms, 20 passed only with checking, and 25 passed
only without checking. Neither arm failed the same paired coordinate. These
small differences do not establish that checking helps or harms performance;
the repetitions and language variants share only 20 task families.

| Domain | Plain correct / 300 | Golfed correct / 300 |
| --- | --- | --- |
| Business | 290 (96.67%) | 289 (96.33%) |
| Computer science | 289 (96.33%) | 287 (95.67%) |

Both feedback arms are included in these domain/style totals. Fifteen of the
40 domain × language × representation × feedback cells scored 30/30. The suite
therefore remains too easy for Haiku to separate many environments reliably.
The checked arm made 594 automatic build checks, of which 593 passed. The sole
failed check reported a Rust delimiter error; that attempt then exhausted its
token budget before a repair turn. No subsequent model request therefore
contained a compiler diagnostic anywhere in this cohort. The treatment tested
the mandatory completion gate, but provided no opportunity to observe a model
repairing code from compiler feedback. It cannot establish the benefit of such
feedback or isolate a general effect of static typing from other language
differences.

Final source grades were 1,155 exact successes, 44 wrong answers, and one build
failure. Operational status remains separate: 1,184 attempts completed normally,
eight exhausted a budget, six ended at an output limit, and two retain historical
adapter-error statuses. Their saved sources were privately graded, including
the two supplementary grades described below. The final adapter's 1,100 new
observations had zero terminal provider or infrastructure errors. Two earlier
invalid adapter trials remain separate diagnostic evidence with their usage;
they are excluded from the 1,200-slot correctness denominator.

The scored observations report 22,773,908 inclusive tokens across 5,339 CLI
requests and 5,365 actual model-message IDs. CLI requests can retry inference
internally. Every request has saved usage. The CLI's API-equivalent estimate is
$4.5123, plus $0.0007 for the two diagnostic trials. These are client estimates;
the subscription's billed allocation is unavailable.

[Final report](../results/domain-check-feedback-haiku-v4/reporting/final/report.md) ·
[Machine-readable results](../results/domain-check-feedback-haiku-v4/reporting/final/report.json) ·
[Per-observation evidence](../results/domain-check-feedback-haiku-v4/reporting/final/attempts.json)

[Archive integrity audit](../results/domain-check-feedback-haiku-v4/audit/final/verification.json) ·
[Independent outcome audit](../results/domain-check-feedback-haiku-v4/independent-outcome-audit/receipt.json) ·
[Nexus publication verification](../results/domain-check-feedback-haiku-v4/completion/verification.json) ·
[Recorded interpretation and completion](../results/domain-check-feedback-haiku-v4/interpretation/verification.json)

## Completion run

The full run finished on November 22, 2026, with all 1,200 observations graded
and archived. Its final completion stage retained 100 observations and ran
1,100 untouched coordinates. The two original
successful Rust pilot observations retain their actual IDs alongside the later
recorded attempts through [explicit lineage](../results/domain-check-feedback-haiku-v4/lineage.json).
The corrected plans and controller are registered in Nexus and the evidence
was downloaded and verified byte for byte.
[Preregistration verification](../results/domain-check-feedback-haiku-v4/preregistration/verification.json)

Two additional original adapter attempts exposed a handling defect. Claude
requested unavailable native file tools, and the adapter classified the CLI's
internal turn-limit response as a provider error. Those observations and their
request usage remain diagnostic evidence. The revised adapter returns bounded,
deterministic tool errors for invalid requests, counts them against the existing
turn budget, and allows the model to continue. Both affected coordinates receive
fresh attempts under the corrected source epoch. The model, system prompt,
compiler policy, specimen cases, and implementation budgets retain their prior
settings.

A second decoder correction uses actual assistant message IDs instead of the
CLI's internal turn counter. One successful model response contained multiple
fragments and local acknowledgments. Its final structured value submitted an
unchanged source. A supplementary private grade records that source as wrong
without another model call, while preserving the original operational error.
[Supplementary grading evidence](../results/domain-check-feedback-haiku-v3/corrections/619583ba42361cf92c30/receipt.json)

The final adapter also handles the CLI's internal retries. A known native
output-token-limit event ends the attempt as truncated and grades the last
accepted source. Its aggregated usage is counted once. A recovered C candidate
passed all 65 cases despite this terminal output limit.
[Output-limit grading evidence](../results/domain-check-feedback-haiku-v4/corrections/2034cc811e9e45a77d54/receipt.json)

Quota responses preserve the pending request and wait until the reported reset.
The wait is excluded from active implementation time. Every exchange remains in
the trace. The controller began with one stream per arm. A recorded scheduling amendment
increased that to four independent streams per arm, eight active attempts in
total. Each stream runs one-attempt batches, and completion requires archival.
[Scheduling amendment](../results/domain-check-feedback-haiku-v4/scheduling-amendment-001/verification.json) It uses the pinned original Claude Code binary
and saved subscription authentication.
[Controller start](../results/domain-check-feedback-haiku-v4/controller-001-start.json)

The original pilot and transport setup evidence remain under
`results/domain-check-feedback-haiku-v1`. The corrected execution and final
report live under `results/domain-check-feedback-haiku-v4`.
