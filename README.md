# LangBench

LangBench studies which code environments help LLMs implement correct changes.
The experimental axes include language, source representation, problem domain,
model configuration, and compiler/syntax-check feedback.

This repository contains the **puzzles, experiment definitions, and structured
measurements** needed to inspect the results and run new experiments. Full model
programs, conversations, tool payloads, and large evidence archives stay outside
Git in local/Nexus storage.

## Start from a clone

Prerequisites: Python 3.11+, `uv`, and Docker for executing specimens. OpenRouter
credentials are needed for API instruments; the Haiku instrument additionally
needs an authenticated Claude CLI. Previewing the matrix needs neither credentials
nor Docker.

```sh
uv sync --locked
uv run python -m scripts.rerun --dry-run
```

The default recipe previews the complete 6,000-attempt source-contribution study.
Validate a small, matched set of references without calling an LLM:

```sh
uv run python -m scripts.rerun --validate-only --build-image \
  --model deepseek3 --task cs-cache --language python --repetitions 1 \
  --output results/reruns/reference-check
```

For a new full execution, export your own `OPENROUTER_API_KEY`, authenticate the
Claude CLI, and choose a fresh output directory:

```sh
uv run python -m scripts.rerun --execute --build-image \
  --subscription-runtime installed --api-spend-limit 50 \
  --output results/reruns/my-study
```

The runner builds the toolchain, validates references, checks model access, freezes
new plans, runs attempts, grades saved programs, and exports compact measurements.
It uses no Nexus service. Raw workspaces stay under `results/`; compact new results
are written under `data/runs/<run_id>/`. The installed subscription CLI's actual
version/hash is recorded as a fresh instrument identity.

See [the reproduction guide](docs/REPRODUCING.md) for matched smoke runs, other
models, historical configurations, spending limits, and reproducibility boundaries.

## What is recorded

- [Historical measurements](data/recorded/): per-attempt outcomes and case results,
  accounting, statuses, timing, configurations, and observation lineage.
- [Historical definitions](data/definitions/): exact puzzle and harness revisions,
  dependency locks, Dockerfiles, and checksums.
- [Current puzzle catalogs](catalogs/) and [experiment configurations](experiments/).
- [Published source-control analyses](data/analyses/source-control-v1/): matched
  comparisons, compiler-feedback exposure, acquisition counts, and provenance.

Result revisions and their aliases remain distinct; failed/interrupted work and
missing accounting are retained. Complete implementer source and conversation
payloads are excluded. Evaluator reference implementations and expected answers
remain part of puzzle definitions and are never exposed to the solving model.

```sh
uv run python -m scripts.export_dataset --verify data/recorded
```

## Recorded findings

The completed source-control study contains 6,000 graded observations. Fresh CS
saved-source correctness was **640/1,500 plain**, **583/1,500 golfed**, and
**545/1,500 no implementation**. Raw versus mandatory compiler checking scored
**1,009/3,000 versus 1,030/3,000**.

These results include requirement discovery: 1,436 attempts never successfully
read `TASK.md`, and 1,006 business attempts never requested their policy README.
They do not establish intrinsic language or type-system superiority.

The [study whitepaper](docs/studies/source-control-v1.md) gives the matrix, exact
counts, methods, historical comparisons, expenditure, and limitations. Earlier
study narratives remain in [README.history.md](README.history.md) and
[README.previous-study.md](README.previous-study.md); their detailed local-artifact
links describe the original execution rather than the compact Git dataset.

## Development

```sh
./scripts/install-hooks.sh
uv run python scripts/feature_map.py --list
./scripts/check.sh
./scripts/check.sh integration
```

The [agent guide](AGENTS.md) and [feature specifications](docs/features/) govern
harness engineering. They are not solver context. Recorded definitions are data
and retain their original bytes rather than being reformatted by current tooling.
