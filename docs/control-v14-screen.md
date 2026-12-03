# V14 prospective demand and cardinality screen

V12 reached 3/3 on all 96 hidden checks. It remains rejected and archived.
V13 separately tested its three frozen programs on denser inputs; the reference
passed, but all three submitted programs hit plan/resource failures. That
diagnostic changes no V12 score and supplies no complete semantic counterexample.
V14 instead adds an observable semantic feature to the complete V12 compiler:
detect multirow scalar subqueries exactly when their values are demanded.

The complete language, API and checked backend are frozen by
`results/difficulty-v14-development/spec/HOLD.json`. Scalars can now return the
mathematical result CARDINALITY. CASE selects one branch; ordinary binaries,
including AND/OR, demand both operands. WHERE and HAVING can suppress subsequent
projection and aggregate arguments. EXISTS skips projection but demands all its
upstream phases and UNION arms. These explicit finite-language rules are not
delegated to a SQL optimizer. Correct mathematical faults are different from
compiler exceptions, invalid plans, missing output and resource failures.

A fresh compiler worker receives only schema and source query. The fixed parent
validates its serialized checked Program and executes it separately against each
provided database. Both target branches use the existing closed pure algebra;
the width-zero error relation faults if nonempty, otherwise the values relation
returns its bag. Any exact strategy is permitted. Only solution.py is editable.
The public baseline preserves the exact complete V12 compiler prefix and adds
an empty-error wrapper; it deliberately does not implement the new feature.
It passes every one of the 104 prior checks under the new fixed caller.

Run exactly three fresh saved-login Codex conversations using gpt-6.1-terra,
medium reasoning, CLI 0.162.1 and executable SHA
`74c6a6d263f40d65f99c27a815275f5b4ed0bcc2baecc396b4cf3255498bdfc0`.
The sole variant is demanded-cardinality/python/descriptive, three repetitions,
parallelism 4, execution-order seed 20261109. Use no API key, provider fallback,
alternate model, outer retry, manual repair or old conversation continuation.
Requested/returned model labels and unavailable independently resolved identity
are retained explicitly.

Keep 60 turns, 1200 seconds, 720000 reported tokens, provider-default responses,
90-second tools, 30-second whole-stream grading, 1 MiB capture, 262144 source
bytes, 40-second builds, one CPU and 768 MiB. The immutable runtime image is
`sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754`.
Every public/native/submitted program executes only in Docker. Toolchain health,
ordinary reference headroom and context isolation must pass before calls.

The held population has 80 hidden new feature requests, 16 actual retained
controls and 8 public examples. Eight feature families each have ten hidden
variants: scalar multiplicity, conditional demand, WHERE/projection order,
HAVING/SELECT order, empty aggregates, join phases, EXISTS demand and nested
membership. The controls are eight original baseline requests and eight prior
correlated requests, one per old family. Every request executes one compiled
program on several databases: 504 database results total. These are related
checks of one feature, not 80 independent implementation tasks.

All new inputs were held with expectations unset before derivation. The trusted
oracle directly evaluates source AST data using named row environments and
lists of actual group members. It imports no native compiler, target interpreter
or candidate. Its total fragment independently matched 128 prior SQLite checks.
Thirty root hand expectations and 34 separate-author expectations were held
before their oracle runs and all pass. An independent source/input audit verifies
phase demand, alias/group scopes, bounds and exact retained-case provenance.
SQLite does not define truth for the new fault-demand rules.

All 104 first expectations, including 87 expected CARDINALITY database results,
were held before reading native fixture output. The independently implemented
native compiler matched all 504 results on its first blind run, with no source
correction. It took 4.085 seconds and emitted 11088 bytes. Its largest checked
Program has 11256 nodes, depth 69 and 307838 bytes, below public limits of
100000 nodes, depth 256 and 32 MiB. Native/source independence is procedural in
a shared workspace with LLM authors; this is not a formal proof or human audit.

Primary required output is the complete canonical result vector. Each database
entry is a bag or exactly {"error":"CARDINALITY"}. Semantic comparison retains
duplicate multiplicity and accepts bag order independently of raw JSON spelling.
A wrong bag, missed mathematical fault or extra mathematical fault in a complete
valid vector is a semantic disagreement. Unsupported/error-phase markers,
unknown fault identities, malformed/partial output and failed execution are
incomplete evidence and cannot supply the hardness witness.

Before calls, positive eligibility is fixed to feature requests whose expected
vector contains both a CARDINALITY result and a nonempty successful bag. Exactly
45 hidden and 5 public requests qualify. A positive requires the entire vector
correct; always-fault, always-empty, NULL-only and unchanged prior compilers
cannot alone satisfy it. Only hidden feature positives contribute to admission.
The policy is specific to the new fault-detection feature, rather than V12's
constant-subquery sensitivity policy.

Admission requires all three recorded, graded and identity/context/accounting
validated attempts, exact frozen design, zero terminal operational failures,
1..2 full required-output successes and 1..2 full behavioral successes out of 3,
and at least one changed completed normally executing submission with complete
mathematical results for all 96 hidden requests, a genuine feature disagreement
and a correct eligible feature vector in that same submission. Three successes
reject as another ceiling; zero reject as a floor. Preserve partial case/family
counts as diagnostics without overriding the prospective gates. This is a small
development filter, not a rate estimate or language ranking.

Publish and verify definitions and construction evidence in Nexus before calls.
The full contract exceeds 16 KiB: unchanged production registration must use its
normal bounded record plus the exact literal full contract in the artifact.
Preserve input/source/manual holds, every construction failure/correction, all
three attempts, source, provider/tool evidence, one authoritative held analysis
and exact downloaded archives. Known tokens are lower bounds; unavailable full
usage and subscription USD remain unknown. A separate stronger judge may explain
failures but never changes executable truth or admission. Any later language
comparison needs new ports, inputs, conversations and its own preregistration;
never pool these three into it.
