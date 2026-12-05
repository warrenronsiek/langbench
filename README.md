# LangBench: which code environments help LLMs write correct code?

Most coding benchmarks compare models. LangBench asks a different question:
**holding the implementing model and task fixed, which properties of the code
and development environment help it make a correct change?**

A language's syntax, existing implementation, naming and layout, domain concepts,
and compiler feedback can all affect the work. A model might handle an ordinary
Python implementation differently from equivalent Rust, or understand a business
rule in named records more reliably than in compact indexed data. We measure
those conditions using fixed model configurations as instruments.

This repository contains the authored puzzles, experiment configurations, harness,
and structured results. You can inspect the historical measurements or execute a
new experiment from a clone. You do not need the original machine or a Nexus
service. Complete model-written programs and conversations are deliberately kept
outside Git; puzzle starters, trusted references and evaluator cases are included.

Read the [white paper](docs/studies/source-control-v1.md) for the research question,
matched language comparisons, statistical uncertainty and limitations. The central
question is whether language choice and language semantics affect model-produced
correctness; resource accounting is separate operational context.

## What is an experiment here?

A **task family** is a self-contained feature request with a known behavioral
contract. It has equivalent language/source variants. An **attempt** is one fresh
model conversation trying to implement that feature for one variant, feedback
policy, and repetition. A **plan** freezes the selected attempts and their settings
before execution.

The principal source-contribution study uses these conditions:

| Axis | Levels |
| --- | --- |
| Language | Python, JavaScript, Rust, C, Java |
| Implementing model | DeepSeek V3-0324, Qwen3 14B, Qwen3 32B, Mistral Small 3.2 24B, Claude Haiku 5.5 |
| Source representation | Plain implementation, golfed implementation, no implementation |
| Task domain | Computer science (CS), business |
| Editing feedback | Raw, mandatory compiler/syntax check |
| Repetition | Three fresh conversations per configured coordinate |

**Plain** uses ordinary helpers and descriptive records/variables. **Golfed**
compresses identifiers, layout, expressions and sometimes record structure. It is
an authored representation treatment, not a claim of the shortest possible code;
it is broader than the older identifier-only short-name treatment.
**No implementation** retains the entry point and transport scaffold with a
constant placeholder. Public requirements and the trusted caller remain available.

There are ten CS families and ten business families. Business tasks cover examples
such as vehicle quotes, invoices and inventory promises; their rules are provided
in the public files rather than assumed industry knowledge.

The default rerun recipe reconstructs the completed **6,000-attempt study**:

| Fresh population | Cross product | Attempts |
| --- | --- | ---: |
| Existing-source CS | 10 tasks × 5 languages × 2 source styles × 5 models × 2 feedback policies × 3 repetitions | 3,000 |
| No-implementation controls | 20 tasks × 5 languages × 5 models × 2 feedback policies × 3 repetitions | 3,000 |

This gives 4,500 fresh CS and 1,500 fresh business attempts. The fresh study is
not a complete three-source-condition × domain cross product: existing-source
business comparisons use historical runs and have additional comparability
limits. Earlier calibrations and other studies are also recorded; do not pool the
entire historical dataset as one experiment.

## What happens in one attempt?

1. The harness creates a disposable public workspace containing the initial code,
   fixed caller, feature request (`TASK.md`), examples and any domain policy README.
2. The model is asked to implement the change. It can list/read public files and
   replace/edit the designated solution file. The source-control recipe exposes
   four file operations, with no arbitrary execution tool.
3. In **raw** editing, the model receives no compiler, interpreter or execution
   feedback. In **checked** editing, declaring completion triggers an automatic
   check of its exact current source. Failed-check feedback permits another edit
   while the original budget remains.
4. Both arms are privately graded after editing in a fresh Docker workspace.
   The current source-control tasks each have 65 evaluator cases. A complete
   correctness verdict requires passing every case; a build pass alone is not
   correctness. This study's primary grader is executable, not an LLM judge.
