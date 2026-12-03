# Independent trace oracle and observer hold

This directory owns only independent trusted bounded-data calculation and its
behavioral observer. The author read the three public extension documents, frozen
legacy contract, input-only proposal, held manual packets/expectations, the
serialization-only manual author, and root-approved public amendments. The author
did not read trace feature gold, native source, native raw output, or gold-derived
computed answers. Root's reports of external agreement are metadata; no native
output was consulted to adjust an answer.

`preexecution-hold.json` binds the original approved contracts, causal-history
amendment, all 104 input-only cases and ten manually calculated witnesses before
oracle execution. `answers-first.json` remains unchanged, SHA256
`e798ab4505586d99901ece3405ee9c0d55497360b0ab69e29010b8c24ac82064`.
All ten manual observations agreed on the first semantic run. Six independently
derived compiler errors are PATH, SSA_CAPACITY, TRACE_CAPACITY, LOOP_SHAPE, PATH,
SSA_CAPACITY in the named error-precedence strata. No expected observable changed.
Later transport bounds are separately bound in
`final-transport-amendment-binding.json`; they do not replace the first hold.

The interpreter uses one eager logical identity graph. Allocating any virtual-
eligible or concrete object creates exactly one identity and charges credit once.
Fields are immutable tuples replaced on writes. Aliases and cycles refer directly
to these identities, so there is no virtual descriptor, escape/materialization
copy pass, backing allocation order, or stale descriptor field state. The first
32-descriptor/fallback rule consequently has the same observable eager semantics.
Credit still includes omitted/unreachable historical allocations. Final output
uses its own result/global-rooted BFS names.

Direct traces execute the actual bounded instruction data, with simultaneous SSA
header transfer, saved-entry references, guards, maps, effects and pending throws.
Continuation bytecode is a separately authored interpreter with immutable frame
replacement and independent handler/frame unwinding. Compiled cases use symbolic
source substitution only to validate selected paths, import/name capacity, terminal
precedence and loop shape. They then execute the original source bytecode from the
provided entry state after simultaneous late-local substitution. No compiler Trace
from native gold is used to derive required outcomes.

`final-answers.json` and `expected-with-independent-artifacts.txt` provide all 104
complete wire answers. Their 20 successful compilation artifacts are independently
authored noncanonical immediate EXITs into the provided source entry shape, carrying
late substitutions and the original continuation. This is an allowed alternative
compiled encoding; direct mode still has only its actual trace and exit suffix.
Artifact bytes are not asserted canonical or required. A later root assembly may
retain native artifact bytes solely for raw-line diagnostics after independently
checking those artifacts and preserving the same required observables. That would
be root assembly, not an independent derivation of native IR.

`behavior.py` exports `observe(stdin, expected, actual)`. It independently derives
required observables/errors from the input. Successful compilation output must
contain a well-formed Trace whose actual bounded transitions reproduce every
claimed ObservableBlock for the supplied state and late vectors. Output claims
alone are insufficient. Correct alternate Trace instruction/SSA encodings are
accepted. This checks the provided runtime observations, not universal equivalence
of a compiler artifact on every possible unseen input state.

Required exact success compares complete observable integer payloads/compile errors
and artifact execution binding; unconstrained Trace bytes are excluded. A separate
`raw_whole_line_identity` flag retains literal-line diagnostics. Behavior ignores
step-only differences and uses a simultaneous root-preserving graph bijection,
checking both mapping directions, so equal-content copies cannot replace shared
identities. Heap labels may differ. Complete wrong results, non-LIMIT errors,
emissions, alias graphs, artifact/claim binding, and legal compilation existence
errors can be strict witnesses. Any LIMIT-containing reference, claim or artifact
execution is conservatively excluded from strict evidence. Unsupported, missing
`None`, malformed/incomplete schema and invalid artifacts are never strict.
The observer invariants are exact implies behavioral implies complete, and strict
implies complete and not behavioral. Root separately requires every scheduled
graded case complete, normal candidate exit and changed final source.

Eighteen behavior probes cover cycles, alias renaming/splitting, steps, wrong
values/emissions/errors, noncanonical valid IR, an extra-TICK-only difference,
bogus valid IR with correct claimed numbers, invalid SSA, legal compile failure,
missing/unsupported/truncated output and LIMIT exclusion. Five separately calculated
allocation-credit/pending-unwind histories pass. Boundary checks accept 512 distinct
late-bound entry locals and a valid artifact exceeding 200,000 tokens. None and
ASCII/overlong-token reproductions and corrections are retained. Generic Python
module-name collisions are excluded through unique trace module namespaces.

`corrections.json` preserves every oracle/parser/classifier and probe-setup
correction with pre-fix source snapshots and red/green evidence. No correction
changed any of the 104 held expected outcomes. The original exact public bound
count was reported one token low in a note; the conservative parser cap of one
million tokens covers the corrected maximum of 732,637. ASCII signed decimal
conversion checks token length before conversion, accepts optional plus/minus and
leading zeros within the later approved 11-character bound, and preserves mode 0
without a new lexical length cap. Missing actual `None` returns a dictionary rather
than raising. Out-of-bound observer transport is incomplete and non-strict.

All execution in this phase was trusted Python evaluating bounded integer/graph
data. No candidate Python/native/generated code, Python eval of input, host command
from an artifact, native gold, target model, provider API, or Nexus call occurred.
The same agent previously authored the unrelated controller gold; that code was
not a source of trace semantics. Root independently reviewed the public contract
and manual witnesses and owns external native-output/mutant comparisons. Shared
workspace access and common public semantics are disclosed; separation is procedural,
not attested isolation or independent human authorship.
