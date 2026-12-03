# @feature reporting
# @spec docs/features/reporting.md
# @boundary Synthetic V11 screen evidence; no model, native, oracle or candidate calls.
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from langbench.catalog.models import Case
from langbench.catalog.store import Catalog
from langbench.execution.grading import CaseResult, Grade
from langbench.execution.sandbox import CommandResult
from langbench.experiments.plan import Plan
from scripts import pattern_screen_analysis as screen


def population() -> list[screen.ScreenAttempt]:
    return [
        screen.ScreenAttempt(
            attempt_id=str(i),
            repetition=i,
            recorded=True,
            graded=True,
            status="completed",
            changed_source=True,
            observation=screen.SemanticObservation(
                success=i == 0,
                behavioral_success=i == 0,
                strict_semantic_failure=i != 0,
                complete_semantic_output=True,
                semantic_disagreements=int(i != 0),
                nontrivial_feature_successes=1,
            ),
        )
        for i in range(3)
    ]


def test_mixed_three_slot_screen_admits_with_an_eligible_same_submission_witness() -> None:
    rows = population()
    assert all(g["passed"] for g in screen.admission_gates(rows).values())
    assert screen.screen_diagnosis(rows) == "mixed"
    assert screen.summarize(rows)["calibrated_witness_attempts"] == 2


@pytest.mark.parametrize("success,diagnosis", [(True, "reject_ceiling"), (False, "reject_floor")])
def test_three_perfect_or_three_failed_attempts_reject_the_screen(
    success: bool, diagnosis: str
) -> None:
    rows = population()
    for row in rows:
        row.observation = replace(row.observation, success=success, behavioral_success=success)
    assert not screen.admission_gates(rows)["required_exact_interior"]["passed"]
    assert not screen.admission_gates(rows)["behavioral_interior"]["passed"]
    assert screen.screen_diagnosis(rows) == diagnosis


@pytest.mark.parametrize("fault", ["missing", "ungraded", "duplicate", "wrong-repetition"])
def test_screen_keeps_all_three_slots_and_the_declared_population(fault: str) -> None:
    rows = population()
    if fault == "missing":
        rows.pop()
    elif fault == "ungraded":
        rows[0].graded = False
    elif fault == "duplicate":
        rows[0].attempt_id = rows[1].attempt_id
    else:
        rows[0].repetition = 9
    assert not screen.admission_gates(rows)["complete_3_observations"]["passed"]
    assert screen.screen_diagnosis(rows) == "invalid_or_incomplete"


@pytest.mark.parametrize("status", sorted(screen.OPERATIONAL))
def test_terminal_operational_outcomes_are_never_task_difficulty(status: Any) -> None:
    rows = population()
    rows[0].status = status
    assert not screen.admission_gates(rows)["zero_terminal_operational_outcomes"]["passed"]
    assert screen.screen_diagnosis(rows) == "invalid_or_incomplete"


@pytest.mark.parametrize(
    "fault", ["unchanged", "unfinished", "incomplete", "FAIL-only", "artifact"]
)
def test_unsupported_partial_or_fail_only_paths_cannot_supply_the_screen_witness(
    fault: str,
) -> None:
    rows = population()
    for row in rows[1:]:
        if fault == "unchanged":
            row.changed_source = False
        elif fault == "unfinished":
            row.status = "budget_exhausted"
        elif fault == "incomplete":
            row.observation = replace(row.observation, complete_semantic_output=False)
        elif fault == "FAIL-only":
            row.observation = replace(row.observation, nontrivial_feature_successes=0)
        else:
            row.artifact_issues.append("synthetic corruption")
    gates = screen.admission_gates(rows)
    assert gates["required_exact_interior"]["passed"]
    assert not gates["calibrated_semantic_witness"]["passed"]
    assert screen.summarize(rows)["semantic_error_attempts"] == 2


def saved_grade(
    actuals: tuple[str | None, ...], expected: str = "1 0 0"
) -> tuple[Grade, tuple[Case, ...]]:
    cases = tuple(
        Case(id=str(i), kind="feature", requirement="synthetic", stdin=str(i), stdout=expected)
        for i in range(len(actuals))
    )
    command = CommandResult(status="exited", exit_code=0, stdout="", stderr="", seconds=0)
    lines = [a for a in actuals if a is not None]
    return Grade(
        build=command,
        execution=command.model_copy(update={"stdout": "\n".join(lines) + "\n"}),
        protocol_error=None if len(lines) == len(cases) else "partial stream",
        cases=tuple(
            CaseResult(
                id=c.id,
                kind=c.kind,
                requirement=c.requirement,
                expected=c.stdout,
                actual=a,
                passed=a == c.stdout,
            )
            for c, a in zip(cases, actuals, strict=True)
        ),
    ), cases


def observer(_stdin: str, _expected: str, actual: str | None) -> dict[str, Any]:
    good = actual == "1 0 0"
    return {
        "exact_success": good,
        "behavioral_success": good,
        "strict_semantic_failure": actual == "0",
        "complete_semantic_output": actual in {"0", "1 0 0"},
        "nontrivial_feature_success": good,
    }


