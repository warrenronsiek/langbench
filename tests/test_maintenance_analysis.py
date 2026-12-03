# @feature reporting
# @spec docs/features/reporting.md
# @boundary Synthetic saved artifacts test v3 gates without providers, Docker or Nexus.
import runpy
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any, cast

import pytest

from langbench.catalog.store import Catalog
from langbench.experiments.plan import Plan
from langbench.experiments.runner import AttemptResult


def maintenance_population(tmp_path: Path) -> tuple[Plan, Path, Catalog]:
    module = runpy.run_path("tests/test_pilot_analysis.py")
    create = cast(
        Callable[[Path, tuple[tuple[str, ...], ...]], tuple[Plan, Path, Catalog]],
        module["synthetic_pilot"],
    )
    plan, directory, catalog = create(tmp_path, (("python", "javascript", "rust", "c"),) * 4)
    for attempt in plan.attempts:
        path = directory / attempt.id / "result.json"
        result = AttemptResult.model_validate_json(path.read_text())
        assert result.grade is not None
        success = int(attempt.variant.split("/")[0].rsplit("-", 1)[1]) >= 2
        cases = tuple(
            case.model_copy(
                update={"actual": case.expected if success else "wrong", "passed": success}
            )
            for case in result.grade.cases
        )
        path.write_text(
            result.model_copy(
                update={"grade": result.grade.model_copy(update={"cases": cases})}
            ).model_dump_json()
        )
    return plan, directory, catalog


def analyze(plan: Plan, directory: Path, catalog: Catalog) -> dict[str, Any]:
    module = runpy.run_path("scripts/maintenance_analysis.py")
    function = cast(Callable[[Plan, Path, Catalog], dict[str, Any]], module["analyze"])
    return function(plan, directory, catalog)


def test_maintenance_analysis_uses_exact_32_attempt_population_and_explicit_rates(
    tmp_path: Path,
) -> None:
    plan, directory, catalog = maintenance_population(tmp_path)
    report = analyze(plan, directory, catalog)
    assert report["decision"] == "admit"
    assert report["population"]["scheduled"] == report["population"]["graded"] == 32
    assert report["population"]["successes"] == 16
    assert report["population"]["scheduled_success_rate"] == 0.5
    assert report["population"]["graded_success_rate"] == 0.5
    assert report["groups"]["model"]["terra"]["scheduled"] == 16
    assert report["pooled_semantic_failure_families"] == ["family-0", "family-1"]


@pytest.mark.parametrize("three_rounds,admit", [(29, True), (28, False)])
def test_maintenance_analysis_checks_29_of_32_revision_threshold(
    tmp_path: Path, three_rounds: int, admit: bool
) -> None:
    plan, directory, catalog = maintenance_population(tmp_path)
    for attempt in plan.attempts[: 32 - three_rounds]:
        result_path = directory / attempt.id / "result.json"
        result = AttemptResult.model_validate_json(result_path.read_text())
        result = result.model_copy(
            update={
                "status": "budget_exhausted",
                "turns": result.turns[:2],
                "known_tokens": 20,
                "implementation_seconds": 601,
            }
        )
        result_path.write_text(result.model_dump_json())
        (result_path.parent / "turns.json").write_text(
            "[" + ",".join(turn.model_dump_json() for turn in result.turns) + "]"
        )
        shutil.rmtree(result_path.parent / "revisions" / "3")
    report = analyze(plan, directory, catalog)
    assert not report["artifact_issues"]
    assert report["population"]["three_revisions"] == three_rounds
    assert (report["decision"] == "admit") is admit


@pytest.mark.parametrize(
    "damage", ["missing-result", "bad-digest", "hidden-feedback", "provider-error"]
)
def test_maintenance_analysis_rejects_missing_nonsemantic_or_corrupt_artifacts(
    tmp_path: Path, damage: str
) -> None:
    plan, directory, catalog = maintenance_population(tmp_path)
    attempt_directory = directory / plan.attempts[0].id
    path = attempt_directory / "result.json"
    result = AttemptResult.model_validate_json(path.read_text())
    if damage == "missing-result":
        path.unlink()
    elif damage == "bad-digest":
        (attempt_directory / "revisions" / "2" / "source.sha256").write_text("0" * 64)
    elif damage == "hidden-feedback":
        assert result.grade is not None
        (attempt_directory / "revisions" / "1" / "public-grade.json").write_text(
            result.grade.model_dump_json()
        )
    else:
        path.write_text(
            result.model_copy(update={"status": "provider_error", "grade": None}).model_dump_json()
        )
    report = analyze(plan, directory, catalog)
    assert report["decision"] == "do-not-admit"
    assert report["population"]["scheduled"] == 32
    assert report["population"]["graded"] == 31
    assert report["population"]["scheduled_success_rate"] == report["population"]["successes"] / 32
    assert report["population"]["graded_success_rate"] == report["population"]["successes"] / 31
    if damage in {"bad-digest", "hidden-feedback"}:
        assert report["artifact_issues"]


@pytest.mark.parametrize("failures_per_model,admit", [(2, True), (1, False)])
def test_maintenance_analysis_requires_two_program_failures_per_model_in_two_families(
    tmp_path: Path, failures_per_model: int, admit: bool
) -> None:
    plan, directory, catalog = maintenance_population(tmp_path)
    failure_cells = {
        (model, f"family-{family}/python/descriptive")
        for model in ("terra", "luna")
        for family in range(failures_per_model)
    }
    for attempt in plan.attempts:
        path = directory / attempt.id / "result.json"
        result = AttemptResult.model_validate_json(path.read_text())
        assert result.grade is not None
        success = (attempt.model, attempt.variant) not in failure_cells
        cases = tuple(
            case.model_copy(
                update={"passed": success, "actual": case.expected if success else "wrong"}
            )
            for case in result.grade.cases
        )
        path.write_text(
            result.model_copy(
                update={"grade": result.grade.model_copy(update={"cases": cases})}
            ).model_dump_json()
        )
    report = analyze(plan, directory, catalog)
    assert (report["decision"] == "admit") is admit
    assert report["groups"]["model"]["terra"]["semantic_failures"] == failures_per_model
    assert len(report["pooled_semantic_failure_families"]) == failures_per_model


@pytest.mark.parametrize("successes_per_model,admit", [(2, True), (1, False)])
def test_maintenance_analysis_requires_two_full_successes_per_model(
    tmp_path: Path, successes_per_model: int, admit: bool
) -> None:
    plan, directory, catalog = maintenance_population(tmp_path)
    success_cells = {
        (model, f"family-0/{language}/descriptive")
        for model in ("terra", "luna")
        for language in ("python", "javascript")[:successes_per_model]
    }
    for attempt in plan.attempts:
        path = directory / attempt.id / "result.json"
        result = AttemptResult.model_validate_json(path.read_text())
        assert result.grade is not None
        success = (attempt.model, attempt.variant) in success_cells
        cases = tuple(
            case.model_copy(
                update={"passed": success, "actual": case.expected if success else "wrong"}
            )
            for case in result.grade.cases
        )
        path.write_text(
            result.model_copy(
                update={"grade": result.grade.model_copy(update={"cases": cases})}
            ).model_dump_json()
        )
    report = analyze(plan, directory, catalog)
    assert (report["decision"] == "admit") is admit
    assert report["groups"]["model"]["terra"]["successes"] == successes_per_model
