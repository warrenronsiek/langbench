# @feature catalog
# @spec docs/features/catalog.md
import hashlib
import json
import runpy
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pytest

from langbench.catalog.store import Catalog

ROOT = Path("catalogs/compiler-v5")
LEVELS = ("closure-values", "closure-cells")


def test_compiler_catalog_regeneration_and_blind_legacy_provenance(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.syspath_prepend(str(ROOT.resolve()))
    author = runpy.run_path(str(ROOT / "compiler_author.py"))
    files = cast(Callable[[], dict[Path, str]], author["authored_files"])()
    assert files and all(path.read_text() == content for path, content in files.items())
    assert hashlib.sha256((ROOT / "legacy/provenance.json").read_bytes()).hexdigest() == (
        "7398df0f0ff422e5af6d13d98d50eab937f096e9605616df5719472427dcec68"
    )
    assert hashlib.sha256((ROOT / "legacy_author.py").read_bytes()).hexdigest() == (
        "6fc3e92709b8a239cb9280b1331984be8116cf4828c098ad4e2d2454e1883c16"
    )
    catalog = Catalog(ROOT)
    assert len(catalog.variants()) == 16
    for variant in catalog.variants():
        prefix = (ROOT / "legacy" / variant.language / variant.source).read_bytes()
        starter = (catalog.directory(variant) / "starter" / variant.source).read_bytes()
        assert starter.startswith(prefix)
        suffix = starter[len(prefix) :].decode()
        assert "UNSUPPORTED" in suffix and len(suffix) < 512


@pytest.mark.parametrize("level", LEVELS)
def test_compiler_catalog_complete_observables_and_distinct_cases(level: str) -> None:
    catalog = Catalog(ROOT)
    task = catalog.task(level)
    assert len(task.cases) == 64 and len(task.examples) == 3
    assert sum(case.kind == "regression" for case in task.cases) == 24
    assert len({case.stdin for case in task.cases}) == len(task.cases)
    assert not {case.stdin for case in task.cases} & {case.stdin for case in task.examples}
    assert sum(len(case.stdout.encode()) + 1 for case in (*task.cases, *task.examples)) < 131072
    for case in task.cases:
        mode, *program = map(int, case.stdin.split())
        assert mode == (0 if case.kind == "regression" else 1)
        assert 1 <= program[0] <= 48 and 0 <= program[1] <= 300
        assert len(program) == 2 + 5 * program[0]
        if mode == 1:
            assert case.stdout.startswith("IR ") and " RUN " in case.stdout
            if level == "closure-values":
                assert all(program[2 + index * 5] not in (7, 8) for index in range(program[0]))
    variant = catalog.variant(level + "/python/descriptive")
    reference = catalog.reference(variant)
    mutations = json.loads((ROOT / level / "mutations.json").read_text())
    assert len(mutations) >= 4
    assert all(reference.count(m["old"]) == m.get("occurrences", 1) for m in mutations)


@pytest.mark.integration
@pytest.mark.parametrize("level", LEVELS)
def test_compiler_native_gold_starter_legacy_and_known_faults(level: str) -> None:
    from langbench.execution.grading import FixtureValidation, grade_cases
    from langbench.execution.sandbox import DockerSandbox
    from scripts.compiler_analysis import executed_observables

    catalog = Catalog(ROOT)
    sandbox = DockerSandbox("langbench-runtime:pilot")
    task = catalog.task(level)
    observed: tuple[str | None, ...] | None = None
    for variant in catalog.variants():
        if variant.task != level:
            continue
        population = (*task.cases, *task.examples)
        gold = grade_cases(catalog, variant, catalog.reference(variant), sandbox, population)
        source = (catalog.directory(variant) / "starter" / variant.source).read_text()
        starter = grade_cases(catalog, variant, source, sandbox, population)
        assert FixtureValidation(variant=variant.id, reference=gold, starter=starter).valid, {
            "variant": variant.id,
            "build": gold.build,
            "execution": gold.execution,
            "failed": [case for case in gold.cases if not case.passed][:1],
        }
        outputs = tuple(case.actual for case in starter.cases)
        assert observed is None or observed == outputs
        observed = outputs
    variant = catalog.variant(level + "/python/descriptive")
    reference = catalog.reference(variant)
    for mutation in json.loads((ROOT / level / "mutations.json").read_text()):
        mutated = reference.replace(mutation["old"], mutation["new"])
        result = grade_cases(catalog, variant, mutated, sandbox, task.cases)
        assert result.build.exit_code == 0
        assert result.execution is not None and result.execution.exit_code == 0
        assert result.protocol_error is None
        assert not result.success, mutation["id"]
        assert any(
            case.kind == "feature"
            and executed_observables(case.actual) is not None
            and executed_observables(case.actual) != executed_observables(case.expected)
            for case in result.cases
        ), mutation["id"]
