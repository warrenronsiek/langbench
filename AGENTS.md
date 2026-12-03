# LangBench agent guide

LangBench evaluates code environments under controlled implementation attempts.
Engineering conventions govern the harness only; they are not hypotheses about
which languages or styles should win. Do not inject this guide, harness feature
annotations, architectural skills, gold solutions, or evaluator tests into solver context.

Explore by feature before editing:

```sh
uv run python scripts/feature_map.py --list
uv run python scripts/feature_map.py --feature catalog
```

- `catalog`: language-neutral task contracts, fixtures, and oracle validation.
- `execution`: disposable Docker workspaces and external executable grading.
- `experiments`: frozen matrices, agent attempts, and secondary judge reviews.
- `providers`: model API boundaries and reported usage.
- `reporting`: observed outcomes, expenditure, and explicit denominators.
- `history`: exact evidence and explicit metric observations recorded in Nexus.
- `architecture-tooling`: CLI, feature exploration, checks, and onboarding.

Every harness code file declares `@feature` and matching `@spec` in its leading
comment block. Use `@entrypoint` for useful starting points and an explanatory
`@boundary` for intentionally open external formats. Benchmark specimen files
under `tasks/` and `catalogs/`, and recorded definitions under `data/definitions/`,
are experimental data and explicitly exempt from current harness style rules.

Group code by owning feature. Keep typed domain models behind small complete
operations. Decode external values at boundaries; avoid generic helpers, boolean
behavior switches, speculative frameworks, and duplicated lifecycle logic.
Follow the code-architect and TDD skills: demonstrate a behavioral failure before
implementing a behavior or fixing it. Maintain the owning specification with code.

Complete validation is `./scripts/check.sh`. Run `./scripts/check.sh integration`
after changes to Docker execution or specimens. Build the pilot runtime with
`docker build -t langbench-runtime:pilot containers/` and its Java extension with
`docker build -f containers/Dockerfile.java -t langbench-runtime:java-v1 containers/`.
Enable the shared tracked pre-commit hook with `./scripts/install-hooks.sh`.

Treat reference solutions and cases as evaluator-only artifacts. Never expose
host commands or credentials to an implementer. Every generated program runs in
Docker; do not add a host-execution shortcut. Model selection, pricing, and
reasoning settings must be explicit in experiment configuration. Record failures
and unknown accounting rather than silently dropping them or inventing zero usage.

Git records authored puzzles and evaluator definitions, experiment configurations,
and compact structured measurements under `data/`. Keep full implementer programs,
conversation/tool payloads, compiler messages, and evidence archives in ignored
`results/` or Nexus rather than committing them. Use `scripts.export_dataset` to
export and verify measurements; preserve failed runs, result revisions, lineage,
and unavailable accounting. Use `scripts.rerun` for fresh local executions instead
of replaying machine-pathed historical controllers. Do not reformat recorded data
or historical harness snapshots.

