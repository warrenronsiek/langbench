# @feature catalog
# @spec docs/features/catalog.md
import json
import runpy
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pytest

from langbench.catalog.store import Catalog


def test_sheet_has_independent_maintenance_inputs_and_visible_change_request() -> None:
    catalog = Catalog(Path("catalogs/maintenance-v3"))
    task = catalog.task("incremental-sheet")
    assert 80 <= len(task.cases) <= 150
    assert len(task.examples) >= 3
    assert {case.kind for case in task.cases} == {"regression", "feature"}
    assert len([v for v in catalog.variants() if v.task == task.id]) == 8
    assert not {c.stdin for c in task.examples} & {c.stdin for c in task.cases}
    request = (catalog.root / task.id / "contract.md").read_text()
    assert "public source" in request


def test_sheet_authored_oracle_hand_witnesses_and_exact_regeneration() -> None:
    author = runpy.run_path("catalogs/maintenance-v3/author_sheet.py")
    oracle = cast(Callable[[str], str], author["oracle"])
    encode = cast(Callable[..., str], author["encode"])
    patch = cast(Callable[..., tuple[int, list[int]]], author["patch"])
    generated = cast(Callable[[], dict[Path, str]], author["authored_files"])()
    assert all(path.read_text() == contents for path, contents in generated.items())
    # Both duplicate guards see generation zero; one cell changes exactly once.
    answer = oracle(encode([2], [patch([(0, 0, 0, [7]), (0, 0, 0, [8])]), (2, [0])]))
    assert answer == "P 1 0 1 0 E 0 1 8 0 1 F 1 0 0 1 1 1 8 8"
    # Validation is read-only, and a rejected division leaves the warm cache intact.
    answer = oracle(encode([2], [(2, [0]), patch([(1, 0, -1, [1, 0, 203])]), (2, [0])]))
    assert answer == "E 0 1 2 0 1 P 0 2 0 2 E 0 1 2 1 0 F 1 0 0 0 1 1 2 2"
    # A pre-existing cycle in untouched cell one does not block a literal patch.
    answer = oracle(encode([2, 3], [(1, [1, 1, 101]), patch([(0, 0, 0, [9])])]))
    assert answer.startswith("W 1 1 P 1 0 1 0 F 2")
    task = Catalog(Path("catalogs/maintenance-v3")).task("incremental-sheet")
    assert sum(len(c.stdout.encode()) + 1 for c in (*task.cases, *task.examples)) < 131072
    for case in (*task.cases, *task.examples):
        assert oracle(case.stdin) == case.stdout


def test_sheet_native_faults_are_retained_and_specific() -> None:
    catalog = Catalog(Path("catalogs/maintenance-v3"))
    source = catalog.reference(catalog.variant("incremental-sheet/python/descriptive"))
    mutants = json.loads((catalog.root / "incremental-sheet/mutations.json").read_text())
    assert len(mutants) >= 3
    for mutation in mutants:
        assert source.count(mutation["old"]) == 1


@pytest.mark.integration
def test_sheet_native_maintenance_baselines_and_references() -> None:
    from langbench.execution.grading import FixtureValidation, grade_cases
    from langbench.execution.sandbox import DockerSandbox

    catalog = Catalog(Path("catalogs/maintenance-v3"))
    sandbox = DockerSandbox("langbench-runtime:pilot")
    task = catalog.task("incremental-sheet")
    observed: tuple[str | None, ...] | None = None
    for variant in catalog.variants():
        if variant.task != task.id:
            continue
        source = (catalog.directory(variant) / "starter" / variant.source).read_text()
        population = (*task.cases, *task.examples)
        reference = grade_cases(catalog, variant, catalog.reference(variant), sandbox, population)
        starter = grade_cases(catalog, variant, source, sandbox, population)
        assert FixtureValidation(variant=variant.id, reference=reference, starter=starter).valid, {
            "variant": variant.id,
            "build": reference.build,
            "execution": reference.execution,
            "failed": [case for case in reference.cases if not case.passed][:2],
            "regressions": [
                case for case in starter.cases if case.kind == "regression" and not case.passed
            ][:2],
        }
        outputs = tuple(case.actual for case in starter.cases)
        assert observed is None or outputs == observed
        observed = outputs
    variant = catalog.variant("incremental-sheet/python/descriptive")
    source = catalog.reference(variant)
    for mutation in json.loads((catalog.root / task.id / "mutations.json").read_text()):
        result = grade_cases(
            catalog,
            variant,
            source.replace(mutation["old"], mutation["new"]),
            sandbox,
            task.cases,
        )
        assert result.build.exit_code == 0
        assert result.execution is not None and result.execution.exit_code == 0
        assert result.protocol_error is None
        assert not result.success, mutation["id"]
