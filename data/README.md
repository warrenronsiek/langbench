# Recorded experiment data

Git stores the authored puzzles, experiment settings, and structured measurements.
The implementing models' complete programs, conversations, tool arguments, compiler
messages, and large evidence archives remain outside this dataset.

- `recorded/` contains the exported historical plans, observation revisions,
  request/accounting measurements, and logical-slot lineage. Its schema and
  manifest describe the tables and their checksums.
- `definitions/` contains the exact historical puzzle and harness definitions
  needed to interpret recorded catalog and grader identities.
- `runs/` receives compact measurements from new portable reruns. Raw operational
  files are saved separately under ignored `results/`.

An observation revision is identified by its attempt ID and original result hash.
Recovery can produce more than one historical revision of an ID; source aliases
and retained-slot mappings are preserved rather than silently overwriting them.
Unrecorded plan IDs are not automatically failed or pending attempts: some are
unexecuted drafts or logical slots fulfilled by retained parent observations.

Keep recorded values and missing accounting distinct. Request, accepted-turn,
native assistant-message, and native aggregate usage are different measurement
layers. Use the recorded accounting projections and lineage when calculating a
study total; summing every historical copy would double-count some work.
Request rows describe captured trace snapshots, whose prefixes can recur in
recovery evidence. Configured-price attempt costs can be null while the separate
request/projection tables still contain provider-reported charges; null does not
mean that the attempt was free.

Puzzle reference implementations and expected test outputs are evaluator inputs.
The runtime exposes only the public materialized workspace to an implementer.
Having evaluator definitions in Git does not authorize adding them to model context.