def test_positive_and_genuine_semantic_disagreement_must_coexist_in_one_complete_program() -> None:
    grade, cases = saved_grade(("1 0 0", "0"))
    value = screen.observations(grade, cases, observer)
    assert value.strict_semantic_failure and value.complete_semantic_output
    assert value.nontrivial_feature_successes == 1 and value.semantic_disagreements == 1
    assert not value.success and not value.behavioral_success


def test_any_principal_substitution_can_pass_despite_different_raw_bytes() -> None:
    grade, cases = saved_grade(("1 2 3",))
    value = screen.observations(
        grade,
        cases,
        lambda *_: {
            "exact_success": True,
            "behavioral_success": True,
            "strict_semantic_failure": False,
            "complete_semantic_output": True,
            "nontrivial_feature_success": True,
        },
    )
    assert value.success and value.behavioral_success and not value.raw_full_line_success


@pytest.mark.parametrize("fault", ["missing", "integer", "wrong-answer", "FAIL", "expected-FAIL"])
def test_positive_eligibility_flag_cannot_be_missing_nonboolean_or_a_correct_FAIL(
    fault: str,
) -> None:
    grade, cases = saved_grade(
        ("0" if fault == "FAIL" else "1 0 0",), "0" if fault == "expected-FAIL" else "1 0 0"
    )

    def invalid(*args: Any) -> dict[str, Any]:
        result = observer(*args)
        if fault == "missing":
            del result["nontrivial_feature_success"]
        elif fault == "integer":
            result["nontrivial_feature_success"] = 1
        elif fault == "wrong-answer":
            result.update(exact_success=False, behavioral_success=False)
        else:
            result.update(
                exact_success=True,
                behavioral_success=True,
                strict_semantic_failure=False,
                nontrivial_feature_success=True,
            )
        return result

    with pytest.raises(ValueError, match="nontrivial"):
        screen.observations(grade, cases, invalid)


@pytest.mark.parametrize("status", ["timeout", "output_limit", "nonzero", "partial"])
def test_failed_or_partial_execution_cannot_supply_a_complete_semantic_witness(status: str) -> None:
    grade, cases = saved_grade(("1 0 0", None if status == "partial" else "0"))
    if status != "partial":
        assert grade.execution is not None
        grade = grade.model_copy(
            update={
                "execution": grade.execution.model_copy(
                    update={
                        "status": "exited" if status == "nonzero" else status,
                        "exit_code": 1 if status == "nonzero" else None,
                    }
                )
            }
        )
    result = screen.observations(grade, cases, observer)
    assert not result.strict_semantic_failure and not result.complete_semantic_output


