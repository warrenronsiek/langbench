# Reproduce the initial-public-workspace audit

This is a separate catalog-size audit for section 7.2 of the
[white paper](source-control-v1.md), not the statistical calculator and not a
measurement of actual model context occupancy. It materializes the 200 distinct
variants used by the fresh study, counts only initial public files, then removes
the temporary workspaces. It does not invoke a model, compiler, candidate program,
grader or Nexus. Authored evaluator cases are parsed as catalog metadata; private
references and cases are not materialized for an implementer.

From the repository root after `uv sync --locked`, use a fresh output path:

```sh
uv run python - results/whitepaper-context-reproduction/audit.json <<'PYTHON'
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
import sys

from langbench.catalog.models import ProblemDomain, Representation
from langbench.catalog.store import Catalog

root = Path.cwd()
catalog_root = root / "catalogs/source-control-v1"
catalog = Catalog(catalog_root)
selected = tuple(
    variant for variant in catalog.variants()
    if catalog.task(variant.task).domain == ProblemDomain.CS
    or variant.condition == Representation.NO_IMPLEMENTATION
)

def fingerprint(paths):
    entries = [
        {"path": path.relative_to(root).as_posix(), "bytes": path.stat().st_size,
         "sha256": sha256(path.read_bytes()).hexdigest()}
        for path in sorted(set(paths))
    ]
    canonical = json.dumps(entries, sort_keys=True, separators=(",", ":")).encode()
    return {"files": len(entries), "bytes": sum(e["bytes"] for e in entries),
            "sha256": sha256(canonical).hexdigest()}

rows = []
with TemporaryDirectory(prefix="langbench-public-context-") as temporary:
    for index, variant in enumerate(selected):
        destination = Path(temporary) / str(index)
        catalog.materialize(variant, destination)
        files = tuple(path for path in destination.rglob("*") if path.is_file())
        source = destination / variant.source
        rows.append({
            "variant": variant.id,
            "source_bytes": source.stat().st_size,
            "source_lines": len(source.read_text().splitlines()),
            "workspace_bytes": sum(path.stat().st_size for path in files),
            "public_files": len(files),
        })

def summary(group):
    return {"variants": len(group), **{
        key: {"min": min(row[key] for row in group),
              "median": median(row[key] for row in group),
              "max": max(row[key] for row in group)}
        for key in ("source_bytes", "source_lines", "workspace_bytes", "public_files")
    }}

audit = {
    "schema_version": 1,
    "catalog": "catalogs/source-control-v1",
    "selection": "task.domain == cs OR variant.condition == no-implementation",
    "method": {
        "materialization": "Catalog.materialize into a disposable directory per selected variant",
        "workspace_bytes": "Sum stat().st_size of all regular materialized public files, including TASK.md and public-tests.json when present",
        "source_lines": "len(source.read_text().splitlines())",
        "input_digest": "SHA-256 of UTF-8 json.dumps(sorted distinct per-file path/bytes/sha256 records, sort_keys=True, separators=(',', ':'))",
        "excluded": "Model prompts, tool schemas, provider-added context, conversation history and evaluator-only reference files",
        "model_and_generated_program_calls": 0,
    },
    "inputs": {
        "all_catalog_manifests": fingerprint([
            *catalog_root.glob("*/task.json"),
            *catalog_root.glob("*/variants/*/*/variant.json"),
        ]),
        "selected_contracts": fingerprint([
            catalog_root / variant.task / "contract.md" for variant in selected
        ]),
        "selected_public_starters": fingerprint([
            path for variant in selected
            for path in (catalog.directory(variant) / "starter").rglob("*")
            if path.is_file()
        ]),
        "materializer_and_dependency_definitions": fingerprint([
            root / "src/langbench/catalog/store.py",
            root / "src/langbench/catalog/models.py",
            root / "pyproject.toml", root / "uv.lock",
        ]),
    },
    "fresh_population": summary(rows),
    "conditions": {
        condition: summary([
            row for row in rows if row["variant"].endswith("/" + condition)
        ]) for condition in ("plain", "golfed", "no-implementation")
    },
    "variants": rows,
    "limitations": [
        "This measures initial available public fixture bytes, not actual model context occupancy or token counts.",
        "The fresh study has 200 distinct source variants reused across model, feedback and repetition coordinates; existing-source business variants are excluded.",
        "Evaluator-only task case contents are parsed by Catalog but never materialized; only their manifest digest contributes to provenance.",
    ],
}
text = json.dumps(audit, indent=2) + "\n"
if len(sys.argv) > 1:
    output = Path(sys.argv[1])
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x") as stream:
        stream.write(text)
    print(json.dumps({"output": str(output), "variants": len(rows), "sha256": sha256(text.encode()).hexdigest()}))
else:
    print(text, end="")
PYTHON
cmp data/analyses/whitepaper-context-v1/audit.json results/whitepaper-context-reproduction/audit.json
```

The committed [audit JSON](../../data/analyses/whitepaper-context-v1/audit.json)
contains every selected variant's size, source-line count and public-file count,
condition summaries, the exact selection rule and aggregate input digests. Sizes
are file bytes; source lines use `splitlines()`. The digests cover manifests,
selected contracts/public starters, the materializer/models and dependency files.
No starter or generated-program contents are repeated in the audit output.

Byte equality applies to these exact input versions. A future catalog or
materializer revision should produce a separately labeled audit rather than
silently replacing this result. Chat wrappers, tool schemas, provider instructions
and conversation growth are outside this measurement.
