# @feature catalog
# @spec docs/features/catalog.md
# @boundary Decoder fixtures and fault descriptions are evaluator-only authored data.
import json
import runpy
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pytest

from langbench.catalog.store import Catalog

ROOT = Path("catalogs/maintenance-v3")


def test_decoder_authored_inventory_public_split_and_hand_checked_legacy_packet() -> None:
    authored = runpy.run_path(str(ROOT / "author_decoder.py"))
    files = cast(Callable[[], dict[Path, str]], authored["authored_files"])()
    for path, content in files.items():
        assert path.read_text() == content, path
    oracle = cast(Callable[[str], str], authored["oracle"])
    assert oracle("1 0 10 126 1 2 0 2 7 125 94 12 126") == (
        "2 0 0 9 1 2 0 2 7 126 2 1 0 9 2 7 126 9 10 1 9 0 0"
    )
    assert oracle("1 0 16 126 0 15 1 1 7 58 126 126 0 0 3 1 8 24 126") == (
        "3 0 0 7 0 15 1 1 7 0 8 15 0 0 3 1 8 2 0 0 15 2 7 8 9 16 1 15 0 0"
    )
    catalog = Catalog(ROOT)
    task = catalog.task("chunked-decoder")
    assert 80 <= len(task.cases) <= 120
    assert len(task.examples) >= 3
    assert len([v for v in catalog.variants() if v.task == task.id]) == 8
    assert not {case.stdin for case in task.examples} & {case.stdin for case in task.cases}
    assert len({case.stdin for case in task.cases}) == len(task.cases)
    assert sum(len(case.stdout) + 1 for case in (*task.cases, *task.examples)) < 131072
    split_cases = [
        case for case in task.cases if case.requirement.endswith("all-escape-frame-splits")
    ]
    assert len(split_cases) == 19 and len({case.stdout for case in split_cases}) == 1
    for case in (*task.cases, *task.examples):
        assert oracle(case.stdin) == case.stdout
        data = iter(map(int, case.stdin.split()))
        operation_count = next(data)
        assert 0 <= operation_count <= 64
        physical_bytes = 0
        for _ in range(operation_count):
            kind = next(data)
            assert kind in (0, 1)
            if kind == 0:
                length = next(data)
                assert 0 <= length <= 256
                assert all(0 <= next(data) <= 255 for _ in range(length))
                physical_bytes += length
        assert physical_bytes <= 4096
        assert next(data, None) is None


@pytest.mark.integration
def test_decoder_native_references_baselines_public_cases_and_faults() -> None:
    from langbench.execution.grading import FixtureValidation, grade_cases
    from langbench.execution.sandbox import DockerSandbox

    catalog = Catalog(ROOT)
    task = catalog.task("chunked-decoder")
    sandbox = DockerSandbox("langbench-runtime:pilot")
    population = (*task.cases, *task.examples)
    baseline: tuple[str | None, ...] | None = None
    for variant in catalog.variants():
        if variant.task != task.id:
            continue
        source = (catalog.directory(variant) / "starter" / variant.source).read_text()
        reference = grade_cases(catalog, variant, catalog.reference(variant), sandbox, population)
        starter = grade_cases(catalog, variant, source, sandbox, population)
        checked = FixtureValidation(variant=variant.id, reference=reference, starter=starter)
        assert checked.valid, checked.model_dump_json()
        observed = tuple(case.actual for case in starter.cases)
        if baseline is None:
            baseline = observed
        assert baseline == observed
    variant = catalog.variant(task.id + "/python/descriptive")
    reference_source = catalog.reference(variant)
    mutations = json.loads((ROOT / task.id / "mutations.json").read_text())
    assert len(mutations) >= 5
    for mutation in mutations:
        assert reference_source.count(mutation["old"]) == 1
        result = grade_cases(
            catalog,
            variant,
            reference_source.replace(mutation["old"], mutation["new"]),
            sandbox,
            population,
        )
        assert result.build.exit_code == 0
        assert result.execution is not None and result.execution.exit_code == 0
        assert result.protocol_error is None
        assert not result.success, mutation["id"]