def test_shared_source_drift_stops_before_catalog_or_attempt_reads(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(screen, "sha256", lambda _: "0" * 64)
    with pytest.raises(ValueError, match="source drifted"):
        screen.analyze(Plan.model_construct(), tmp_path, object.__new__(Catalog))


def test_sound_but_nonprincipal_result_can_be_a_strict_semantic_error() -> None:
    grade, cases = saved_grade(("1 0 0",))
    value = screen.observations(
        grade,
        cases,
        lambda *_: {
            "exact_success": False,
            "behavioral_success": False,
            "strict_semantic_failure": True,
            "complete_semantic_output": True,
            "nontrivial_feature_success": False,
        },
    )
    assert value.strict_semantic_failure and not value.behavioral_success
    assert value.nontrivial_feature_successes == 0


def synthetic_catalog_plan(tmp_path: Path) -> tuple[Catalog, Plan]:
    from langbench.catalog.models import Language, Naming, Task, Variant
    from langbench.experiments.plan import ExperimentConfig, freeze
    from scripts.repair_analysis import CLI_SHA256, IMAGE

    family = tmp_path / "catalog" / screen.TASK
    (family / "evaluator").mkdir(parents=True)
    (family / "evaluator/behavior.py").write_text(
        "def observe(*args):\n"
        "    raise AssertionError('bad evidence cannot reach private observation')\n"
    )
    task = Task(
        id=screen.TASK,
        title="Synthetic non-executable screen",
        cases=tuple(
            Case(
                id=f"case-{i}",
                kind="feature",
                requirement="synthetic",
                stdin=str(i),
                stdout="1 0 0",
            )
            for i in range(80)
        ),
        examples=tuple(
            Case(
                id=f"public-{i}",
                kind="feature",
                requirement="public",
                stdin=f"public {i}",
                stdout="1 0 0",
            )
            for i in range(8)
        ),
    )
    (family / "task.json").write_text(task.model_dump_json())
    (family / "contract.md").write_text("Synthetic contract.\n")
    variant = Variant(
        task=screen.TASK,
        language=Language.PYTHON,
        naming=Naming.DESCRIPTIVE,
        source="solution.py",
        build="never-build",
        run="never-run",
    )
    directory = family / "variants/python/descriptive"
    (directory / "starter").mkdir(parents=True)
    (directory / "variant.json").write_text(variant.model_dump_json())
    (directory / "starter/solution.py").write_text("synthetic source is never executed\n")
    catalog = Catalog(tmp_path / "catalog")
    config = ExperimentConfig.model_validate(
        {
            "name": "synthetic-pattern-screen",
            "interaction": "agentic-shell",
            "seed": 20261106,
            "repetitions": 3,
            "parallelism": 4,
            "variants": [screen.VARIANT],
            "models": {
                "terra": {
                    "provider": "codex",
                    "model": "gpt-6.1-terra",
                    "reasoning_effort": "medium",
                    "codex": {"version": "codex-cli 0.162.1", "sha256": CLI_SHA256},
                }
            },
            "budget": {
                "max_turns": 60,
                "max_seconds": 1200,
                "max_reported_tokens": 720000,
                "max_output_tokens": "provider-default",
                "tool_seconds": 90,
                "runtime_output_bytes": 1048576,
                "program_seconds": 30,
            },
        }
    )
    return catalog, freeze(config, catalog, IMAGE)


def test_frozen_design_accepts_only_python_three_reps_and80_new_cases(tmp_path: Path) -> None:
    import json

    catalog, plan = synthetic_catalog_plan(tmp_path)
    assert screen.frozen_design(plan, catalog)
    for name, value in [("seed", 20261105), ("repetitions", 4), ("parallelism", 3)]:
        wrong = plan.model_copy(update={"config": plan.config.model_copy(update={name: value})})
        assert not screen.frozen_design(wrong, catalog)
    model = plan.config.models["terra"].model_copy(update={"model": "gpt-6-luna"})
    assert not screen.frozen_design(
        plan.model_copy(
            update={"config": plan.config.model_copy(update={"models": {"terra": model}})}
        ),
        catalog,
    )
    budget = plan.config.budget.model_copy(update={"max_seconds": 1199})
    assert not screen.frozen_design(
        plan.model_copy(update={"config": plan.config.model_copy(update={"budget": budget})}),
        catalog,
    )
    path = catalog.root / screen.TASK / "task.json"
    task = json.loads(path.read_text())
    task["cases"][0]["kind"] = "regression"
    path.write_text(json.dumps(task))
    assert not screen.frozen_design(plan, Catalog(catalog.root))


@pytest.mark.parametrize("fault", ["unverified-counter", "foreign-identity", "later-source-error"])
def test_pinned_accounting_retains_only_valid_usage_with_scheduled_identity(
    tmp_path: Path, fault: str
) -> None:
    from langbench.experiments.runner import AttemptResult
    from langbench.providers.api import Turn, Usage

    catalog, plan = synthetic_catalog_plan(tmp_path)
    attempt = plan.attempts[0]
    directory = tmp_path / "attempts" / attempt.id
    directory.mkdir(parents=True)
    (directory / "provider.json").write_text("[]")
    turn = Turn(
        text="synthetic",
        calls=(),
        usage=Usage(input=5, output=2),
        model="gpt-6.1-terra",
        stop="completed",
        termination="complete",
    )
    result = AttemptResult(
        attempt=attempt,
        started_at="2026-11-01T00:00:00Z",
        image=plan.image,
        catalog_digest=plan.catalog_digest,
        harness_digest=plan.harness_digest,
        prompt_digest="0" * 64,
        source_digest=None,
        status="provider_error",
        error="synthetic",
        turns=(turn,),
        tool_calls=0,
        implementation_seconds=0,
        grade=None,
        total_tokens=None,
        cost_usd=None,
        known_tokens=999 if fault == "unverified-counter" else 7,
    )
    if fault == "foreign-identity":
        result = result.model_copy(update={"attempt": attempt.model_copy(update={"id": "foreign"})})
    (directory / "result.json").write_text(result.model_dump_json())
    report = screen.analyze(plan, directory.parent, catalog)
    row = next(r for r in report["observations"] if r["attempt_id"] == attempt.id)
    assert row["artifact_issues"] and report["decision"] == "do-not-admit"
    assert report["population"]["known_tokens_lower_bound"] == (
        7 if fault == "later-source-error" else 0
    )
    assert row["usage_accounting_validated"] == (fault == "later-source-error")
    assert (
        report["population"]["complete_token_total"] is None
        and report["population"]["allocated_subscription_usd"] is None
    )


def test_catalog_drift_cannot_import_private_checker(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from scripts import integration_analysis

    catalog, plan = synthetic_catalog_plan(tmp_path)
    (catalog.root / screen.TASK / "contract.md").write_text("changed after freeze")

    def forbidden(*args: Any) -> Any:
        raise AssertionError("must not import a drifted checker")

    monkeypatch.setattr(integration_analysis, "load_behavior", forbidden)
    with pytest.raises(ValueError, match="catalog changed"):
        screen.analyze(plan, tmp_path / "attempts", catalog)


def test_cli_refuses_overwriting_the_official_analysis(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    import sys

    output = tmp_path / "analysis.json"
    output.write_text("first held report\n")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "pattern-screen",
            "absent-plan",
            "absent-attempts",
            "--catalog",
            "absent-catalog",
            "--output",
            str(output),
        ],
    )
    with pytest.raises(SystemExit) as failure:
        screen.main()
    assert failure.value.code == 2 and output.read_text() == "first held report\n"
