# @feature reporting
# @spec docs/features/reporting.md
# @boundary Synthetic V14 screen evidence; no model, oracle, native or candidate execution.
import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from langbench.catalog.models import Case
from langbench.catalog.store import Catalog
from langbench.execution.grading import CaseResult, Grade
from langbench.execution.sandbox import CommandResult
from langbench.experiments.plan import Plan
from scripts import demand_screen_analysis as screen

GOOD = '{"results":[[[1],[1], [null]],{"error":"CARDINALITY"}]}'
BAD = '{"results":[[[1],[null]],{"error":"CARDINALITY"}]}'


def population() -> list[screen.ScreenAttempt]:
    return [
        screen.ScreenAttempt(
            attempt_id=str(i),
            repetition=i,
            task=screen.TASK,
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


def test_mixed_screen_requires_correctness_and_an_eligible_same_submission_witness() -> None:
    rows = population()
    assert all(g["passed"] for g in screen.admission_gates(rows).values())
    assert screen.screen_diagnosis(rows) == "mixed"
    assert screen.summarize(rows)["calibrated_witness_attempts"] == 2


@pytest.mark.parametrize("success,diagnosis", [(True, "reject_ceiling"), (False, "reject_floor")])
def test_ceiling_and_floor_remain_rejected(success: bool, diagnosis: str) -> None:
    rows = population()
    for row in rows:
        row.observation = replace(row.observation, success=success, behavioral_success=success)
    assert not screen.admission_gates(rows)["required_exact_interior"]["passed"]
    assert screen.screen_diagnosis(rows) == diagnosis


@pytest.mark.parametrize("fault", ["missing", "ungraded", "duplicate", "foreign-task"])
def test_all_three_current_population_slots_are_required(fault: str) -> None:
    rows = population()
    if fault == "missing":
        rows.pop()
    elif fault == "ungraded":
        rows[0].graded = False
    elif fault == "duplicate":
        rows[0].attempt_id = rows[1].attempt_id
    else:
        rows[0].task = "contextual-pattern"
    assert not screen.admission_gates(rows)["complete_3_observations"]["passed"]
    assert screen.screen_diagnosis(rows) == "invalid_or_incomplete"


@pytest.mark.parametrize("status", sorted(screen.OPERATIONAL))
def test_terminal_operational_failures_are_not_semantic_hardness(status: Any) -> None:
    rows = population()
    rows[0].status = status
    assert not screen.admission_gates(rows)["zero_terminal_operational_outcomes"]["passed"]
    assert screen.screen_diagnosis(rows) == "invalid_or_incomplete"


@pytest.mark.parametrize("fault", ["unchanged", "incomplete", "no-positive", "artifact"])
def test_incomplete_or_ineligible_sources_cannot_supply_a_witness(fault: str) -> None:
    rows = population()
    for row in rows[1:]:
        if fault == "unchanged":
            row.changed_source = False
        elif fault == "incomplete":
            row.observation = replace(row.observation, complete_semantic_output=False)
        elif fault == "no-positive":
            row.observation = replace(row.observation, nontrivial_feature_successes=0)
        else:
            row.artifact_issues.append("synthetic source corruption")
    assert not screen.admission_gates(rows)["calibrated_semantic_witness"]["passed"]


def saved_grade(actuals: tuple[str | None, ...]) -> tuple[Grade, tuple[Case, ...]]:
    cases = tuple(
        Case(id=str(i), kind="feature", requirement="synthetic", stdin=str(i), stdout=GOOD)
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


def observer(_stdin: str, expected: str, actual: str | None) -> dict[str, Any]:
    try:
        parsed = json.loads(actual) if actual is not None else None
        complete = (
            isinstance(parsed, dict)
            and set(parsed) == {"results"}
            and isinstance(parsed["results"], list)
            and len(parsed["results"]) == len(json.loads(expected)["results"])
        )
        if complete:
            assert isinstance(parsed, dict)
            complete = all(
                entry == {"error": "CARDINALITY"}
                or isinstance(entry, list)
                and all(
                    isinstance(row, list)
                    and len(row) == 1
                    and all(v is None or type(v) is int for v in row)
                    for row in entry
                )
                for entry in parsed["results"]
            )
        good = complete and parsed == json.loads(expected)
    except (ValueError, TypeError):
        complete = good = False
    return {
        "exact_success": good,
        "behavioral_success": good,
        "strict_semantic_failure": complete and not good,
        "complete_semantic_output": complete,
        "nontrivial_feature_success": good,
    }


def test_json_output_does_not_require_old_integer_success_header() -> None:
    grade, cases = saved_grade((GOOD, BAD))
    value = screen.observations(grade, cases, observer)
    assert value.complete_semantic_output and value.strict_semantic_failure
    assert value.nontrivial_feature_successes == 1 and value.semantic_disagreements == 1


def test_equivalent_json_is_semantic_success_without_raw_byte_identity() -> None:
    grade, cases = saved_grade((json.dumps(json.loads(GOOD), separators=(",", ":")),))
    value = screen.observations(grade, cases, observer)
    assert value.success and value.behavioral_success and not value.raw_full_line_success


def test_correct_mathematical_cardinality_is_a_successful_complete_output() -> None:
    grade, cases = saved_grade((GOOD,))
    value = screen.observations(grade, cases, observer)
    assert value.success and value.behavioral_success and value.complete_semantic_output
    assert not value.strict_semantic_failure
    assert value.nontrivial_feature_successes == 1


def test_extra_mathematical_cardinality_can_be_a_complete_semantic_error() -> None:
    wrong = '{"results":[{"error":"CARDINALITY"},{"error":"CARDINALITY"}]}'
    grade, cases = saved_grade((GOOD, wrong))
    value = screen.observations(grade, cases, observer)
    assert value.complete_semantic_output and value.strict_semantic_failure
    assert value.semantic_disagreements == 1 and value.nontrivial_feature_successes == 1


@pytest.mark.parametrize(
    "actual", ['{"error":"CARDINALITY"}', '{"results":[{"error":"execute"},[]]}']
)
def test_outer_errors_or_arbitrary_error_tags_are_not_mathematical_failure_evidence(
    actual: str,
) -> None:
    grade, cases = saved_grade((GOOD, actual))
    value = screen.observations(grade, cases, observer)
    assert not value.complete_semantic_output and not value.strict_semantic_failure


@pytest.mark.parametrize("fault", ["missing", "integer", "wrong-answer", "regression"])
def test_positive_claims_are_strict_booleans_on_correct_feature_cases(fault: str) -> None:
    grade, cases = saved_grade((GOOD,))
    if fault == "regression":
        cases = (cases[0].model_copy(update={"kind": "regression"}),)

    def invalid(*args: Any) -> dict[str, Any]:
        value = observer(*args)
        if fault == "missing":
            del value["nontrivial_feature_success"]
        elif fault == "integer":
            value["nontrivial_feature_success"] = 1
        elif fault == "wrong-answer":
            value.update(exact_success=False, behavioral_success=False)
        return value

    with pytest.raises(ValueError, match="nontrivial"):
        screen.observations(grade, cases, invalid)


@pytest.mark.parametrize("actual", [None, "not JSON", "{}", "[]"])
def test_missing_malformed_or_incomplete_json_cannot_establish_semantic_hardness(
    actual: str | None,
) -> None:
    grade, cases = saved_grade((GOOD, actual))
    value = screen.observations(grade, cases, observer)
    assert not value.complete_semantic_output and not value.strict_semantic_failure


@pytest.mark.parametrize("status", ["timeout", "output_limit", "nonzero"])
def test_failed_execution_cannot_supply_a_semantic_witness(status: str) -> None:
    grade, cases = saved_grade((GOOD, BAD))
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
    value = screen.observations(grade, cases, observer)
    assert not value.complete_semantic_output and not value.strict_semantic_failure


def test_shared_source_drift_stops_before_private_catalog_access(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(screen, "sha256", lambda _: "0" * 64)
    with pytest.raises(ValueError, match="source drifted"):
        screen.analyze(Plan.model_construct(), tmp_path, object.__new__(Catalog))


def test_catalog_drift_stops_before_loading_private_observation(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    from scripts import integration_analysis

    catalog, plan = synthetic_catalog_plan(tmp_path)
    (catalog.root / screen.TASK / "contract.md").write_text("changed after freeze")

    def forbidden(*args: Any) -> Any:
        raise AssertionError("must not load a drifted private checker")

    monkeypatch.setattr(integration_analysis, "load_behavior", forbidden)
    with pytest.raises(ValueError, match="catalog changed"):
        screen.analyze(plan, tmp_path / "attempts", catalog)


def synthetic_catalog_plan(tmp_path: Path) -> tuple[Catalog, Plan]:
    from langbench.catalog.models import Language, Naming, Task, Variant
    from langbench.experiments.plan import ExperimentConfig, freeze
    from scripts.repair_analysis import CLI_SHA256, IMAGE

    family = tmp_path / "catalog" / screen.TASK
    (family / "evaluator").mkdir(parents=True)
    (family / "evaluator/behavior.py").write_text(
        "def observe(*args):\n"
        "    raise AssertionError('bad source evidence must not reach observation')\n"
    )
    task = Task(
        id=screen.TASK,
        title="Synthetic relational screen",
        cases=tuple(
            Case(
                id=f"case-{i}",
                kind="feature" if i < 80 else "regression",
                requirement="synthetic",
                stdin=str(i),
                stdout=GOOD,
            )
            for i in range(96)
        ),
        examples=tuple(
            Case(
                id=f"public-{i}",
                kind="feature",
                requirement="public",
                stdin=f"public {i}",
                stdout=GOOD,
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
    (directory / "starter/solution.py").write_text("never executed synthetic source\n")
    catalog = Catalog(tmp_path / "catalog")
    config = ExperimentConfig.model_validate(
        {
            "name": "synthetic-demand-screen",
            "interaction": "agentic-shell",
            "seed": 20261109,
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


def test_frozen_population_rejects_old_seed_or_wrong_feature_regression_counts(
    tmp_path: Path,
) -> None:
    catalog, plan = synthetic_catalog_plan(tmp_path)
    assert screen.frozen_design(plan, catalog)
    wrong = plan.model_copy(update={"config": plan.config.model_copy(update={"seed": 20261107})})
    assert not screen.frozen_design(wrong, catalog)
    path = catalog.root / screen.TASK / "task.json"
    task = json.loads(path.read_text())
    task["cases"][0]["kind"] = "regression"
    path.write_text(json.dumps(task))
    assert not screen.frozen_design(plan, Catalog(catalog.root))


@pytest.mark.parametrize("fault", ["unverified-counter", "foreign-identity", "later-source-error"])
def test_accounting_requires_scheduled_identity_and_valid_native_counter_before_source_audit(
    tmp_path: Path,
    fault: str,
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
    assert report["population"]["complete_token_total"] is None
    assert report["population"]["allocated_subscription_usd"] is None


def test_cli_preserves_existing_official_analysis(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    import sys

    output = tmp_path / "analysis.json"
    output.write_text("first held report\n")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "relational-screen",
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


def test_exact_demand_task_and_variant_identity() -> None:
    assert screen.TASK == "demanded-cardinality"
    assert screen.VARIANT == "demanded-cardinality/python/descriptive"
