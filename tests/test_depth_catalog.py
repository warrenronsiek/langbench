# @feature catalog
# @spec docs/features/catalog.md
import json
import runpy
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pytest

from langbench.catalog.store import Catalog

FAMILIES = {
    "let-polymorphism": "author_compiler.py",
    "prioritized-regex": "author_regex.py",
    "provenance-datalog": "author_provenance.py",
    "pruned-ssa": "author_ssa.py",
}


@pytest.mark.parametrize("family", FAMILIES)
def test_depth_catalog_is_reproducible_and_keeps_full_public_hidden_populations(
    family: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.syspath_prepend(str(Path("catalogs/depth-v4").resolve()))
    author = runpy.run_path("catalogs/depth-v4/" + FAMILIES[family])
    generated = cast(Callable[[], dict[Path, str]], author["authored_files"])()
    assert all(path.read_text() == data for path, data in generated.items())
    catalog = Catalog(Path("catalogs/depth-v4"))
    task = catalog.task(family)
    assert 140 <= len(task.cases) <= 170
    assert len(task.examples) == 3
    assert sum(case.kind == "regression" for case in task.cases) == 40
    assert not {case.stdin for case in task.cases} & {case.stdin for case in task.examples}
    assert len({case.stdin for case in task.cases}) == len(task.cases)
    assert len([variant for variant in catalog.variants() if variant.task == family]) == 8
    assert sum(len(case.stdout.encode()) + 1 for case in (*task.cases, *task.examples)) < 131072
    variant = catalog.variant(family + "/python/descriptive")
    reference = catalog.reference(variant)
    mutations = json.loads((catalog.root / family / "mutations.json").read_text())
    assert len(mutations) >= 4
    assert all(
        reference.count(mutation["old"]) == mutation.get("occurrences", 1) for mutation in mutations
    )


@pytest.mark.integration
@pytest.mark.parametrize("family", FAMILIES)
def test_depth_native_gold_legacy_equivalence_and_known_faults(family: str) -> None:
    from langbench.execution.grading import FixtureValidation, grade_cases
    from langbench.execution.sandbox import DockerSandbox

    catalog = Catalog(Path("catalogs/depth-v4"))
    sandbox = DockerSandbox("langbench-runtime:pilot")
    task = catalog.task(family)
    observed: tuple[str | None, ...] | None = None
    for variant in catalog.variants():
        if variant.task != family:
            continue
        population = (*task.cases, *task.examples)
        reference = grade_cases(catalog, variant, catalog.reference(variant), sandbox, population)
        source = (catalog.directory(variant) / "starter" / variant.source).read_text()
        starter = grade_cases(catalog, variant, source, sandbox, population)
        assert FixtureValidation(variant=variant.id, reference=reference, starter=starter).valid, {
            "variant": variant.id,
            "build": reference.build,
            "execution": reference.execution,
            "failed": [case for case in reference.cases if not case.passed][:1],
        }
        outputs = tuple(case.actual for case in starter.cases)
        assert observed is None or observed == outputs
        observed = outputs
    variant = catalog.variant(family + "/python/descriptive")
    source = catalog.reference(variant)
    for mutation in json.loads((catalog.root / family / "mutations.json").read_text()):
        result = grade_cases(
            catalog, variant, source.replace(mutation["old"], mutation["new"]), sandbox, task.cases
        )
        assert result.build.exit_code == 0
        assert result.execution is not None and result.execution.exit_code == 0
        assert result.protocol_error is None
        assert not result.success, mutation["id"]
