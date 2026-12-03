# @feature reporting
# @spec docs/features/reporting.md
# @boundary Synthetic saved Grades only; no provider or candidate execution.
import pytest

from langbench.execution.grading import CaseResult, Grade
from langbench.execution.sandbox import CommandResult
from scripts.control_analysis import control_observation, difficulty_gates, observable

OBS = "OK I 7 F 50 T 1 I 2 H 1 0 I 9 K 1 W 1 A 0"
IR = "IR 2 1 80 0 1 -1 -1 0 0 2 1 7 30 0"


def saved_grade(actual: str, *, status: str = "exited") -> Grade:
    command = CommandResult(status="exited", exit_code=0, stdout="", stderr="", seconds=0)
    execution = command.model_copy(
        update={"status": status, "exit_code": 0 if status == "exited" else None}
    )
    expected = IR + " RUN " + OBS
    return Grade(
        build=command,
        execution=execution,
        protocol_error=None,
        cases=(
            CaseResult(
                id="control",
                kind="feature",
                requirement="control semantics",
                expected=expected,
                actual=actual,
                passed=actual == expected,
            ),
        ),
    )


@pytest.mark.parametrize("replacement", ["I 8 F", "I 7 F"])
def test_control_observable_preserves_state_but_separates_fuel(replacement: str) -> None:
    parsed = observable(OBS, extended=True)
    changed = observable(OBS.replace("I 7 F", replacement).replace("F 50", "F 49"), extended=True)
    assert parsed.core == changed.core if replacement == "I 7 F" else parsed.core != changed.core
    assert parsed.full != changed.full


def test_ir_metadata_and_fuel_only_differences_cannot_establish_control_hardness() -> None:
    witness = control_observation(
        saved_grade(IR.replace("1 7", "1 8") + " RUN " + OBS), {"control": "3"}
    )
    assert witness["behavioral_success"] and witness["witness_only_failure"]
    assert witness["state_effect_mismatches"] == 0
    for changed, category in (
        (OBS.replace("K 1", "K 2"), "metadata_only_differences"),
        (OBS.replace("F 50", "F 49"), "fuel_only_differences"),
    ):
        result = control_observation(saved_grade(IR + " RUN " + changed), {"control": "3"})
        assert not result["behavioral_success"] and result[category] == 1
        assert result["state_effect_mismatches"] == 0


@pytest.mark.parametrize(
    "changed",
    [OBS.replace("I 7", "I 8"), OBS.replace("T 1 I 2", "T 1 I 3"), OBS.replace("0 I 9", "0 I 8")],
)
def test_complete_normal_result_trace_or_heap_difference_is_a_semantic_witness(
    changed: str,
) -> None:
    result = control_observation(saved_grade(IR + " RUN " + changed), {"control": "3"})
    assert result["state_effect_mismatches"] == 1
    assert not result["behavioral_success"]


def test_partial_failed_or_malformed_output_cannot_establish_hardness() -> None:
    timed = control_observation(
        saved_grade(IR + " RUN " + OBS.replace("I 7", "I 8"), status="timeout"), {"control": "3"}
    )
    assert timed["state_effect_mismatches"] == 0
    assert timed["unconfirmed_state_effect_differences"] == 1
    for answer in (
        "IR_ERROR STORAGE",
        "UNSUPPORTED",
        IR + " RUN " + OBS + " EXTRA",
        IR + " RUN OK nonsense",
    ):
        result = control_observation(saved_grade(answer), {"control": "3"})
        assert not result["behavioral_success"] and result["state_effect_mismatches"] == 0


@pytest.mark.parametrize("answer", [OBS.replace("I 7", "R 1"), OBS.replace("I 7", "K 1")])
def test_unallocated_rendered_identity_is_not_a_complete_semantic_witness(answer: str) -> None:
    result = control_observation(saved_grade(IR + " RUN " + answer), {"control": "3"})
    assert result["missing_or_invalid_output"] == 1
    assert result["state_effect_mismatches"] == 0


def test_fuel_termination_alone_and_opaque_identity_only_changes_cannot_certify_hardness() -> None:
    fuel_error = "ERROR FUEL F 0 T 1 I 2 H 1 0 I 9 K 1 W 1 A 0"
    classified = control_observation(saved_grade(IR + " RUN " + fuel_error), {"control": "3"})
    assert classified["state_effect_mismatches"] == 0
    assert classified["fuel_termination_only_differences"] == 1
    for tag in ("K", "C"):
        expected_obs = OBS.replace("I 7", f"{tag} 0").replace("K 1 W", "K 2 W")
        actual_obs = expected_obs.replace(f"OK {tag} 0", f"OK {tag} 1")
        expected = IR + " RUN " + expected_obs
        grade = saved_grade(expected).model_copy(
            update={
                "cases": (
                    CaseResult(
                        id="control",
                        kind="feature",
                        requirement="opaque identity",
                        expected=expected,
                        actual=IR + " RUN " + actual_obs,
                        passed=False,
                    ),
                )
            }
        )
        classified = control_observation(grade, {"control": "3"})
        assert classified["state_effect_mismatches"] == 0
        assert classified["identity_only_differences"] == 1


def test_complete_two_run_output_requires_both_fresh_observations() -> None:
    expected = IR + " RUN1 " + OBS + " RUN2 " + OBS.replace("I 7", "I 3")
    grade = saved_grade(expected).model_copy(
        update={
            "cases": (
                CaseResult(
                    id="control",
                    kind="feature",
                    requirement="late input",
                    expected=expected,
                    actual=expected.replace("RUN2 OK I 3", "RUN2 OK I 7"),
                    passed=False,
                ),
            )
        }
    )
    result = control_observation(grade, {"control": "5"})
    assert result["state_effect_mismatches"] == 1
    assert not result["behavioral_success"]


def test_modes_remain_visible_in_aggregate_control_observation() -> None:
    failed = saved_grade(IR + " RUN " + OBS.replace("I 7", "I 8"))
    direct = CaseResult(
        id="direct", kind="feature", requirement="direct AST", expected=OBS, actual=OBS, passed=True
    )
    grade = failed.model_copy(update={"cases": (direct, *failed.cases)})
    result = control_observation(grade, {"direct": "2", "control": "3"})
    assert result["per_mode"]["2"]["behavior_matches"] == 1
    assert result["per_mode"]["3"]["state_effect_mismatches"] == 1
    assert result["state_effect_mismatches"] == 1


def test_gates_veto_every_perfect_cell_and_primary_floors_but_retain_luna_diagnostic_floors() -> (
    None
):
    cells = {
        f"{model}/{language}": dict(
            scheduled=6,
            graded=6,
            exact_successes=2,
            behavioral_successes=3,
            state_effect_mismatch_attempts=1,
        )
        for model in ("terra", "luna")
        for language in ("python", "javascript", "rust", "c")
    }
    cells["luna/c"].update(exact_successes=0, behavioral_successes=0)
    assert all(g["passed"] for g in difficulty_gates(cells).values())
    for key in ("terra/c", "luna/c"):
        original = cells[key].copy()
        cells[key].update(exact_successes=6, behavioral_successes=6)
        assert not all(g["passed"] for g in difficulty_gates(cells).values())
        cells[key] = original
    cells["terra/c"].update(exact_successes=0)
    assert not all(g["passed"] for g in difficulty_gates(cells).values())
