# Prospective continuation amendment

This amendment completes the original 1,920 logical slots through explicit
execution epochs. It preserves task, model, language, representation, repetition,
runtime, compiler and budget definitions from [domain-cross-v2](domain-cross-v2.md).
It is an operational transport repair, not a new case population or another
semantic attempt at a failed solution. New execution is prohibited until its
source, mapping, restoration approvals, validation and metrics are registered.

## Why an amendment is needed

The original epoch stopped with 443 recorded and graded results, five unfinished
checkpoints and 1,472 unstarted slots. A DeepSeek response reported `status=failed`,
`error.code=server_error` and `Network connection lost.` Its only output was the
three-character text `The`. That response was not normalized into an accepted
turn, did not enter the conversation and caused no tool action. The implementation
treated every nonempty failed output as a permanent blocker, despite the known
transient server error. The collector then cancelled its other active sessions.

The old epoch remains immutable. Its 443 attempt archives and definition passed
the independent partial audit. All results, checkpoints, unaccepted output,
request expenditure and unknown charges remain evidence. Its recorded subset is
not filtered by correctness, normal completion, source changes or resource use.

## Logical slots and execution records

A normally frozen child execution plan supplies the current source identity and
new physical execution IDs. A separate continuation manifest maps each child slot
to the same original `(variant, model, repetition)` factor tuple:

- 443 slots retain their actual original result IDs, grades and archive bytes.
- Five slots continue approved unfinished conversations under the new epoch.
- 1,472 slots start their first conversation under the new epoch.

Every logical slot must occur exactly once. Retained observations are references,
never copied or relabeled as newly executed `AttemptResult` files. A terminal
incorrect, exhausted or truncated result is retained just like a correct one.
Only unfinished slots can carry a restoration. A slot cannot be both retained and
restored, and no retained slot can reach the executor.

The manifest verifies matching catalog/runtime identities, exact factor coverage,
model/request settings, budgets, interaction, compiler completion policy,
repetition count and seed. The child name and harness source identity differ.
Every parent result/checkpoint/archive is bound by exact bytes and provenance.
The parent source is verified from its archived definition rather than falsely
compared with the newer source on disk.

## Preacceptance provider recovery

A failed response with a known retryable infrastructure error can be quarantined
and the identical request retried even when it contains partial output. The whole
failed output is retained as evidence and discarded from model replay. It is
never repaired, appended as assistant context, normalized into an accepted turn,
or executed as a tool call. This applies to partial native calls as well as prose.
All available raw usage and charges remain counted.

Unknown/nonretryable failures still require inspection. Ordinary successful
responses, refusals and output-budget truncation are not given semantic retries.
The existing jitter, Retry-After, shared-route admission and until-success policy
remain in force. No provider/model fallback is introduced.

## Restoring the five conversations

Read-only inspection verified all 14 previously executed tool calls, their saved
results, the caller-visible next requests, public-file hashes and residual
budgets. Three conversations only listed/read files; two changed their designated
solution file. No executed command requires another persistent work file.
Temporary files and shell/process state were already disposable between tool calls.
This is logical workspace restoration, not a physical process snapshot.

Restoration preserves every captured public file, including the existing Python
syntax error. No operator fixes a candidate, promotes an unaccepted correction,
or replays an old command. A late successful response captured after cancellation
is retained but retired; the original accepted prefix is continued with the
identical pending request instead of receiving a free accepted answer.

The provider restore input is a complete ready-to-dispatch request. Last tool
feedback is seeded exactly once, without duplicating the initial prompt or a tool
result. The first emitted request must equal the approved recorded/reconstructed
request before any network dispatch. Hash, context, compatibility or workspace
failure stops before new paid work.

Accepted turns, tool records, compiler checks, known token counters and consumed
active/infrastructure durations carry forward. The original 12-turn, token and
active-time limits are not reset. New generation, tools and compiler checks spend
the remaining budget. New source revisions receive the same deterministic
compiler gate; hidden grading occurs once on the eventual final source. The
operator repair gap is separately disclosed, and overall wall time includes it.

The child attempt retains a `restoration.json` receipt with its parent checkpoint,
source epoch, request/prefix hashes and carried state. Its cumulative request trace
preserves the original structured prefix without mutation and appends new requests.
Original parent files remain unchanged. Source and request provenance explicitly
distinguish the two epochs.

## Accounting, analysis and evidence

Combined accounting sums retained parent observations and the new execution
observations. The five continued traces already contain their old prefixes; those
original pending traces are not added a second time. Identical payloads dispatched
twice are two requests, whereas a copied prefix is the same historical dispatch.
Failed partial output and retired cancellation responses retain their original
usage and charges. Missing values remain unavailable.

The original key-wide spending baseline and USD 10 increase guard remain unchanged.
The separately stored one-request throttle diagnostic stays outside logical eval
slots and their primary expenditure; its unknown charge is not assumed free.

The combined report preserves actual observation IDs and a separate slot/source
lineage table. It still contains 64 groups of 30 scheduled logical attempts and
640 task cells of three repetitions. Paired comparisons match task, model and
repetition; unrelated domains are never paired. The report discloses retained,
continued and fresh counts and source epochs. It does not claim execution under
one unchanged harness implementation or independent confirmation from these
development cases.

Before trusting completion, the audit must verify both frozen definitions,
retained archives, checkpoint provenance, context/budget continuity, absence of
tool replay, request retirement, cumulative accounting and every new final archive.
Model responses, programs and graders are not rerun for auditing. All metrics and
figures remain descriptive, with the previously stated capture/selection limits.
