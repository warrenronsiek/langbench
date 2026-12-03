---
feature: providers
---

The Responses `edit_workspace` purpose exposes `list_files`, `read_file`,
`write_solution` and `replace_text`. File operation arguments are validated against
the advertised schema and retained as exact JSON in the normalized call record.
The same purpose and tool definitions serve both feedback policies. The executor
selects a file operation rather than a shell. Invalid calls use the existing
recovery-safe rejection protocol.

Provider sessions translate explicit model transports into typed turns and preserve usage.
They keep protocol details out of the experiment lifecycle.

`Purpose.SUBMIT_EDITS` is a prospective tool-free structured source-edit purpose,
distinct from complete-source submission. Its strict schema allows only an `edits`
array of exact nonempty `old` strings and `new` strings. Codex receives that schema
on each turn and keeps the same empty tool/environment surface and verified saved
ChatGPT authentication. Direct API transports use their existing selected route
with the edit schema; no transport substitutes or falls back to an API. Complete
source prompts/schemas and existing transports retain their prior bytes/behavior.

```mermaid
flowchart LR
  A[Explicit model configuration] --> B[Provider session]
  C[Prompt or tool results] --> B
  B --> D[Responses or Messages HTTP API]
  B --> I[Codex app-server with saved ChatGPT login]
  I --> F
  I --> H
  D --> E[Validate envelope]
  E --> F[Typed text calls usage and stop reason]
  E --> G[Opaque replay history]
  E --> H[Raw accounting trace without headers]
```

`ProviderSession.turn` is the entry point. It supports OpenAI Responses and Anthropic
Messages, without choosing a model or inventing provider-specific defaults such as
temperature. The model ID, endpoint override, reasoning/effort setting, environment
variable for credentials, and optional price schedule belong to `ModelConfig`.
An API key enters only the parent process HTTP headers. Error messages contain
status codes or exception classes, never remote bodies or credentials.

## Direct API routes

Implementer sessions expose one shell tool running through the execution feature.
Judge sessions use separate instructions and no tools. Opaque response blocks are
retained for replay, including encrypted Responses reasoning and signed Messages
blocks. Tool arguments decode into bounded `ShellInput`; malformed calls produce
a tool error without running a command. Legacy sessions (`recovery = None`) do not
automatically retry HTTP failures. Prospective recovery sessions use the explicit
policy below; every potentially billed request remains observable.

`Usage.input` includes cached reads and writes. Responses already includes cached
input and reasoning output in its totals. Anthropic cache reads/writes are added to
its uncached input count. Reasoning tokens are a subset of output, never added again.
Missing usage remains `None`. Unknown cached breakdown prevents calculating an
exact configured-price estimate. Price schedules are supplied explicitly, dated,
and distinguish uncached, cached, cache-write, and output prices. These are estimates,
not invoices; this pilot has no separately billed server tools.

Responses cache-write tokens are a subset of its inclusive input total and use the
separate configured cache-write price. Each attempted HTTP request enters the trace
before dispatch, including requests that fail before a turn can be decoded. Traces
retain status codes or transport exception classes without HTTP headers, remote
error bodies, or exception messages. Successful JSON bodies remain available even
when envelope validation fails. An invalid non-JSON body is deliberately omitted.

Each turn preserves the provider's raw stop value and any incomplete reason, along
with a normalized termination: complete, tool use, truncation, refusal, or provider
error. Responses refusal blocks and content filtering are refusals; output/context
limits are truncations. An unexpected or failed terminal envelope is a provider
error. A truncated tool call is recorded but never executed.

Provider response/request envelopes are the named dynamic JSON boundary. Domain
callers receive `Turn`, `ToolCall`, and `Usage`. Unit tests use mock HTTP transports
to verify replay, normalization, credential-safe failures, and unknown accounting.
Live service compatibility must be checked with the exact selected models before
freezing a paid experiment.

`check_access` uses the read-only model metadata endpoint to test each configured
provider/model and distinguish absent credentials, rejected access, unavailable model,
rate limiting, and transport/service errors. Reports include timestamps, requested and
resolved IDs, and HTTP status; no headers, keys, or remote error bodies are retained.
This preflight does not generate a model response or substitute a different model.

Protocol references:

