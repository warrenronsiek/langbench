# OpenRouter study — V3 execution and evidence audit complete

All 960 fresh scheduled attempts are recorded, with zero pending and no retries.
All 960 Nexus attempt archives are independently verified with zero unresolved
findings. Seven original findings are retained and resolved only as unavailable
model identity on failed, empty-output responses with no usage. Successful response
labels and all requested model/route pins remain checked. Definitions and eight
prospective records were registered, read back and downloaded exactly before generation. The canonical run is
`langbench-ef099072056d981c1ebbb05d-run`.

The matrix is ten existing task families × C/JavaScript/Python/Rust ×
descriptive/short names × four model configurations × three repetitions. These
saved outcomes remain exploratory existing-case calibration, not held-out
confirmation or a universal language ranking.

## Closed execution outcomes

Existing full source success is 259/960; normally completed plus correct is
239/960. There are 902 graded sources, 262 unchanged sources and 241 normally
completed changed sources with complete wrong outputs. All 32 model/language/
naming groups contain at least one normally completed changed wrong output;
none is a perfect 30/30 cell. Thus operational outcomes alone do not explain
every non-ceiling, without establishing broad benchmark difficulty.

| Language | Full source successes / scheduled |
| --- | ---: |
| C | 35/240 |
| JavaScript | 77/240 |
| Python | 85/240 |
| Rust | 62/240 |

| Instrument | Full source successes / scheduled |
| --- | ---: |
| DeepSeek V3-0324 | 127/240 |
| Qwen3 14B | 31/240 |
| Qwen3 32B | 66/240 |
| Mistral Small 3.2 24B | 35/240 |

These are raw descriptive counts with uneven operational outcomes. Terminal
statuses are 771 completed, 110 budget exhausted, 76 provider errors, two truncated
and one submission error; there are zero infrastructure errors. A source can
receive a grade despite a non-completed implementation status, so the two
correctness totals remain separate. Ungraded correctness is unavailable, not zero.

Known usage is 8,715,900 tokens as a lower bound over 5,574 inference calls.
Reported `usage.cost` sums to USD 1.55359215125; 76 request charges remain
unavailable, so complete cost attribution is unknown. The USD 1.797325879 key-wide
increase is a separate admission proxy including earlier work, other-consumer
possibility and billing lag. It is never allocated to models or called a cohort
invoice. Tokenizers and provider modes differ; tokens and clocks are not equal compute.

Read the [saved report](../results/openrouter-language-naming-v3/reporting/final/report.md),
[full JSON](../results/openrouter-language-naming-v3/reporting/final/report.json),
[paired appendix](../results/openrouter-language-naming-v3/reporting/final/paired-appendix.md)
and its [full pair data](../results/openrouter-language-naming-v3/reporting/final/paired-appendix.json).
The [matrix chart (PNG)](../results/openrouter-language-naming-v3/reporting/final/results-matrix.png)
and [SVG](../results/openrouter-language-naming-v3/reporting/final/results-matrix.svg)
show the frozen model/language/naming groups. The appendix retains 64 aggregate
groups, 640 task cells and 1,920 pairs. Differences use only matched available
grades, with a separate normally completed subset; outcome-dependent availability
can introduce selection bias. No significance, population or causal claim follows.
Only ten constructed tasks are sampling units; repetitions and checks are related.
See the [closed independent audit](../results/openrouter-language-naming-v3/audit/resolved/primary-evidence-audit.json).
Its original seven findings, narrow identity-resolution policy and exact source
provenance remain preserved; unavailable identity does not attest served weights.
The [final publication verification](../results/openrouter-language-naming-v3/completion/verification.json)
confirms all nine summary records, exact ZIP download and one completed canonical
run frontier. The [cleanup receipt](../results/openrouter-language-naming-v3/cleanup-verification.json)
records removal of only the temporary owned lease; the runtime image and its
Nexus archive remain available.

## Frozen panel and protocol

Use the [frozen configuration](../experiments/openrouter-language-naming-v3/config.toml),
[protocol](../experiments/openrouter-language-naming-v3/PROTOCOL.md),
[plan](../results/openrouter-language-naming-v3/plan.json) and
[preregistration](../results/openrouter-language-naming-v3/preregistration/manifest.json).
The earlier `experiments/openrouter/models.toml` is historical smoke configuration,
not the current panel. `OPENROUTER_API_KEY` is read only in the parent process;
credentials are excluded from Docker environments and retained provider traces.

| Label | Requested model | Sole route | Quantization | Reasoning setting |
| --- | --- | --- | --- | --- |
| deepseek3 | deepseek/deepseek-chat-v3-0324 | siliconflow/fp8 | FP8 | Unspecified |
| qwen14 | qwen/qwen3-14b | deepinfra/fp8 | FP8 | Explicit `none` |
| qwen32 | qwen/qwen3-32b | deepinfra/fp8 | FP8 | Explicit `none` |
| mistral24 | mistralai/mistral-small-3.2-24b-instruct | venice/fp8 | FP8 | Unspecified |

All use `https://openrouter.ai/api/v1/responses`, require supported parameters and
disable host/model fallback. Unspecified modes do not establish equal compute;
served weights and provider-added context are unattested, and tokenizers differ.
Each selected configuration qualified by natively reading, editing and executing
a source file to an independent marker. DeepSeek's stricter final-chat formatting
failure remains retained separately from its correct source/execution control.
Qualification tests the instrument, not benchmark performance or general reliability.

