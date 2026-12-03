# @feature catalog
# @spec docs/features/catalog.md
# @boundary Authored challenge JSON and evaluator mutation descriptions are fixture data.
import json
import subprocess
import sys
from pathlib import Path

import pytest

GROUP_B = {
    "interval-pipeline",
    "reservation-engine",
    "inherited-policy",
    "causal-set",
    "dependency-resolution",
}
ROOT = Path("catalogs/challenge-v2")


def test_challenge_group_b_is_matched_and_retains_public_oracle_and_mutations() -> None:
    from langbench.catalog.store import Catalog

    catalog = Catalog(ROOT)
    assert GROUP_B <= {task.id for task in catalog.tasks}
    for family in GROUP_B:
        record = json.loads((ROOT / family / "task.json").read_text())
        assert len(record["cases"]) == 100
        assert len(record["examples"]) >= 3
        assert {case["kind"] for case in record["cases"]} == {"regression", "feature"}
        assert len({case["stdin"] for case in record["cases"]}) == 100
        assert not {case["stdin"] for case in record["examples"]} & {
            case["stdin"] for case in record["cases"]
        }
        variants = [variant for variant in catalog.variants() if variant.task == family]
        assert len(variants) == 8
        assert len(json.loads((ROOT / family / "mutations.json").read_text())) >= 3
    authored = subprocess.run(
        [sys.executable, str(ROOT / "author_group_b.py"), "--check"],
        check=False,
        capture_output=True,
        text=True,
    )
    assert authored.returncode == 0, authored.stdout + authored.stderr


def test_dependency_challenge_retains_positive_and_negative_search_cases() -> None:
    record = json.loads((ROOT / "dependency-resolution" / "task.json").read_text())
    feature = [case for case in record["cases"] if case["kind"] == "feature"]
    positive = [case for case in feature if case["stdout"].startswith("1 ")]
    assert len(positive) >= 30
    assert len(feature) - len(positive) >= 20


@pytest.mark.integration
def test_challenge_group_b_native_gold_starters_and_python_mutants() -> None:
    from langbench.catalog.store import Catalog
    from langbench.execution.grading import FixtureValidation, grade, grade_cases
    from langbench.execution.sandbox import DockerSandbox

    catalog = Catalog(ROOT)
    sandbox = DockerSandbox("langbench-runtime:pilot")
    starter_observations: dict[str, list[str | None]] = {}
    for variant in catalog.variants():
        if variant.task not in GROUP_B:
            continue
        starter = (catalog.directory(variant) / "starter" / variant.source).read_text()
        validation = FixtureValidation(
            variant=variant.id,
            reference=grade(catalog, variant, catalog.reference(variant), sandbox),
            starter=grade(catalog, variant, starter, sandbox),
        )
        assert validation.valid, validation.model_dump_json()
        public = grade_cases(
            catalog,
            variant,
            catalog.reference(variant),
            sandbox,
            catalog.task(variant.task).examples,
        )
        assert public.success, public.model_dump_json()
        actual = [case.actual for case in validation.starter.cases]
        assert actual == starter_observations.setdefault(variant.task, actual)
    for family in GROUP_B:
        variant = catalog.variant(family + "/python/descriptive")
        reference = catalog.reference(variant)
        for mutation in json.loads((ROOT / family / "mutations.json").read_text()):
            assert reference.count(mutation["old"]) == 1
            mutant = reference.replace(mutation["old"], mutation["new"])
            result = grade(catalog, variant, mutant, sandbox)
            assert result.build.exit_code == 0
            assert result.execution is not None and result.execution.exit_code == 0
            assert result.protocol_error is None
            assert not result.success, mutation["id"]
