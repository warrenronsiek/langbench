# OpenRouter language/naming calibration, 2026-11-07

Decision: determine whether existing ten-task language/naming cases discriminate
among non-GPT instruments sufficiently to motivate fresh independent confirmation.
Existing examples are GPT-authored development data. They are reused unchanged;
this is not a held-out study, an unbiased case sample, a test of formal training
independence, or a claim about languages outside this constructed population.

Run all 960 frozen attempts: ten tasks, four languages (C, JavaScript, Python,
Rust), two naming styles, four models, three fresh repetitions. Seed20261107,
parallelism4, agentic shell, explicit model IDs and endpoint/quantization pins.
No model fallback, manual source repair, dropped failure, automatic retry of a
recorded attempt, or use of prior solver conversations. Reasoning behavior uses
each endpoint's default, recorded as unspecified; its compute is not matched.
Requested/returned model labels do not attest the exact served weights.

Every model gets the same12turn/240second/24000reported-token limits and an8192
output-token per-call cap, narrowed by remaining reported budget. Tools get20secs,
8192bytes combined output capture, and existing Docker resource limits. Grading
gets10seconds. The smallest selected endpoint advertises40960context tokens;
these deliberately bounded small-task runs do not introduce history compaction.
Any context/provider/truncation/budget failure is retained and reported separately
from a complete wrong result. No failed request or budget limit is semantic
hardness. Tokenizers differ; token totals compare expenditure, not equal compute.

Use the existing pristine caller and known fixture expectations. Each final
submission is graded once. Hidden fixtures/references remain outside Docker
implementer workspaces; only existing public material and shell feedback are
available. The guide and skills constrain harness engineering only.
Primary observations are exact complete hidden-check success and passing hidden
checks/total, with baseline/control checks separated when marked. Describe
build/run failure, wrong answer, unchanged source, partial/missing result,
refusal, budget exhaustion, truncation, provider and infrastructure outcomes.
Denominator is all scheduled attempts, never only successful grading. Per-model,
language and naming summaries retain cell counts; tasks are the sampling units.
Repetitions and fixture checks are not independent tasks. No automatic adoption
or language ranking is inferred from a p-value or a single complete score.

Use batches of at most16 newly admitted attempts in frozen order. Resume means
unattempted plan slots only. Before each batch, stop if cumulative captured
OpenRouter usage.cost reaches USD10, if any dispatched call has unavailable
charge accounting, or if a batch stopped for provider/infrastructure failure.
This is an admission threshold, not a hard wallet ceiling: an in-flight batch
can add charges beyond USD10. Do not alter the user's API key/account spending
limit. Preserve pending slots explicitly if stopped; do not substitute models.
All returned usage/cost fields, including failed-call traces, remain evidence.
Configured token-price estimates may be unavailable; reported response costs
are a separate decimal projection, not fabricated from absent data. Complete
invoice attribution and unreturned-request costs are unavailable where unknown.

Register production definitions and this prospective protocol/metric definitions
in Nexus before calls. Preserve exact plan bytes/mtime, current harness/catalog,
per-attempt prompts, provider request/response traces without headers, tool calls,
submitted source, grades and receipts. Save one final report from recorded results,
verify publication/downloads and record completion separately from interpretation.
No V14 Python-only score is pooled with this matrix. A ceiling or floor motivates
new cases or a separately defined calibration; it never authorizes rewriting this
run's outcomes. A stronger judge is optional explanation and cannot replace
executable truth.