- [Responses function calling](https://developers.openai.com/api/docs/guides/function-calling)
- [Responses API](https://developers.openai.com/api/reference/python/resources/responses/methods/create)
- [Claude client tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)
- [Claude cache accounting](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)


## Managed Codex subscription transport

`provider = "codex"` selects a separate transport. Official documentation describes
[ChatGPT subscription authentication](https://learn.chatgpt.com/docs/auth),
[saved authentication for non-interactive work](https://learn.chatgpt.com/docs/non-interactive-mode),
and the [app-server protocol](https://learn.chatgpt.com/docs/app-server).

`CodexSession` drives a private, version-and-binary-digest-pinned app-server process
through stdio. Construction performs no I/O; `preflight` inspects the runtime and
managed ChatGPT authentication before inference. The child receives an allowlisted
process environment, an isolated temporary cwd, and explicit OpenAI provider selection.
It never receives API credentials from the parent environment. Codex manages its own
stored login; LangBench does not read or copy authentication files.

User configuration remains an app-server input. An initial metadata-only process
discovers configured MCP and skill names. A replacement process explicitly disables
each, and thread-bound metadata must show every MCP entry disabled with zero tools,
zero enabled skills, zero instruction-source paths, and zero workspace roots. Disabled
metadata descriptors may remain listed. These management responses are not solver
context. The thread and every model turn explicitly use `environments: []`; native
execution is unavailable by that protocol contract. Unexpected native item events,
unknown client requests, model substitutions, and rerouting fail the attempt. Event
detection is additional evidence, not a substitute for disabling environment access.

Only the dynamic `langbench_shell` tool is supplied to implementers. The client yields
its validated arguments to the existing runner, which executes them through Docker,
and later resolves the pending JSON-RPC request. Judge sessions supply no dynamic
tools. The default service tier and configured reasoning effort are explicit. The
transport preserves application RPC requests and events while omitting account
notifications, remote error bodies, and raw stderr. Startup metadata is retained as a
sanitized suppression summary. `close` terminates children and removes temporary files;
cleanup problems remain disclosed without replacing the attempt outcome.

The trusted internal dispatcher requires `features.code_mode_host = true` for dynamic
tools. Model-visible code mode remains disabled with `features.code_mode = false`;
these are distinct controls. Pinned CLI 0.162.1 rejects the unrelated
`code_mode.enabled` configuration key, so it must not be used as an isolation claim.
Native execution remains disabled through empty environments and the restricted tool
surface. The runtime is pinned to version and executable digest; default service tier
is recorded alongside the configured reasoning effort.

The Codex harness can add context and issue internal requests, retries, or compaction.
RPC evidence is not an exact capture of provider HTTP requests or all model-visible
instructions. A separate frozen plan identifies this environment; it is not silently
substituted into an HTTP experiment. Account metadata and model catalogs do not prove
inference entitlement; separate, clearly labeled engineering smokes establish actual
connectivity without becoming benchmark observations.

Live no-tools smokes for Terra, Luna, and Sol completed using saved ChatGPT auth with
zero instruction-source paths, zero enabled skills, zero workspace roots, and all MCP
entries disabled with zero tools. Proofs are retained under
`results/codex-compatibility/*-no-tools.json`. Each trivial prompt still reported 4,017
input tokens, demonstrating additional Codex context. They do not validate dynamic-tool
execution. Failed engineering probes exposed nullable MCP-status responses and the
need for the internal dispatcher; their retained proofs are not benchmark observations.
The successful `results/codex-compatibility/terra-docker-roundtrip-v4/proof.json`
records one actual dynamic shell call, Docker-only program execution, independent
stdout `42` with exit code 0, and final `DONE`; its RPC evidence contains no native
execution or rerouting events. It reports 8,501 cumulative tokens once after a tool
pause with no usage yet available. This validates the engineering transport, not a
benchmark task. The separate cohort is frozen, preregistered, and keyless-preflight
ready; all final harness checks passed and the 480-attempt study completed. Its
outcomes are documented separately from these engineering compatibility smokes.

Codex has no supported per-response output-token cap in this protocol. Its budget
must explicitly use `provider-default`. Token notifications describe cumulative
thread usage rather than the runner's external tool-turn boundaries. Intermediate
turns retain the latest `cumulative_tokens` progress counter when available; a final
usage observation is emitted once. Budgets and reported lower bounds take the larger
of summed emitted usage and the maximum progress counter, never their sum. Counters
can arrive late. Missing per-request accounting
leaves complete attempt totals unknown, while reported lower bounds remain available.
Subscription expenditure is unavailable in dollars, not an invented zero or API-price
estimate. Authentication, quota, deadline, and transport failures remain explicit.

## OpenRouter pinned routing

Responses sessions can select the explicit endpoint
`https://openrouter.ai/api/v1/responses` with an `openrouter` routing configuration.
It requires exactly one endpoint slug in `only`, disables fallbacks, requires
parameter support and optionally constrains quantization. Routing is included on
every request, including replay. These controls cannot be attached to another
transport or URL. Credentials default to `OPENROUTER_API_KEY` and stay in parent
HTTP headers. Existing transports without this configuration retain their behavior.
The model ID and host are distinct configuration identities; live endpoint metadata
and smoke outcomes must be captured before an experiment. Metadata availability
is not proof that tools or replay work. No previous frozen run is modified.

See [OpenRouter routing](https://openrouter.ai/docs/guides/routing/provider-selection)
and [Responses API](https://openrouter.ai/docs/api/reference/responses/overview).

OpenRouter requests omit the OpenAI-specific encrypted-reasoning include hint and
parallel-call preference; returned opaque items are still retained for replay.
Every returned tool call uses the normal sequential Docker execution boundary.

OpenRouter metadata preflight uses `/models/{author}/{model}/endpoints`, preserves
the author/model path separator and decodes
the nested `data.id` response. Other providers retain their prior URL and envelope.


OpenRouter implementers receive a one-field shell tool: `command` is the complete
POSIX command with arguments. Standard input is supplied with shell pipelines or
here-documents. The internal shell-input type defaults missing stdin to empty;
other transports retain the original two-field tool declaration. This removes an
observed ambiguity in which small models sent filenames as stdin to bare `cat`,
received the filename back and never inspected the task. Requests and returned
commands remain unmodified in the evidence; the host never guesses or repairs
arguments. A new frozen plan is required after this tool-interface revision.


## Prospective infrastructure recovery

`ModelConfig.recovery` is an optional typed `RecoveryPolicy`. Existing configurations
leave it absent and retain their old failure behavior. A new frozen configuration
can explicitly select `strategy = "until-success"`, initial and maximum backoff
seconds, per-route parallelism and request-operation timeout seconds. Defaults are
2-second initial backoff, a 60-second cap, two concurrent requests per pinned route
and a 60-second operation timeout. The backoff cap must be at least the initial
backoff. All values are positive and finite; there is no retry-count ceiling.
Codex configurations cannot select this HTTP-specific policy.

`ProviderRecovery.post` owns route admission, HTTP dispatch, failure classification,
backoff and safe evidence capture. Sessions sharing the same endpoint and pinned
host share concurrency and cooldown, including different models on that host.
Unpinned direct-API sessions use their model as the route key. Transient HTTP 429
and 5xx responses, network/timeouts and explicitly transient failed envelopes
retry the identical request. Exponential equal jitter is capped, while a valid
`Retry-After` seconds or HTTP-date hint can require a longer wait. Success resets
the route's failure streak. A request never switches model, provider or precision.

A known retryable failed envelope is quarantined in its entirety, including any
partial prose, native tool calls or vendor-shaped output. Its raw envelope and
usage stay in the trace, but none of its output is normalized, appended to replay,
repaired or executed. The identical request retries before the accepted-response
boundary. This closes the observed `failed/server_error` plus `The` fragment path;
nonempty output alone is not evidence that an exchange was accepted.

A nonretryable or unknown error such as `invalid_prompt`, HTTP 4xx other than 429,
invalid JSON or an unsupported response protocol raises
`ProviderBlocked`, separately from legacy `ProviderError`. The caller retains an
infrastructure-pending attempt for repair rather than recording a semantic failure.
No partial assistant response is accepted or handed out as commands. Retries never
replay an already-executed tool command or give a new chance after an accepted wrong
solution. Refusal and truncation remain model outcomes, not infrastructure retries.

The optional `trace_path` persists the complete request trace before each dispatch
and after each failure/backoff decision, so a long outage or cancellation does not
leave failed requests only in memory. Each request remains one trace row, with safe
status/exception data, planned recovery delay and actual route-wait duration. Only
parsed numeric `Retry-After` is retained; other headers, HTTP error bodies, credential
values and transport exception messages are omitted. Raw HTTP-200 JSON remains
available under the existing replay-evidence boundary. Missing charges and tokens
on failed requests stay unavailable, never an invented zero.

`Turn.infrastructure_seconds` excludes failed HTTP exchanges, cooldown and queue
waits from the solver's active implementation clock; retries do not consume model
turns. Successful model generation still consumes that clock. `ProviderBlocked`
retains its elapsed infrastructure time. `close()` sets cooperative cancellation;
it prevents later requests and prevents accepting an in-flight response after
cancellation. The caller still owns the HTTP client and must close active sessions
when stopping a run. This does not instantly abort an active synchronous network
operation. HTTPX timeouts limit network-operation inactivity, not a strict total
wall-clock deadline; no abandoned worker-thread deadline is claimed. Monetary
admission guards must also remain active while an attempt is recovering.

The new mode also fixes observed poisoned replay after malformed native arguments.
The raw response and rejected call remain in evidence. Invalid tool calls become
explicit assistant text quoting the exact invalid arguments as unexecuted output;
their matching host validation feedback becomes ordinary user text. They are never
echoed as malformed native `function_call` blocks or orphan `function_call_output`
items, and no valid JSON prefix is extracted or executed. Valid native calls and
legacy replay are unchanged. This closes the concrete Venice `Extra data` path
without changing code correctness or pretending the malformed call succeeded.

Focused tests exercise five consecutive failures followed by success, numeric/date
retry hints, durable credential-safe traces, whole failed-envelope quarantine,
cancellation before a late tool call, shared pinned-host concurrency and the
malformed-call/validation-feedback two-turn regression. Synthetic HTTP transports
and clocks replace external services; no model or specimen executes in these tests.

## Explicit provider continuation

`ProviderResumeState` in `providers.api` contains a full ready-to-dispatch `request`
and a tuple of structured raw `trace` rows. `providers.session.resume_session`
accepts `(config, api_key, client, purpose, state, trace_path=None)` and returns the
normal session protocol. `create_session` also accepts the optional typed `resume`
state. Restoration requires native Responses, explicit infrastructure recovery and
the implementation purpose; Anthropic, Codex and assessment/source transports are
not restored through this boundary.

The adapter deep-copies the approved request's complete native input and raw trace
prefix. Last tool feedback and the initial prompt are already present exactly once.
The first `turn` must receive an empty prompt and tool-result tuple. It regenerates
the whole payload from the configured model, routing, instructions, tool schema and
output limit, and rejects any difference from the approved pending request before
HTTP dispatch. Duplicated feedback also blocks before dispatch. No caller writes a
session's private attributes. With a trace destination, the copied prefix is durable
before the next request is appended.

Old response rows are evidence only. An unaccepted failed fragment and a late
completed response retired after cancellation are neither normalized nor promoted
into an accepted turn, and their calls are never replayed. Their raw usage/charges
remain available in the cumulative trace; original prefix objects are not mutated.
New `Turn` usage and infrastructure seconds describe only the new exchange. The
caller carries prior accepted turns, tool records and consumed budgets separately.
The ordinary `SessionGroup` cancellation and session cleanup operations apply.

This provider operation does not reconstruct a workspace or authorize a continuation.
The versioned manifest and runner own parent/child identity, approved source/context
hashes, public-file restoration, response retirement, remaining resource limits and
avoiding duplicate prefix accounting. Fresh sessions and legacy configurations keep
their existing defaults. Synthetic tests exercise exact first-request equality,
retired responses, append-only prefix preservation, fresh infrastructure clocks,
pre-network mismatch rejection and group cancellation without paid model calls.

## Claude Code subscription transport

`provider = "claude-cli"` selects `ClaudeCliSession` for workspace editing.
Freeze the exact model ID, reasoning effort, Claude Code version, executable
SHA-256, and integer output-token budget. The CLI uses the saved first-party
Claude login from a restricted environment. Its auth preflight calls no model.

Each logical turn runs Claude Code in an empty directory without native tools,
MCP, user settings, or persistent session state. It sends the public transcript
and accepts one structured decision with bounded file requests. Each request
is decoded with the existing workspace schema. The experiment runner remains
the only writer and applies the same compiler gate as its other file-only
instrument. Claude Code's internal turn counter includes local structured-output
bookkeeping and varies with response fragments. The adapter identifies an actual
model response by its unique assistant message ID and verifies the selected model.

Trace evidence preserves the public transcript and CLI response events.
Require the pinned model, structured-output-only tool inventory, and first-party
route evidence. Reject subscription overage. Subscription quota waits until the reported reset
and retries the identical pending request. Waiting time stays outside the active
implementation budget, and every failed exchange remains in the trace. Usage includes cached input and cache writes. Claude Code's
USD estimates remain trace evidence. LangBench records billed USD as unknown.

[CLI reference](https://code.claude.com/docs/en/cli-reference) ·
[Claude Code output token setting](https://code.claude.com/docs/en/env-vars) ·
[Subscription usage](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan)

Malformed model tool requests receive deterministic rejection feedback and count
against the accepted turn budget. The adapter validates the served model and
capability inventory before returning those rejections. It records the native
request and usage even if Claude Code stops at its internal turn ceiling before
producing the expected structured output. Rejected requests execute no program
or file operation. The next turn receives their errors through the same bounded
file feedback path. This correction has a distinct source epoch and retains the
old transport-error observations as diagnostic evidence.
