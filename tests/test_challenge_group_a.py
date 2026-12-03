# @feature catalog
# @spec docs/features/catalog.md
"""Challenge A specimens are evaluator data; native execution stays in Docker."""

import json
import runpy
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pytest

from langbench.catalog.store import Catalog

FAMILIES = {
    "transactional-kv",
    "resource-scheduler",
    "temporal-join",
    "expression-language",
    "optimal-allocation",
}


def test_group_a_has_complete_balanced_hidden_and_public_cases() -> None:
    catalog = Catalog(Path("catalogs/challenge-v2"))
    for family in FAMILIES:
        task = catalog.task(family)
        assert 65 <= len(task.cases) <= 150
        assert len(task.examples) >= 3
        assert {case.kind for case in task.cases} == {"regression", "feature"}
        assert len([variant for variant in catalog.variants() if variant.task == family]) == 8


def test_group_a_retained_generator_oracles_mutations_and_public_split() -> None:
    authored = runpy.run_path("catalogs/challenge-v2/author_group_a.py")
    oracles = cast(dict[str, Callable[..., str]], authored["ORACLES"])
    mutations = cast(dict[str, tuple[str, ...]], authored["MUTATIONS"])
    files = cast(Callable[[], dict[Path, str]], authored["authored_files"])()
    for path, content in files.items():
        assert path.read_text() == content, path
    catalog = Catalog(Path("catalogs/challenge-v2"))
    for family in FAMILIES:
        task = catalog.task(family)
        assert not {case.stdin for case in task.examples} & {case.stdin for case in task.cases}
        assert len({case.stdin for case in task.cases}) == len(task.cases)
        for case in (*task.cases, *task.examples):
            assert oracles[family](case.stdin) == case.stdout, (family, case.id)
        for mutation in mutations[family]:
            assert any(
                oracles[family](case.stdin, mutation) != case.stdout for case in task.cases
            ), (family, mutation)


def test_group_a_oracles_obey_hand_computed_interacting_contracts() -> None:
    authored = runpy.run_path("catalogs/challenge-v2/author_group_a.py")
    oracles = cast(dict[str, Callable[..., str]], authored["ORACLES"])
    assert (
        oracles["transactional-kv"]("2 5 1 2 2 0 0 1 0 6 7 1 8 0 0 0 3 0 0") == "B W W G 6 C | 6 8"
    )
    assert (
        oracles["resource-scheduler"]("2 1 1 2 1 1 1 1 1 2 1 1 0 0 1")
        == "L 3 0 0 1 F 0 1 2 S 1 2 4 S | 4 | S 2 S 1"
    )
    assert (
        oracles["temporal-join"]("5 0 4 0 0 1 0 3 -2 0 1 1 0 3 4 2 0 0 0 3 0 1 0 1 0 0 0")
        == "Q 1 1 1 2"
    )
    assert oracles["expression-language"]("0 0 0 1 || ( 5 / 0 )") == "1"
    assert oracles["expression-language"]("0 0 0 0 && ( 5 / )") == "PARSE"
    assert oracles["expression-language"]("0 0 0 - 5 % 2") == "-1"
    assert oracles["optimal-allocation"]("3 1 5 2 2 2 1 1 8 1 1 2 7 1 1 2") == "15 4 | - 0 0"


def test_group_a_hidden_boundaries_retain_complete_dense_witnesses() -> None:
    catalog = Catalog(Path("catalogs/challenge-v2"))
    assert any(case.stdout.startswith("Q 256 ") for case in catalog.task("temporal-join").cases)
    assert any(
        int(case.stdin.split()[4]) == 64 for case in catalog.task("resource-scheduler").cases
    )


def test_group_a_retains_executable_native_fault_mutations() -> None:
    catalog = Catalog(Path("catalogs/challenge-v2"))
    for family in FAMILIES:
        reference = catalog.reference(catalog.variant(family + "/python/descriptive"))
        mutations = json.loads((catalog.root / family / "mutations.json").read_text())
        assert mutations
        for mutation in mutations:
            assert reference.count(mutation["old"]) == 1
            assert mutation["old"] != mutation["new"]


@pytest.mark.integration
def test_group_a_native_references_baselines_naming_and_public_examples() -> None:
    from langbench.execution.grading import FixtureValidation, grade_cases
    from langbench.execution.sandbox import DockerSandbox

    catalog = Catalog(Path("catalogs/challenge-v2"))
    sandbox = DockerSandbox("langbench-runtime:pilot")
    observed: dict[str, tuple[str | None, ...]] = {}
    for variant in catalog.variants():
        if variant.task not in FAMILIES:
            continue
        task = catalog.task(variant.task)
        population = (*task.cases, *task.examples)
        reference = grade_cases(catalog, variant, catalog.reference(variant), sandbox, population)
        starter_source = (catalog.directory(variant) / "starter" / variant.source).read_text()
        starter = grade_cases(catalog, variant, starter_source, sandbox, population)
        checked = FixtureValidation(variant=variant.id, reference=reference, starter=starter)
        assert checked.valid, {
            "variant": variant.id,
            "reference_build": reference.build,
            "reference_execution": reference.execution,
            "reference_protocol": reference.protocol_error,
            "reference_failed": [case for case in reference.cases if not case.passed][:3],
            "starter_build": starter.build,
            "starter_execution": starter.execution,
            "starter_failed_regressions": [
                case for case in starter.cases if case.kind == "regression" and not case.passed
            ][:3],
        }
        outputs = tuple(case.actual for case in starter.cases)
        if variant.task in observed:
            assert outputs == observed[variant.task], variant.id
        else:
            observed[variant.task] = outputs
    for family in FAMILIES:
        variant = catalog.variant(family + "/python/descriptive")
        reference_source = catalog.reference(variant)
        for mutation in json.loads((catalog.root / family / "mutations.json").read_text()):
            mutated = reference_source.replace(mutation["old"], mutation["new"])
            result = grade_cases(catalog, variant, mutated, sandbox, catalog.task(family).cases)
            assert result.build.exit_code == 0, (family, mutation["id"], result.build)
            assert result.execution is not None and result.execution.exit_code == 0
            assert result.protocol_error is None
            assert not result.success, (family, mutation["id"])


@pytest.mark.integration
def test_group_a_maximal_join_output_is_preserved() -> None:
    from langbench.catalog.models import Case
    from langbench.execution.grading import grade_cases
    from langbench.execution.sandbox import DockerSandbox

    authored = runpy.run_path("catalogs/challenge-v2/author_group_a.py")
    oracle = cast(Callable[[str], str], authored["temporal_oracle"])
    records = [(0, side, identity, 0, 5, -50) for side in range(2) for identity in range(16)] + [
        (2, 0, 0, 0, 5, 0)
    ] * 28
    stdin = " ".join(map(str, [1, 0, 60, *[part for record in records for part in record]]))
    expected = oracle(stdin)
    assert len(expected.encode()) > 65536
    case = Case(
        id="maximum-full-pair-output",
        kind="feature",
        requirement="full-output-without-truncation",
        stdin=stdin,
        stdout=expected,
    )
    catalog = Catalog(Path("catalogs/challenge-v2"))
    variant = catalog.variant("temporal-join/c/descriptive")
    result = grade_cases(
        catalog,
        variant,
        catalog.reference(variant),
        DockerSandbox("langbench-runtime:pilot"),
        (case,),
    )
    assert result.success, (result.build.exit_code, result.execution and result.execution.exit_code)
