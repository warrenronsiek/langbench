---
feature: architecture-tooling
---

Interrupting the CLI returns 130 after batch cancellation cleanup and retains all
attempt evidence. `--existing resume` rejects a directory with `pending-state.json`
as paused provider work requiring inspection; it cannot restart the paid conversation
as though the directory were unattempted. Durable result reading and plan binding
validation are owned by `experiments.results.read_results`, shared with the monitored
controller rather than duplicated inside CLI callers.

`run --continuation MANIFEST` validates an explicit parent/child slot mapping before
authentication, registration or execution. Retained terminal results never enter
the batch; approved unfinished conversations use the normal batch lifecycle with
carried state. `report --continuation MANIFEST` combines actual retained and child
records without rewriting their identities. The monitored controller binds the
manifest SHA-256 in its release, start and closure receipts and reports logical
recorded/pending counts alongside retained and new observation counts. Its key-wide
spending baseline is unchanged. Cumulative child request histories replace their
parent pending prefixes for accounting; an unstarted checkpoint's original paid
history remains counted until that child trace exists.

`verify --runtime-output-bytes N` makes a larger fixture capture limit explicit
and records it in verification evidence; its default remains131,072 bytes. Frozen
attempt execution obtains the corresponding value from the experiment budget.

`verify --program-seconds N` sets and records the prospective execution deadline
for both reference and starter grading. Its default is10 seconds and its valid
range matches `budget.program_seconds`: greater than0 through60 seconds.

`langbench --tasks CATALOG audit-edits PLAN RESULTS --output REPORT` independently
audits the prospective exact-edit transport using saved artifacts only. It validates
the frozen plan, preserves every scheduled outcome, and exclusively creates a new
derived report; it does not call providers, run programs, change Grades or overwrite
a prior audit. Existing freeze/matrix/register/run/report commands accept the explicit
`source-edits` interaction through the same typed experiment configuration.

Project tooling makes feature ownership discoverable and validation reproducible.
These are harness conventions, never requirements placed on experimental programs.

```mermaid
flowchart LR
  A[CLI request] --> B[Owning feature operation]
  C[Feature explorer] --> D[Specifications files and symbols]
  E[Shared check command] --> F[Lint format strict typing feature graph tests]
  G[Pre-commit and CI] --> E
```

`langbench.cli.main` routes catalog, verify, freeze, matrix export, pre-run registration,
provider preflight, bounded parallel execution, reporting, judging, and history retries.
It decodes TOML/JSON and environment credentials at the boundary, rejects template
model IDs before any paid call, and prints concise
terminal results. No web service, database, task queue, or plugin dependency is needed.
Run from the checkout; task data is not bundled into the installed wheel in this pilot.

`scripts/feature_map.py` scans harness Python/shell/container files, checks leading
annotations and matching specification frontmatter, requires feature entry points,
flags unnamed dynamic JSON boundaries, and checks Python function annotations. The
strict type checker remains authoritative for typing. Specimen code under `tasks/`
is intentionally not scanned or reformatted. New features update the root guide.

`scripts/check.sh` uses the locked uv environment, Ruff, mypy strict mode, feature lint,
unit tests, and diff checks. Its `integration` mode also runs real Docker tests. The
tracked hook and CI invoke the same command; hooks are installed with the explicit
repository script. Tests for production behaviors are run red before implementation
and green afterward; representative evidence is recorded in `docs/validation.md`.

The autouse test boundary clears inherited provider credentials, rejects actual Nexus
CLI subprocesses, and permits provider HTTP only through `httpx.MockTransport`. Tests
that exercise the Nexus adapter replace its subprocess boundary explicitly. Docker
integration remains real, but cannot publish into the user's live history. These
guards prevent test fixtures from being mistaken for real model observations.

## Git-recorded experiment data

`data/` contains compact measurements and frozen puzzle/harness definitions rather
than implementer submissions or transcripts. Historical source snapshots are data:
Ruff excludes this tree just as it excludes authored specimens. The current harness
remains checked in `src/`, `scripts/`, and `tests/`.

The root Git attributes disable line-ending conversion so fixture contents and
historical source hashes survive staging and checkout, even with `core.autocrlf`.
Tests exercise actual Git blob bytes and Ruff discovery at these boundaries.
Operational attempt workspaces and complete provider archives remain in ignored
`results/`; normalized measured outcomes are exported explicitly into `data/`.

