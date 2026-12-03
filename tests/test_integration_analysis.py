# @feature reporting
# @spec docs/features/reporting.md
# @boundary Synthetic V8 observations; no provider, Docker or candidate execution.
from typing import Any

import pytest

from langbench.catalog.models import Case
from langbench.execution.grading import CaseResult, Grade
from langbench.execution.sandbox import CommandResult
from scripts.integration_analysis import admission_gates, observations


def mixed_observations() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for model in ("terra", "luna"):
        for language_index, language in enumerate(("c", "javascript", "python", "rust")):
            for task_index, task in enumerate(
                ("planar-overlay", "trace-deoptimization", "uniform-controller")
            ):
                for repetition in range(2):
                    passed = (
                        (language_index + task_index + repetition) % 2 == 0
                        if model == "terra"
                        else repetition == 0 and task_index == language_index % 3
                    )
                    rows.append(
                        {
                            "model": model,
                            "language": language,
                            "task": task,
                            "recorded": True,
                            "graded": True,
                            "status": "completed",
                            "success": passed,
                            "behavioral_success": passed,
                            "changed_source": True,
                            "strict_semantic_failure": not passed,
                            "artifact_issues": [],
                        }
                    )
    return rows


def test_accepts_mixed_semantic_results_in_every_primary_domain_and_language() -> None:
    assert all(gate["passed"] for gate in admission_gates(mixed_observations()).values())


@pytest.mark.parametrize("dimension,value", [("language", "python"), ("task", "planar-overlay")])
def test_rejects_a_ceiling_hidden_by_other_mixed_results(dimension: str, value: str) -> None:
    rows = mixed_observations()
    for row in rows:
        if row["model"] == "terra" and row[dimension] == value:
            row.update(success=True, behavioral_success=True, strict_semantic_failure=False)
    gates = admission_gates(rows)
    assert not gates[f"primary_{dimension}_exact_interior"]["passed"]
    assert not gates[f"primary_{dimension}_behavioral_interior"]["passed"]


def test_canonical_only_errors_do_not_establish_behavioral_difficulty() -> None:
    rows = mixed_observations()
    for row in rows:
        if row["model"] == "terra" and row["language"] == "rust":
            row.update(behavioral_success=True, strict_semantic_failure=False)
    gates = admission_gates(rows)
    assert gates["primary_language_exact_interior"]["passed"]
    assert not gates["primary_language_behavioral_interior"]["passed"]
    assert not gates["primary_language_semantic_witness"]["passed"]


def test_unchanged_starters_and_unfinished_attempts_cannot_supply_witnesses() -> None:
    rows = mixed_observations()
    for row in rows:
        if row["model"] == "terra" and row["language"] == "c":
            row["changed_source"] = False
        if row["model"] == "terra" and row["language"] == "javascript":
            row["status"] = "budget_exhausted"
    gates = admission_gates(rows)
    assert not gates["primary_language_semantic_witness"]["passed"]
    assert not gates["zero_terminal_operational_outcomes"]["passed"]


def test_missing_or_ungraded_slots_are_not_removed_from_the_denominator() -> None:
    rows = mixed_observations()
    rows[0].update(recorded=False, graded=False, status="missing")
    assert not admission_gates(rows)["complete_48_observations"]["passed"]
    assert not admission_gates(rows[1:])["complete_48_observations"]["passed"]


def test_primary_floor_is_rejected_even_when_luna_remains_diagnostic() -> None:
    rows = mixed_observations()
    for row in rows:
        if row["model"] == "terra" and row["language"] == "python":
            row.update(success=False, behavioral_success=False, strict_semantic_failure=True)
        if row["model"] == "luna":
            row.update(success=False, behavioral_success=False, strict_semantic_failure=True)
    gates = admission_gates(rows)
    assert not gates["primary_language_exact_interior"]["passed"]
    assert gates["diagnostic_no_language_ceiling"]["passed"]


def saved_grade(count: int = 1) -> tuple[Grade, tuple[Case, ...]]:
    cases = tuple(
        Case(id=str(i), kind="feature", requirement="synthetic", stdin=str(i), stdout="expected")
        for i in range(count)
    )
    command = CommandResult(status="exited", exit_code=0, stdout="", stderr="", seconds=0.1)
    grade = Grade(
        build=command,
        execution=command.model_copy(update={"stdout": "different\n" * count}),
        cases=tuple(
            CaseResult(
                id=case.id,
                kind=case.kind,
                requirement=case.requirement,
                expected=case.stdout,
                actual="different",
                passed=False,
            )
            for case in cases
        ),
        protocol_error=None,
    )
    return grade, cases


def test_unrestricted_ir_bytes_are_separate_from_required_exact_outputs() -> None:
    grade, cases = saved_grade()
    result = observations(
        grade,
        cases,
        lambda *_: {
            "exact_success": True,
            "behavioral_success": True,
            "strict_semantic_failure": False,
            "complete_semantic_output": True,
        },
    )
    assert result["success"] and result["behavioral_success"]
    assert not result["raw_full_line_success"]


def test_partial_or_crashed_output_cannot_supply_a_strict_witness() -> None:
    grade, cases = saved_grade(2)

    def classify(stdin: str, _expected: str, _actual: str | None) -> dict[str, Any]:
        return {
            "exact_success": False,
            "behavioral_success": False,
            "strict_semantic_failure": stdin == "0",
            "complete_semantic_output": stdin == "0",
        }

    result = observations(grade, cases, classify)
    assert result["state_effect_mismatches"] == 1
    assert not result["strict_semantic_failure"]
    assert grade.execution is not None
    crashed = grade.model_copy(
        update={"execution": grade.execution.model_copy(update={"exit_code": 1})}
    )
    result = observations(crashed, cases, classify)
    assert not result["strict_semantic_failure"]


def test_inconsistent_checker_claim_is_an_evidence_error() -> None:
    grade, cases = saved_grade()
    with pytest.raises(ValueError, match="contradict"):
        observations(
            grade,
            cases,
            lambda *_: {
                "exact_success": False,
                "behavioral_success": True,
                "strict_semantic_failure": True,
                "complete_semantic_output": True,
            },
        )
