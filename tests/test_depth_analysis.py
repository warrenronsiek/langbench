# @feature reporting
# @spec docs/features/reporting.md
# @boundary Synthetic saved observations; no providers, Docker, Nexus or generated programs.
import runpy
from collections.abc import Callable
from pathlib import Path
from typing import Any, cast

import pytest

from langbench.catalog.store import Catalog
from langbench.experiments.plan import Plan
from langbench.experiments.runner import AttemptResult


def population(tmp_path: Path) -> tuple[Plan, Path, Catalog]:
    previous = runpy.run_path("tests/test_maintenance_analysis.py")
    create = cast(Callable[[Path], tuple[Plan, Path, Catalog]], previous["maintenance_population"])
    return create(tmp_path)


def analyze(plan: Plan, directory: Path, catalog: Catalog) -> dict[str, Any]:
    module = runpy.run_path("scripts/depth_analysis.py")
    operation = cast(Callable[[Plan, Path, Catalog], dict[str, Any]], module["analyze"])
    return operation(plan, directory, catalog)


def set_cell_outcome(plan: Plan, directory: Path, model: str, language: str, success: bool) -> None:
    for attempt in plan.attempts:
        if attempt.model != model or attempt.variant.split("/")[1] != language:
            continue
        path = directory / attempt.id / "result.json"
        result = AttemptResult.model_validate_json(path.read_text())
        assert result.grade is not None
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


def test_depth_analysis_reports_each_model_language_cell(tmp_path: Path) -> None:
    plan, directory, catalog = population(tmp_path)
    report = analyze(plan, directory, catalog)
    assert report["decision"] == "admit"
    gate = report["gates"]["every_model_language_has_success_and_program_failure"]
    assert gate["passed"]
    assert len(gate["observed"]) == 8
    assert all(
        cell["successes"] == cell["program_failures"] == 2 for cell in gate["observed"].values()
    )


@pytest.mark.parametrize(
    "model,language,success", [("terra", "rust", True), ("luna", "python", False)]
)
def test_depth_analysis_rejects_a_ceiling_or_floor_hidden_by_pooled_results(
    tmp_path: Path, model: str, language: str, success: bool
) -> None:
    plan, directory, catalog = population(tmp_path)
    set_cell_outcome(plan, directory, model, language, success)
    report = analyze(plan, directory, catalog)
    # Both models still have multiple pooled successes/failures; the cell matters.
    assert report["gates"]["each_model_at_least_two_successes"]["passed"]
    assert report["gates"]["each_model_at_least_two_graded_program_failures"]["passed"]
    gate = report["gates"]["every_model_language_has_success_and_program_failure"]
    assert not gate["passed"]
    assert gate["observed"][f"{model}/{language}"]["successes"] == (4 if success else 0)
    assert report["decision"] == "do-not-admit"


def test_depth_analysis_keeps_integrity_failures_separate(tmp_path: Path) -> None:
    plan, directory, catalog = population(tmp_path)
    (directory / plan.attempts[0].id / "revisions/3/source.sha256").write_text("0" * 64)
    report = analyze(plan, directory, catalog)
    assert report["decision"] == "do-not-admit"
    assert report["artifact_issues"]
    assert report["population"]["scheduled"] == 32


@pytest.mark.parametrize("success_count", [1, 3])
def test_depth_analysis_accepts_the_declared_cell_boundaries(
    tmp_path: Path, success_count: int
) -> None:
    plan, directory, catalog = population(tmp_path)
    languages = ["python", "javascript", "rust", "c"]
    for attempt in plan.attempts:
        family, language, _ = attempt.variant.split("/")
        family_index = int(family.rsplit("-", 1)[1])
        success = (family_index + languages.index(language)) % 4 < success_count
        path = directory / attempt.id / "result.json"
        result = AttemptResult.model_validate_json(path.read_text())
        assert result.grade is not None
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
    assert report["decision"] == "admit"
    gate = report["gates"]["every_model_language_has_success_and_program_failure"]
    assert all(cell["successes"] == success_count for cell in gate["observed"].values())