5. The harness records status, case outcomes, accepted turns, token/cost
   measurements, timings, compiler checks and source/version hashes. The compact
   export keeps those measurements without committing the complete generated
   solution or conversation.

Python/JavaScript completion checks are syntax checks; C/Rust/Java use their
specified native builds. Raw submissions still undergo the final grading build,
whose outcome is not sent back during editing. References, private tests, repository
instructions and host credentials stay outside the model's reachable workspace.

## Repository map

| Location | What it contains and when to use it |
| --- | --- |
| [`catalogs/`](catalogs/) | Versioned authored puzzle suites: requirements, cases, language variants, starters and references. |
| [`tasks/`](tasks/) | Original calibration task catalog; not the default 6,000-attempt recipe. |
| [`experiments/`](experiments/) | TOML model panels, budgets, interaction/feedback policies and variant selections. |
| [`src/langbench/`](src/langbench/) | The maintained catalog, provider, execution, grading, experiment and measurement code. |
| [`scripts/`](scripts/) | Supported rerun/export entry points plus historical study controllers and analysis producers. See the script table below. |
| [`containers/`](containers/) | Docker build recipes for the language toolchain. No generated candidate executes on the host. |
| [`data/recorded/`](data/recorded/) | Compact historical measurements: 14,108 result revisions, 48 plans, per-case outcomes, accounting and lineage. |
| [`data/definitions/`](data/definitions/) | Exact historical puzzle/harness snapshots indexed by recorded digests. |
| [`data/analyses/source-control-v1/`](data/analyses/source-control-v1/) | Published tables, matched comparisons, compiler-exposure/acquisition measurements and provenance receipts. |
| `data/runs/<run_id>/` | Compact measurements produced by a new portable rerun, suitable for review and Git. |
| `results/` | Ignored local workspaces, full submissions, transcripts and large archives. These files are not required to inspect the committed measurements or start a new run. |
| [`docs/studies/`](docs/studies/) | Study reports and interpretation; start with the source-control whitepaper. |
| [`docs/features/`](docs/features/) | Maintainer specifications grouped by owning harness feature. |
| [`tests/`](tests/) | Harness unit and real-Docker integration tests; no paid model calls. |

### Anatomy of a puzzle

For example, [`cs-cache`](catalogs/source-control-v1/cs-cache/) asks the implementer
to add absolute expiry to a bounded LRU cache while preserving recency behavior.
The same contract is represented across languages and initial source styles.

| File/directory inside that family | Meaning | Exposed to implementer? |
| --- | --- | --- |
| [`contract.md`](catalogs/source-control-v1/cs-cache/contract.md) | Feature rules, input/output contract and visible examples; materialized as `TASK.md`. | Yes |
| `task.json` | Task identity/domain, evaluator cases and expected outputs. | No; evaluator-only. |
| `variants/<language>/<condition>/variant.json` | Variant identity, editable filename, build/run commands and representation metadata. | The necessary file/build/run instructions are public; harness annotations are not injected. |
| `variants/.../starter/` | Public initial solution, fixed caller and optional policy/supporting files. | Yes |
| `variants/.../reference/` | Trusted implementation used to validate the grader/toolchain. | No |

Reference implementations are part of the evaluator definition, not saved model
answers. Historical snapshots preserve the exact cases and grading source for
recorded catalog/harness digests; current files are the editable authoring surface.

## Reproduce the workflow from a clone

### 1. Install dependencies and inspect the matrix — no model calls

