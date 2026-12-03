# Mechanical three-entry-point baseline

This baseline packages existing V5 closure-cells behavior. The author received a
mechanical assembly request containing no future feature and was instructed not
to read future feature material. No model calls or Nexus writes were made.

Each language has one editable `solution` module containing the existing `solve`,
`compile_program`, and public `run_ir` entry points (`vm_run_ir` in C). Its bytes
are exactly the V5 descriptive reference, one LF, and the matching V5 public VM.
No existing function body, helper, algorithm, declaration, or identifier changes.
The separate C helper prefixes already avoid collisions. Repeated C includes are
retained. Source bodies stay readable and retain their existing formatting.

The fixed runner preserves the existing mode0/mode1 dispatch and sentinel handling.
Only its module wiring changes: Python/JavaScript import all three functions from
solution; Rust removes `mod vm` and resolves `run_ir` through solution; C removes
the separate vm include. The three API documents are exact V5 copies. The three
public tests retain only V5 examples, with no hidden cases in the public packet.
`manifest.json` retains the old V5 build/run metadata for evaluator convenience.

`public-packets/LANGUAGE.json` uses the existing SourcePacket JSON shape and includes
only the solution, fixed runner, three API documents, and public tests. It does not
contain a new task/change request. Its exact byte count is reported in provenance;
this measures this recorded inventory only, excluding instructions, host context,
provider framing, and any later request. No token or billing estimate is invented.

Run `uv run python catalogs/runtime-v6/baseline_author.py` to regenerate authored
bytes and refresh the complete evidence hash inventory. Run the same command with
`--check` to compare all deterministic outputs and every retained evidence hash.
QA execution evidence is captured observation data, not regenerated timing data;
the check verifies its exact retained bytes through `output-hashes.json`.

Run `uv run python catalogs/runtime-v6/baseline/qa/verify.py` for Docker-only QA.
The retained V5 input snapshot includes all source, runners, metadata, API documents,
and the evaluator-only case record. The 64 hidden and three public inputs are run
through both original and assembled source, plus all 67 inputs through each old
mode separately. Full stdout, input, build/process records, per-case grades,
canonical IR, and complete observable comparisons are retained under `qa/`.
The files in `qa/` and all provenance are evaluator-only, outside public packets.
