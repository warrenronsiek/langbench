# @feature catalog
# @spec docs/features/catalog.md
"""Workspace maintenance fixtures expose legacy semantics in public native code."""

import json
import runpy
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pytest

from langbench.catalog.store import Catalog


def test_workspace_maintenance_family_has_matched_variants_and_public_split() -> None:
    catalog = Catalog(Path("catalogs/maintenance-v3"))
    task = catalog.task("workspace-index")
    assert 80 <= len(task.cases) <= 120
    assert len(task.examples) == 3
    assert len([variant for variant in catalog.variants() if variant.task == task.id]) == 8
    assert {case.kind for case in task.cases} == {"regression", "feature"}


def test_workspace_oracle_preserves_legacy_and_has_independent_hand_witness() -> None:
    authored = runpy.run_path("catalogs/maintenance-v3/author_workspace.py")
    oracle = cast(Callable[..., str], authored["oracle"])
    files = cast(Callable[[], dict[Path, str]], authored["authored_files"])()
    for path, content in files.items():
        assert path.read_text() == content, path
    task = Catalog(Path("catalogs/maintenance-v3")).task("workspace-index")
    assert sum(case.kind == "regression" for case in task.cases) == 50
    assert sum(case.kind == "feature" for case in task.cases) == 50
    assert not {case.stdin for case in task.cases} & {case.stdin for case in task.examples}
    for case in (*task.cases, *task.examples):
        assert oracle(case.stdin) == case.stdout
        if case.kind == "regression":
            assert oracle(case.stdin, False) == case.stdout
    line = "10 0 /a/x 1 0 /b 9 2 /b /a/x 7 /b 4 0 /a 5 @0/x 9 /a /z 5 @0/x 7 /b 8"
    assert oracle(line) == (
        "PUT 0 PUT 1 EDGE 1 0 BUILD 2 0 1 1 1 2 10 TOTAL 10 ALIAS 0 "
        "LOOK 0 MISS MOVED 1 0 LOOK 0 MISS BUILD 2 0 3 1 1 4 10 TOTAL 10 "
        "STATE 5 4 2 0 /z/x 1 5 0 3 1 0 1 /b 9 3 0 4 10 1 0 "
        "ALIASES 1 0 /z CACHE 1 /z/x 0"
    )


def test_workspace_retains_full_width_legacy_state_and_output_boundary() -> None:
    task = Catalog(Path("catalogs/maintenance-v3")).task("workspace-index")
    assert any(
        case.kind == "regression"
        and case.stdin.split()[0] == "60"
        and len(case.stdout.encode()) > 50000
        for case in task.cases
    )


@pytest.mark.integration
def test_workspace_native_references_legacy_equivalence_and_faults() -> None:
    from langbench.execution.grading import FixtureValidation, grade_cases
    from langbench.execution.sandbox import DockerSandbox

    catalog = Catalog(Path("catalogs/maintenance-v3"))
    sandbox = DockerSandbox("langbench-runtime:pilot")
    task = catalog.task("workspace-index")
    observed: tuple[str | None, ...] | None = None
    for variant in catalog.variants():
        if variant.task != "workspace-index":
            continue
        population = (*task.cases, *task.examples)
        source = (catalog.directory(variant) / "starter" / variant.source).read_text()
        reference = grade_cases(catalog, variant, catalog.reference(variant), sandbox, population)
        starter = grade_cases(catalog, variant, source, sandbox, population)
        validation = FixtureValidation(variant=variant.id, reference=reference, starter=starter)
        assert validation.valid, {
            "variant": variant.id,
            "gold_build": reference.build,
            "gold_execution": reference.execution,
            "gold_protocol": reference.protocol_error,
            "gold_failed": [case for case in reference.cases if not case.passed][:2],
            "starter_build": starter.build,
            "starter_execution": starter.execution,
            "starter_regressions": [
                case for case in starter.cases if case.kind == "regression" and not case.passed
            ][:2],
        }
        actual = tuple(case.actual for case in starter.cases)
        assert observed is None or actual == observed, variant.id
        observed = actual
    variant = catalog.variant("workspace-index/python/descriptive")
    reference_source = catalog.reference(variant)
    for fault in json.loads((catalog.root / "workspace-index/mutations.json").read_text()):
        assert reference_source.count(fault["old"]) == 1
        mutant = reference_source.replace(fault["old"], fault["new"])
        result = grade_cases(catalog, variant, mutant, sandbox, task.cases)
        assert result.build.exit_code == 0
        assert result.execution is not None and result.execution.exit_code == 0
        assert result.protocol_error is None
        assert not result.success, fault["id"]