The public tool accepts one complete POSIX command. The host executes it literally
inside networkless Docker; it does not repair arguments or parse textual tool
markup. Public context excludes architectural guides, skills, gold source and hidden
tests. Models have 12 turns, a nominal 240-second implementation budget, 24,000
reported tokens and an 8,192-output-token cap narrowed by the remaining budget;
tools have 20 seconds, capture is 8,192 bytes and grading has 10 seconds. Frozen
parallelism is eight and seed is 20261108. These are configured limits, subject to
the timeout limitation below.

Existing `Grade.success` is primary and distinct from normally completed plus
correct. Reports retain all 960 denominators, operational statuses, unchanged
sources, complete wrong outputs, execution/partial-output failures and separate
feature/regression check counts. Starters can pass many checks without implementing
the feature. Cases are unchanged GPT-authored development data; ten constructed
tasks are the sampling units. This is not independent confirmation or a universal
language ranking. Prior GPT screens remain historical evidence in the README.

## Interrupted cohorts and runtime recovery

V1 stopped at five recorded/955 pending after interface and provider/control
failures. Its [interrupted archive verification](../results/openrouter-language-naming-v1/interrupted-archive/verification.json)
retains all original outcomes. Revised command semantics and explicit endpoint/mode
qualification preceded V2; Llama native-call failures and Mistral/DeepInfra HTTP 429
controls remain separate diagnostics. Venice is an explicit new route, not a fallback.

V2 stopped at 137 recorded/823 pending when user-confirmed parallel machine cleanup
removed its frozen `e9e1bf...` image and build cache during active work. All original
grades and eight infrastructure errors remain in its
[verified interrupted archive](../results/openrouter-language-naming-v2/completion/schema-correction/verification.json).
No V1/V2 attempt is retried, repaired, regraded or pooled into V3.

The rebuilt image has a different immutable identity,
`sha256:7b289f017a9fcda2558f36ddfc2676858ecd6d0612f88d0319b4a3f0b51f2e81`.
V3 therefore restarts the entire 960-slot population, independent of prior outcomes.
The runtime's 80 reference variants, 480 unit tests and 20 Docker integrations pass;
four saved engineering marker programs also pass on the replacement runtime.
These are environment checks, not new model generations or secondary grading.
See the [runtime receipt](../results/openrouter-language-naming-v3/runtime.json) and
[recovery verification](../results/runtime-recovery-20261107/verification.json).

The actual 307,930,192-byte Docker image gzip is stored in Nexus artifact
`langbench-runtime-image-3ebbc7da0ab569d5f9468ad1-evidence`; uploaded/downloaded bytes,
image configuration and Docker load were verified. During execution, a running labelled lease,
`langbench-evals-runtime-lease-20261107`, kept the image in use against ordinary
pruning. Before each batch, the driver checked the exact image and running lease
with 15-second inspection deadlines. Forced removal can still interrupt work;
explicit resume requires the same archived image, closed previous invocations and
unchanged plan, driver and original spend baseline.

## Admission, accounting and operational limits

At most 32 frozen slots are admitted per invocation. The driver preserves isolated
provider failures and may continue only previously unattempted slots after the
active batch drains. It stops on infrastructure/preflight/no-progress failure or
an all-provider-error batch spanning at least two model IDs. There are no automatic
HTTP generation retries, recorded-attempt retries or code repairs.

Before each batch, a read-only OpenRouter key-usage observation is compared with
the byte-exact original V2 baseline. A USD 10 increase stops new admissions; the
budget is not reset for V3. This includes earlier work and possibly other consumers
or delayed billing. Active batches and billing lag can overshoot, so this is an
admission proxy, not a hard wallet cap or an allocated cohort/model invoice.
Unavailable, nonfinite or decreasing observations stop admissions. Account limits
are unchanged. Reported per-response `usage.cost` is retained separately as a
Decimal subtotal, including charge-bearing failures; missing costs stay unknown.
Configured-price zero estimates do not establish zero actual spend. Token totals
remain lower bounds where accounting is incomplete; durations do not equal compute.

Laptop sleep coincided with eight first-batch ReadTimeout outcomes; saved power
events and the incident record remain operational evidence. Subsequent Venice
`invalid_prompt` envelopes and a DeepSeek ConnectError are also preserved. None of
these observations establishes a provider-wide outage or semantic language failure.

The nominal 240 seconds is not a strict total request deadline. HTTPX timeouts
bound individual network operations; a read timeout bounds waiting for a data
chunk. The frozen runner checks its budget between turns. One retained DeepSeek
provider-error attempt took 348.63 seconds; the delay's cause is not established,
and no keep-alive traffic is claimed. See the
[timeout observation](../results/openrouter-language-naming-v3/timeout-observation.json)
and [HTTPX timeout documentation](https://www.python-httpx.org/advanced/timeouts/).
The reported-token budget is also an admission check between turns: input usage
is reported after the request. Ninety attempts exceeded the nominal 24,000-token
budget, with a maximum known subtotal of 30,170. These overruns remain explicit in
the [operational summary](../results/openrouter-language-naming-v3/reporting/final/operational-summary.json).
The frozen harness and grades remain unchanged.

Early connectivity smokes and their HTTP 404, decoder/metadata and Qwen truncation
failures remain in `results/openrouter-compatibility-v1`, `-v2`, `-v3` and
`results/openrouter-panel-compatibility`. Their captured 3,986-token/$0.00049903
subtotal is incomplete engineering expenditure, not benchmark performance. See
[Responses API](https://openrouter.ai/docs/api/reference/responses/overview) and
[routing controls](https://openrouter.ai/docs/guides/routing/provider-selection).
