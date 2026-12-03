# Historical puzzle and harness definitions

`manifest.json` indexes 19 recorded catalog revisions, 17 harness revisions, and
29 registered catalog/harness combinations. Files were copied only from the
definition namespaces of locally retained, content-addressed Nexus archives:

- `tasks/` becomes `catalogs/<catalog_digest>/`.
- `harness/` becomes `harnesses/<harness_digest>/src/langbench/`.
- Dependency locks, project metadata and Dockerfiles accompany each harness.

Every catalog tree digest and canonical harness evidence digest was recomputed
and matched its recorded identity. Per-file SHA-256 hashes and source archive
digests remain in the manifest. No attempt, provider transcript, submitted
implementation, evidence archive, or container image was copied into this tree.

These files preserve the exact puzzle contracts, inputs, expected outputs,
starters, trusted callers, references, and grading source used by recorded runs.
They are historical data, so current formatters do not rewrite them. Metadata is
outside catalog roots to keep the recorded catalog hashes valid.

Some unexecuted draft plans lack a registered definition snapshot; the recorded
plan inventory identifies those gaps. A captured image ID identifies the original
toolchain but does not make its image bytes available. Fresh reruns record their
actual harness, installed model tooling, and rebuilt image as a new execution.
They do not claim to reproduce a provider's historical weights or random samples.