Prerequisites are Python 3.11+ and [uv](https://docs.astral.sh/uv/). Docker is needed
for specimen execution, not for previewing or reading results. The repository and
recorded measurements are public; cloning does not require GitHub credentials.

```sh
git clone https://github.com/warrenronsiek/langbench.git
cd langbench
uv sync --locked
uv run python -m scripts.rerun --dry-run
uv run python -m scripts.export_dataset --verify data/recorded
```

The preview prints eight arms and 6,000 scheduled attempts without provider,
Docker or Nexus operations. Dataset verification checks the committed shard bytes,
hashes and row counts without the original private operational files.

### 2. Validate the runtime — Docker, no model credentials

Start Docker, then validate a small matched subset:

```sh
uv run python -m scripts.rerun --validate-only --build-image \
  --model deepseek3 --task cs-cache --language python --repetitions 1 \
  --output results/reruns/cache-reference-check
```

This builds the pilot and Java-extension images and validates three distinct
references: Python/cache plain, golfed and no-implementation. Every reference must
pass every case. The runner records the actual image ID, selected language versions
and grades in `reference-validation.json`. Intentional no-implementation stubs are
not incorrectly required to pass starter regressions.

Omit `--build-image` to use an existing runtime, or choose one with `--image`.
Each output directory must be fresh. Live execution performs the same reference
gate before admitting model attempts, so a broken toolchain is not silently scored
as model failure.

### 3. Run six matched attempts — paid API calls

Export your own `OPENROUTER_API_KEY` in the shell; never put it in a configuration
or committed file. First preview the subset:

```sh
uv run python -m scripts.rerun --dry-run \
  --model deepseek3 --task cs-cache --language python --repetitions 1
```

Then execute it using the runtime validated above:

```sh
uv run python -m scripts.rerun --execute \
  --model deepseek3 --task cs-cache --language python --repetitions 1 \
  --api-spend-limit 1 --output results/reruns/cache-smoke
```

That is three source conditions × raw/checked, not six unrelated random attempts.
The runner checks access, freezes fresh plans, executes and grades candidates,
and automatically exports compact measurements. This path does not need Claude
CLI credentials or Nexus.

### 4. Run the complete current recipe

The full panel additionally requires an installed, authenticated Claude CLI for
Haiku. With your OpenRouter key exported:

```sh
uv run python -m scripts.rerun --execute --build-image \
  --subscription-runtime installed --api-spend-limit 50 \
  --output results/reruns/my-study
```

Raw operational artifacts go to the chosen ignored `results/` directory. Compact
measurements go to `data/runs/<fresh_run_id>/`; use `--measurements-output` for
another fresh destination. Each run records its actual catalog, harness, image,
model settings, selected coordinates, spending limit and runner identity.

The original subscription CLI was pinned by version and binary hash. The explicit
`installed` option binds the executable on your machine as a new instrument
identity; it does not pretend to be the original binary. Leave the default
`pinned` choice when the recorded binary is actually available.

`--api-spend-limit` is an admission guard on the increase in your fresh OpenRouter
key-wide usage counter. Other uses of the key, delayed billing and in-flight calls
can affect it; it is not a guaranteed invoice ceiling. Unknown accounting stays
unknown. CLI price estimates are separate from API charges and do not establish
billed subscription USD.

The source-control defaults use 12 accepted turns, an 8,192-token requested output
cap, and nominal 24,000-reported-token/240-active-second thresholds. These are
checked at turn boundaries; a final response can overrun them. Provider recovery
wait is recorded separately and can make wall time much longer. See the frozen
configuration and recorded timings rather than treating these as total deadlines.

### Other models, puzzles and configurations

Use repeated `--model`, `--task` or `--language` selectors and `--repetitions` to
choose matched subsets. `--workers` controls attempt concurrency; provider-route
limits and backoff still apply, and actual concurrency is recorded. A TOML
`[models]` panel supplied by `--model-config FILE`
can replace the implementing instruments; the files in `experiments/` illustrate
the model IDs, routes, reasoning settings and credential-variable names.

An existing complete experiment TOML can be run against its catalog:

```sh
uv run python -m scripts.rerun --dry-run \
  --config experiments/check-feedback-v1/java-checked.toml \
  --catalog catalogs/domain-check-feedback-v1
```

That preview has 480 Java attempts. Replace `--dry-run` with validation or execution
and provide a fresh output directory to run it. The declared interaction,
completion policy, budget and variants stay in effect.

The convenience runner's API spending monitor supports OpenRouter. Direct
OpenAI/Anthropic API configurations can be previewed but are rejected for live
execution by this runner because it has no matching billing-counter monitor.
The shared key-counter guard requires one OpenRouter credential variable for a
panel; use separate runs for separate accounts. Managed subscription instruments
use their own access/quota checks.

## Read the results without reconstructing the original machine

Start with the [published study report](data/analyses/source-control-v1/report.md)
for the completed 6,000-attempt study, or the
[whitepaper](docs/studies/source-control-v1.md) for its motivation and limitations.
The larger historical export includes calibrations, interruptions and other
studies, not 14,108 independent puzzles.

[`data/recorded/manifest.json`](data/recorded/manifest.json) lists the tables, row
counts and checksums. [`schema.json`](data/recorded/schema.json) defines their
machine-readable row shapes. Each `.jsonl` file has one JSON object per line;
tables are split into shards. The important groups are:

| Table(s) | Meaning |
| --- | --- |
| `plans`, `slots` | Frozen settings and scheduled model/variant/repetition coordinates; not proof that every slot executed. |
| `attempts` | Recorded result revisions: status, grade summary, timing, usage and definition/source hashes. |
| `cases` | Test-level expected/actual output and pass flags, linked by `owner`. |
| `turns`, `checks` | Accepted-turn usage and automatic build-check measurements, without model text or compiler messages. |
| `requests`, `native-events`, `trace-snapshots` | Request/native usage, transport/retry timing and captured-trace fingerprints, without conversation payloads. |
| `projections`, `lineage` | Published derived measurements and logical-slot-to-actual-observation mappings. |
| `pending`, `runs`, `closures` | Available checkpoint, fresh-run and execution-state measurements; not every historical dataset has every table. |
| `saved-grades`, `saved-processes`, `native-processes`, `judges` | Intermediate/public grades, process summaries, native baselines and separate historical judge assessments. |
| `sources` | Fingerprints/provenance of original measurement inputs; the complete private source artifacts are not copied into Git. |

An actual recorded-row excerpt illustrates the distinction between finishing and
solving:

```json
{
  "attempt": {
    "variant": "cs-policy/rust/golfed",
    "model": "mistral24",
    "repetition": 0
  },
  "status": "completed",
  "grade": {
    "passed_cases": 46,
    "total_cases": 65,
    "source_correct": false
  }
}
```

The model declared completion, but its saved program did not satisfy every case.
A budget-exhausted attempt can conversely leave a correct saved program. Report
**saved-source correctness** and **normal completion plus correctness** separately.
An absent grade is not a failed grade, and an unavailable cost is not zero.

Use `observation_id` to join an attempt revision to its case/check/turn rows via
`owner`; it combines the attempt ID and original result hash. Historical recovery
can produce multiple revisions of one attempt ID. `source_aliases` preserve copied
locations. Join `attempts.plan_sha256s` to `plans.plan_sha256` to find settings,
and use the catalog/harness digests to locate exact definitions. A model alias
such as `mistral24` resolves through the plan's
model configuration.

Do not sum all historical rows blindly. Logical slots can be fulfilled by retained
parent observations; unrecorded plan IDs can be drafts rather than pending work.
Trace snapshots can repeat recovery prefixes, and native assistant versus final
aggregate usage are separate layers. Use the selected study's projections and
lineage for its totals. Configured-price costs can be null while separate request
measurements contain provider-reported charges. [The data guide](data/README.md)
explains these boundaries.

## Supported scripts and historical tools

| Entry point | Purpose |
| --- | --- |
| `uv run python -m scripts.rerun` | Portable preview, reference validation and fresh local execution; start here. |
| `uv run python -m scripts.export_dataset` | Export a local run into compact measurements, or `--verify` an existing export. |
| `uv run python -m scripts.whitepaper_analysis --output <fresh-directory>` | Reproduce the white paper's matched language/source/feedback statistics from committed measurements; no model calls or generated-program execution. |
| `uv run langbench --help` | Lower-level catalog, freeze, run, report, grading and archival commands; some historical paths attempt Nexus publication. |
| `uv run python scripts/feature_map.py --list` | Explore the maintained harness by feature. |
| `./scripts/check.sh` | Lint, format, type, feature-map and unit-test checks. |
| `./scripts/check.sh integration` | The same checks plus real Docker integration tests. |
| `scripts/source_control_matrix.py` | Defines the current eight-arm recipe from the existing model/budget TOMLs; there is no separate `experiments/source-control-v1/` directory. |
| Historical `*_run`, restore, preregistration, audit and publication producers | Preserve original execution/analysis provenance. They may require sealed releases, private operational files or Nexus and are not the fresh-clone entry point. |

To regenerate compact measurements from your local operational files:

```sh
uv run python -m scripts.export_dataset results/reruns/my-study data/runs/re-export
```

The destination must be fresh. Exporting reads measurements; it does not call
models or regrade programs.

## Findings and reproducibility limits

Pooled saved-source correctness was **454/1,200 Python**, **449/1,200 JavaScript**,
**404/1,200 each Java and Rust**, and **328/1,200 C**. Model-specific ordering
changes. The [white paper](docs/studies/source-control-v1.md) reports matched
language effects with task-family uncertainty and retrospective significance
tests. These compare authored language environments; they do not isolate a
semantic property or establish a universal best language.

Fresh CS saved-source correctness was **640/1,500 plain**, **583/1,500 golfed**,
and **545/1,500 no implementation**. Raw versus mandatory checking scored
**1,009/3,000 versus 1,030/3,000**. These are descriptive results for the authored
tasks and fixed instruments, not a universal ranking of languages or type systems.

Requirement discovery is a material part of the measured workflow: 1,436 attempts
never successfully read `TASK.md`, and 1,006 business attempts never requested
their available policy README. Some instruments hit floors or ceilings. The
[whitepaper](docs/studies/source-control-v1.md) covers source/feedback comparisons,
historical business confounds, actual diagnostic exposure, costs and limitations.

A fresh rerun reproduces the procedure and records new observations. The matrix
seed controls ordering, not identical LLM samples. Provider weights/availability,
prices, installed CLI binaries and rebuilt toolchains can change. Historical
Docker image IDs do not make the original image bytes available; Dockerfiles and
reference validation support a new, explicitly identified runtime. The committed
measurements cannot regrade old programs whose full source is intentionally outside
Git. Detailed solution/transcript archives remain in local/Nexus storage.

Earlier narratives remain in [README.history.md](README.history.md) and
[README.previous-study.md](README.previous-study.md); their local-artifact links
describe original executions rather than the compact Git dataset.

## Contributing to the harness

Install the tracked hook and explore the owning feature before changing code:

```sh
./scripts/install-hooks.sh
uv run python scripts/feature_map.py --list
uv run python scripts/feature_map.py --feature execution
./scripts/check.sh
```

The features are catalog, execution, experiments, providers, reporting, history
and architecture-tooling. Their specifications live in `docs/features/`. Harness
code declares matching `@feature`/`@spec` comments and useful entry points. Keep
typed domain models behind small complete operations; decode external values at
boundaries and keep unavoidable state with its owner. Production behavior changes
need a failing behavioral test before implementation, then the relevant full
checks. Documentation-only changes do not require invented behavioral tests.

Run `./scripts/check.sh integration` after execution or specimen changes. Specimen
code and recorded historical definitions are experimental data, exempt from current
harness style rules. Do not reformat or overwrite recorded snapshots, replace
original outcomes, discard failures, or turn unknown accounting into zero.

Commit compact measurements under `data/`; keep full generated implementations,
conversation/tool payloads and evidence archives in ignored `results/` or Nexus.
Never expose evaluator cases/references, repository guides, architectural skills,
host commands or credentials to the model. All generated programs execute in
Docker. [AGENTS.md](AGENTS.md) keeps only the essential agent-specific guardrails;
this README is the main project and reproduction guide.
