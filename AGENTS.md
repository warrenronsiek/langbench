# LangBench agent instructions

Read [README.md](README.md) first. It is the source of truth for the project's
purpose, experiment design, files, data meanings, reproduction commands and
[contribution workflow](README.md#contributing-to-the-harness). Do not duplicate
that guide here.

- Engineering rules govern the harness, not hypotheses about winning languages or
  code styles. Keep this guide, repository skills/annotations, references and
  evaluator tests outside solver context.
- Before code edits, explore the owning feature with
  `uv run python scripts/feature_map.py --feature <feature>` and read its spec.
  Maintain matching `@feature`/`@spec` annotations with the implementation.
- Use typed domain models and small complete operations. Demonstrate a failing
  behavioral test before changing production behavior; do not invent tests for
  documentation-only edits.
- All generated programs execute in Docker. Never add a host-execution shortcut
  or expose host commands/credentials to an implementer.
- Preserve original result revisions, lineage, failed runs and unavailable
  accounting. Do not overwrite or reformat recorded definitions under `data/`.
  Benchmark specimens under `tasks/` and `catalogs/` and historical snapshots are
  exempt from current harness style rules.
- Git holds puzzles/settings and compact measurements. Keep full implementer
  programs, conversations, tool payloads, compiler messages and large archives in
  ignored `results/` or Nexus. Use `scripts.rerun` for fresh runs and
  `scripts.export_dataset` to export/verify measurements.
- Run `./scripts/check.sh`; also run `./scripts/check.sh integration` after Docker
  execution or specimen changes. Install the tracked hook with
  `./scripts/install-hooks.sh`. Full commands and toolchain setup are in README.
