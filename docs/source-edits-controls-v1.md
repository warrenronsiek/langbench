# Prospective large-module edit-transport controls

This is an engineering compatibility check of a new instrument, not an LLM
hardness calibration or a comparison of programming languages. It must be frozen,
reviewed and registered before the first native implementer request. No native
requests have been made during preparation. The isolated development copy retains
an explicitly provisional plan; the actual plan must be frozen after the reviewed
harness is merged with the final runtime build recipe. A later runtime-v6 experiment needs
its own frozen feature contract, cases, reference and preregistration.

The population is eight conversations: one trivial change in each of Python,
JavaScript, Rust and C, crossed with exact Terra and Luna model IDs at medium
reasoning, with one conversation per cell. The Codex CLI version and executable
digest, immutable runtime image, full catalog and harness digest, deterministic
ordering and budgets are frozen in the plan. The new runtime is
`sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754`.
It contains Python 3.13.5, Node 20.19.2, Rust 1.85.1 and GCC 14.2.0; C11 and Rust 2021
build commands remain exactly those of the frozen assembled baseline.

Every editable starter consists of the exact frozen runtime-v6 baseline bytes,
followed by a small `transport_control` function that currently returns its integer
argument. Its requested change is to return argument+1 for a bounded integer.
The fixed runner routes mode9 to that endpoint. All 64 inherited mode0/mode1
cases are preserved as regressions; eight new bounded-integer cases and three
public examples check the trivial extension. The author, source-prefix digests
and exact public packets are retained. Reference code and evaluator cases stay
outside implementer context. There is no padding or hidden feature helper.

The untouched v2 controls could be reused as small-source schema checks under
this transport, but they do not reproduce the intended large initial module.
These fresh controls therefore use the actual frozen large baseline. The public
API documents and module are those of that baseline, with a small control endpoint
and explicit toolchain document; the future feature request will differ. Success
here establishes neither that the future feature is easy nor that all context
effects have been eliminated.

The interaction is `source-edits`, with one fixed editable module, no model tools
and no API-key fallback. Each answer must be an object containing only `edits`.
Its ordered old/new exact text anchors each match exactly once against the source
resulting from earlier edits. The entire revision validates before atomic write.
The final source must be valid UTF8 and at most 262144 bytes. Empty edits are valid
and preserve the current module. Every valid answer receives public-only build
and execution feedback; the initial packet contains the full known source, and
later feedback identifies its exact digest. Full reconstructed source remains
saved for every applied round. No hidden feedback reaches the conversation.

Each conversation has three rounds, 600 seconds, 360000 reported tokens and the
provider-default output cap. A public pass does not end it early; an unchanged
correct program may be delivered by empty edits in rounds 2 and 3. The combined
runtime stdout/stderr cap is explicitly 1048576 bytes. Its old default is unchanged
for other experiments. The fixed plan explicitly permits30seconds for each complete
program stream, retaining the historical10second default for older plans. This
headroom matches the prospective runtime-v6 policy, chosen after a correct gold
stream approached the old deadline and before any implementing-model call.
Cached history and reported tokens remain distinct from
unavailable dollar accounting; subscription calls are not assigned invented API
costs. This instrument is different from complete-source V5 revision delivery.

All eight scheduled outcomes are retained, including refusal, provider, budget,
anchor, compilation, execution and grading failures. There are no outer retries
or replacement conversations. One request per round is permitted within the
frozen three-round conversation. Reservations and attempt files are exclusive,
and normal resume may run only still-pending scheduled attempts.

The predeclared engineering gate requires all eight attempts to complete with
correct full hidden grades, exactly three returned and applied revisions each,
zero model tool calls, and an independent successful exact replay of all 24
applications or no-ops, binding every raw answer, prompt, reconstructed byte
sequence, digest, public grade and final submission. Any missing or inconsistent
evidence fails the gate; failed outcomes remain in the denominator. A control
failure triggers instrument diagnosis and a new prospective revision if needed,
not a hidden repair, rerun or exclusion. The generic descriptive report is
retained alongside the independent replay audit. An audit pass by itself measures
evidence consistency, not correctness; the eight grade successes are also required.

Preparation commands (trusted generators and Docker QA only):

```sh
uv run python catalogs/edit-controls-v1/author.py --check
uv run langbench --tasks catalogs/edit-controls-v1 verify --image sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754 --runtime-output-bytes 1048576 --program-seconds 30 --output RESULTS/fixtures.json
uv run langbench --tasks catalogs/edit-controls-v1 freeze experiments/source-edits-controls-v1/config.toml --image sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754 --output results/source-edits-controls-v1/plan.json
uv run langbench --tasks catalogs/edit-controls-v1 matrix results/source-edits-controls-v1/plan.json
```

After explicit preregistration review, the existing register/preflight/run CLI
can use that plan. No call is authorized merely by preparing these files.
Afterward, retain the complete report and run:

```sh
uv run langbench --tasks catalogs/edit-controls-v1 audit-edits results/source-edits-controls-v1/plan.json RESULTS/attempts --output RESULTS/edit-replay.json
uv run langbench report results/source-edits-controls-v1/plan.json RESULTS/attempts --format json
```

No cross-cohort success comparison is claimed. These eight controls have a trivial
endpoint change, one repetition per model/language, a changed runtime, larger
explicit output cap, a new response transport and a different token budget from
early source controls. They are a compatibility gate for subsequent data collection.
