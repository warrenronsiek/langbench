# Reproducing the experiments

A clone contains the authored questions, initial source variants, public context,
private evaluator cases/references, frozen historical settings, and compact result
measurements. It does not require the original machine, Nexus database, complete
model-generated programs, or conversation archives to run a new experiment.

## Setup and offline preview

Install Python 3.11+, uv, and Docker. From the checkout:

```sh
uv sync --locked
uv run python -m scripts.rerun --dry-run
```

Preview is offline: it performs no provider, Docker, or Nexus operation and does
not create a run. The default recipe is the recorded source-control design:

| Population | Matrix | Attempts |
| --- | --- | ---: |
| Corrected CS, existing source | 10 tasks × 5 languages × 2 styles × 5 models × 2 feedback policies × 3 repetitions | 3,000 |
| No implementation | 20 tasks × 5 languages × 5 models × 2 feedback policies × 3 repetitions | 3,000 |

This is 4,500 fresh CS and 1,500 fresh business attempts. Business existing-source
comparisons in the historical paper use earlier runs; they are not additional
fresh arms in this 6,000-attempt recipe.

Filter the same coordinates across source and feedback conditions for a small
smoke experiment:

```sh
uv run python -m scripts.rerun --dry-run \
  --model deepseek3 --task cs-cache --language python --repetitions 1
```

That selects six attempts: plain/golfed/no implementation × raw/checked.

## Validate the execution environment without an LLM

```sh
uv run python -m scripts.rerun --validate-only --build-image \
  --model deepseek3 --task cs-cache --language python --repetitions 1 \
  --output results/reruns/cache-reference-check
```

The runner builds the pilot and Java-extension Docker images, records the selected
image and language versions, and checks the three distinct references. Every
reference must pass every evaluator case before live attempts are admitted.
No-implementation placeholders are not incorrectly required to pass starter
regressions. All generated specimens run in Docker; there is no host shortcut.

An existing image can be selected with `--image`; omit `--build-image` to use an
already available runtime. Outputs must use a new directory.

## Run the study

Export your own `OPENROUTER_API_KEY`. For the Haiku arm, install and authenticate
the Claude CLI. Then:

```sh
uv run python -m scripts.rerun --execute --build-image \
  --subscription-runtime installed --api-spend-limit 50 \
  --output results/reruns/my-study
```

`--execute` is the paid execution mode. Preview and validation do not call models.
The API limit is the permitted increase in the fresh OpenRouter key-wide usage
counter. Other consumers of the same key, billing lag, and in-flight calls affect
this admission guard; it is not an exact invoice or hard wallet reservation.
Unknown accounting remains unknown. Subscription estimates are separate from
API charges and do not establish billed subscription USD.

The original CLI instrument is pinned by version and binary hash. The explicit
`installed` choice instead binds the actual executable on this machine, records
its identity in fresh plans, and preserves the requested configuration as
provenance. It does not relabel the new binary as the historical instrument.
Use the default `pinned` choice when the original binary is actually available.

For an inexpensive API-only matched run, first preview the subset, then execute:

```sh
uv run python -m scripts.rerun --execute \
  --model deepseek3 --task cs-cache --language python --repetitions 1 \
  --api-spend-limit 1 --output results/reruns/cache-smoke
```

Raw operational files are saved under the chosen ignored `results/` directory.
Compact measurements are automatically written to `data/runs/<fresh_run_id>/`;
`--measurements-output` selects another fresh destination. These files can be
reviewed and committed without saving the complete implementer programs or
conversations. Interruptions retain recorded observations and checkpoints;
existing output directories are refused rather than silently restarting them.

## Other configurations and models

Any existing experiment TOML can be selected with its catalog:

```sh
uv run python -m scripts.rerun --dry-run \
  --config experiments/check-feedback-v1/java-checked.toml \
  --catalog catalogs/domain-check-feedback-v1
```

Replace `--dry-run` with the validation or execution mode and provide a fresh
output directory to run that configuration. Its declared interaction, completion
policy, budget, model settings, and variants remain in effect. The same selectors
can restrict its matrix. `--model-config FILE` accepts a TOML `[models]` panel for
your own instruments; the existing experiment files illustrate the schema.

The convenience runner's API spending monitor supports OpenRouter accounts.
Direct OpenAI/Anthropic API configurations can be previewed but are rejected for
live execution by this runner because it has no corresponding billing-counter
monitor. Managed subscription instruments use their own access/quota checks.

## Inspect and verify recorded data

```sh
uv run python -m scripts.export_dataset --verify data/recorded
```

Verification checks the exported shard bytes, hashes, and row counts without the
original private operational files or Nexus. The [data guide](../data/README.md)
and table schema describe observation revisions, per-case outcomes, request-level
accounting, and logical-slot lineage. A failed result later continued under the
same ID remains a separate recorded revision. Do not pool every historical copy
or treat every unmaterialized planned ID as pending work.

For a local run that needs its compact export regenerated:

```sh
uv run python -m scripts.export_dataset results/reruns/my-study data/runs/re-export
```

The destination must be fresh. This reads existing results; it does not call
models or regrade candidate programs.

## What reproduction means

Each fresh execution receives new run/plan identities and records the actual
harness, catalog, image, model configuration and selected coordinates. Historical
receipts and machine-pathed recovery controllers are provenance, not the portable
entry point. Exact old puzzle and grading sources are retained in
[data/definitions](../data/definitions/), including their original content hashes.

A configuration seed fixes matrix ordering. It does not guarantee identical LLM
samples, provider weights, service availability, latency, or prices. Dockerfiles
record the build recipe; historical image bytes are not checked into Git, and
package repositories can change. The runtime reference gate detects an execution
environment that cannot grade the selected puzzles correctly. A rebuilt runtime
or a newly bound subscription CLI is a new recorded execution condition.

The solver sees only its public Docker workspace and the declared tools.
Evaluator references, private cases, repository guides, credentials and unrelated
host files are not part of its context. The current recipe preserves the original
file-based task-discovery interaction; it does not silently change the study to
inline task delivery.
