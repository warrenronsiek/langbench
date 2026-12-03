# V12 prospective correlated-query difficulty screen

V10 produced36/36 successes and V11 produced3/3 successes, including every
hidden feature check. Both are rejected and retained unchanged. V12 changes the
work from a single isolated algorithm to adding nested correlation to a working
relational compiler. Difficulty remains a hypothesis until this screen runs.

The implementing instrument is three fresh saved-login Codex conversations with
`gpt-6.1-terra`, medium reasoning, CLI0.162.1, SHA
`74c6a6d263f40d65f99c27a815275f5b4ed0bcc2baecc396b4cf3255498bdfc0`.
There is one variant, `correlated-query/python/descriptive`, three repetitions,
parallelism4 and seed20261107. Each conversation receives the same pristine
public program and examples; it cannot access another conversation. No API key,
alternate model/provider, outer retry or continuation of an old conversation is
used. Actual requested/returned labels and provider-resolved identity availability
remain evidence; a requested label does not attest otherwise unavailable identity.

Resources stay at60 turns,1200 seconds,720000 reported tokens, provider-default
response length,90 seconds per tool,30 seconds for the whole grading stream,
1MiB capture,262144 source bytes,1CPU/768MiB and40-second build. The pinned image
is `sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754`.
Compilation/execution occurs only in Docker; tooling is validated before calls.

The exact public language is held in
`results/difficulty-v12-development/spec/HOLD.json`. A complete uncorrelated
compiler and fixed nullable bag algebra are supplied. The implementer edits only
`solution.py`. A worker receives schema and query, without database rows; the
fixed caller serializes its closed target plan and executes that plan in its own
pristine runtime against multiple databases. The backend has no per-row source
query, callback, outer-reference or Apply operation. Any exact strategy within
its existing algebra is allowed, including complete rewrites. Plan spelling is
unobserved. No engineering styleguide or architectural skill enters the specimen.

There are80 hidden feature requests,16 retained baseline requests and8 public
feature examples. Each request contains one to five databases, with exact bag
results for each. Eight feature families cover domain/bag restoration, empty
groups, nullable membership, subqueries in join predicates, nested alias
shadowing, subqueries in aggregate arguments, grouped correlation and
UNION/DISTINCT. Each has ten hidden variants chosen before expected derivation.
These are related cases of one compiler feature, not independent application
domains or80 independent implementation tasks.

All104 unique requests were held input-only before derivation. A trusted source
JSON-to-SQL translator evaluates them with in-memory SQLite, independently of
the target compiler/interpreter. It alpha-renames identifiers, anchors aggregates
to their own query scope and handles explicit empty global groups. The original
translator failed one hand control; its source/HOLD/first failure are preserved,
and a separately held V2 fixed that issue before official derivation. All19
root hand controls and a separate author's19 controls pass. An independent
static audit checks source scopes, grouped-frame masking, limits and structural
proofs that every scalar invocation has at most one row, including unused
branches. SQLite's first-row behavior for multirow scalar queries is not used
to establish that promise. Exact first expectations cover504 database evaluations
and were held before any native compiler output was read. Native truth agreement,
portable API/ownership and substantial execution headroom are required before calls.

Primary required output is the fixed caller's complete canonical bag vector;
behavioral correctness compares bags with duplicate multiplicity, independent of
raw plan or JSON spelling. A complete valid result with wrong bags is a semantic
failure. Missing/malformed output, compiler exceptions, unsupported placeholders,
invalid plans and generated execution failures are retained separately and cannot
supply a semantic witness. They are not relabeled as infrastructure failures.
Terminal provider/delivery/toolchain failures veto screen admission.

Positive witness eligibility is fixed before calls. A feature request must have
contrasting database bags, differ from every applicable scalar-NULL/0/1,
EXISTS-0/1 and IN-NULL/0/1 constant surrogate, and differ from at least one
outer-reference-NULL/0 erasure surrogate. This rule marks76 hidden and7 public
requests; only hidden feature successes contribute to admission. Its purpose is
to exclude trivial fallback positives. A correct case is not evidence that the
implementation uses any particular algorithm. Mutants and expected results do
not enter solver context.

The screen admits further development only when all three scheduled attempts
are recorded, graded and identity/context/accounting validated, there are zero
terminal operational failures, both required-output and behavioral full-program
successes are1..2 out of3, and at least one changed completed normally exited
submission emits complete semantic results for all96 hidden requests, has a
genuine feature bag disagreement and correctly solves at least one eligible
hidden feature request in that same submission. All3 correct is another ceiling;
all3 failed is a floor. Partial case/family scores remain visible diagnostics;
they never override these prospective gates. This small development filter is
not a success-rate estimate or a statistical power calculation.

Definitions and construction evidence must be stored and read back in Nexus
before primary calls. Preserve all three raw attempts, source, tools, provider
traces, final execution and one frozen analysis, including unknown usage. Known
tokens are a lower bound, not invented complete accounting or zero-dollar API
usage. One authoritative analyzer invocation follows closure; no repair, score
selection, regrade or post-result eligibility change is allowed. Download and
verify all attempt archives. A separate stronger judge may explain outcomes but
cannot change executable truth or primary admission.

If admitted, a later language comparison needs independently verified ports,
fresh inputs, conversations and its own preregistration. Never pool these three
screen conversations into it. Rejection does not justify a language ranking.
