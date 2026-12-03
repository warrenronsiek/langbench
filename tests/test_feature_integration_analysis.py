# @feature reporting
# @spec docs/features/reporting.md
# @boundary Synthetic V10 evidence; no models, candidate execution or historical results.
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from langbench.catalog.models import Case
from langbench.catalog.store import Catalog
from langbench.execution.grading import CaseResult, Grade
from langbench.execution.sandbox import CommandResult
from langbench.experiments.plan import Plan
from scripts import feature_integration_analysis as analysis
from scripts import integration_analysis


def population() -> list[analysis.AttemptObservation]:
    return [
        analysis.AttemptObservation(
            attempt_id=f"{language}-{task}-{repetition}",
            model="terra",
            language=language,
            task=task,
            naming="descriptive",
            repetition=repetition,
            recorded=True,
            graded=True,
            status="completed",
            changed_source=True,
            observation=analysis.FeatureObservation(
                success=repetition == 0,
                behavioral_success=repetition == 0,
                strict_semantic_failure=repetition != 0,
                state_effect_mismatches=int(repetition != 0),
                complete_semantic_output=True,
                nontrivial_feature_successes=80 if repetition == 0 else 1,
            ),
        )
        for language in sorted(analysis.LANGUAGES)
        for task in sorted(analysis.TASKS)
        for repetition in range(3)
    ]


def gates_pass(rows: list[analysis.AttemptObservation]) -> bool:
    return all(gate["passed"] for gate in analysis.admission_gates(rows).values())


def test_accepts_all36_mixed_eligible_results_without_a_diagnostic_model() -> None:
    rows = population()
    assert len(rows) == 36 and gates_pass(rows)
    groups = analysis.group_summaries(rows)
    assert len(groups["model_language_task"]) == 12
    assert all(g["scheduled"] == 3 for g in groups["model_language_task"].values())
    assert all(
        g["calibrated_witness_attempts"] == 2 for g in groups["model_language_task"].values()
    )


@pytest.mark.parametrize("dimension,value", [("language", "c"), ("task", "planar-overlay")])
@pytest.mark.parametrize("all_correct", [False, True], ids=["floor", "ceiling"])
def test_every_primary_language_and_domain_requires_interior_scores(
    dimension: str, value: str, all_correct: bool
) -> None:
    rows = population()
    for row in rows:
        if getattr(row, dimension) == value:
            row.observation = replace(
                row.observation, success=all_correct, behavioral_success=all_correct
            )
    gates = analysis.admission_gates(rows)
    assert not gates[f"primary_{dimension}_exact_interior"]["passed"]
    assert not gates[f"primary_{dimension}_behavioral_interior"]["passed"]


@pytest.mark.parametrize("fault", ["missing", "ungraded", "foreign", "duplicate"])
def test_population_preserves_all_scheduled_slots_and_rejects_wrong_design(fault: str) -> None:
    rows = population()
    if fault == "missing":
        rows.pop()
    elif fault == "ungraded":
        rows[0].graded = False
    elif fault == "foreign":
        rows[0].model = "luna"
    else:
        rows[0] = rows[1]
    assert not analysis.admission_gates(rows)["complete_36_observations"]["passed"]


@pytest.mark.parametrize("status", sorted(analysis.OPERATIONAL))
def test_every_terminal_operational_outcome_vetoes_admission(status: Any) -> None:
    rows = population()
    rows[0].status = status
    assert not analysis.admission_gates(rows)["zero_terminal_operational_outcomes"]["passed"]


@pytest.mark.parametrize("fault", ["unchanged", "incomplete", "unfinished", "unsupported-only"])
def test_non_substantive_attempts_cannot_establish_calibrated_difficulty(fault: str) -> None:
    rows = population()
    for row in rows:
        if row.language == "rust" and row.observation.strict_semantic_failure:
            if fault == "unchanged":
                row.changed_source = False
            elif fault == "unfinished":
                row.status = "budget_exhausted"
            elif fault == "incomplete":
                row.observation = replace(row.observation, complete_semantic_output=False)
            else:
                row.observation = replace(row.observation, nontrivial_feature_successes=0)
    gates = analysis.admission_gates(rows)
    assert gates["primary_language_exact_interior"]["passed"]
    assert not gates["primary_language_calibrated_witness"]["passed"]
    # Preserve the old mismatch count rather than relabeling a stub as a success.
    summary = analysis.group_summaries(rows)["model_language"]["terra/rust"]
    assert summary["state_effect_mismatch_attempts"] == 6
    assert summary["calibrated_witness_attempts"] == 0


def saved_grade(actuals: tuple[str | None, ...]) -> tuple[Grade, tuple[Case, ...]]:
    cases = tuple(
        Case(id=str(i), kind="feature", requirement="synthetic", stdin=str(i), stdout="OK")
        for i in range(len(actuals))
    )
    command = CommandResult(status="exited", exit_code=0, stdout="", stderr="", seconds=0)
    lines = [line for line in actuals if line is not None]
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
                actual=actual,
                passed=actual == c.stdout,
            )
            for c, actual in zip(cases, actuals, strict=True)
        ),
    ), cases


def checker(_stdin: str, _expected: str, actual: str | None) -> dict[str, Any]:
    return {
        "exact_success": actual == "OK",
        "behavioral_success": actual == "OK",
        "strict_semantic_failure": actual == "WRONG",
        "complete_semantic_output": actual in {"OK", "WRONG"},
        "nontrivial_feature_success": actual == "OK",
    }


def test_new_success_and_strict_error_must_coexist_in_the_same_complete_submission() -> None:
    grade, cases = saved_grade(("OK", "WRONG"))
    result = analysis.observations(grade, cases, checker)
    assert not result.success and result.strict_semantic_failure
    assert result.nontrivial_feature_successes == 1
    assert result.complete_semantic_output and result.state_effect_mismatches == 1
    assert result.case_observations[0]["nontrivial_feature_success"] is True


@pytest.mark.parametrize("fault", ["missing", "integer", "wrong-answer", "legacy"])
def test_new_checker_flag_is_required_boolean_and_cannot_contradict_case_evidence(
    fault: str,
) -> None:
    grade, cases = saved_grade(("OK",))
    if fault == "legacy":
        cases = (cases[0].model_copy(update={"kind": "regression"}),)

    def invalid(*args: Any) -> dict[str, Any]:
        value = checker(*args)
        if fault == "missing":
            del value["nontrivial_feature_success"]
        elif fault == "integer":
            value["nontrivial_feature_success"] = 1
        elif fault == "wrong-answer":
            value.update(exact_success=False, behavioral_success=False)
        return value

    with pytest.raises(ValueError, match="nontrivial"):
        analysis.observations(grade, cases, invalid)


@pytest.mark.parametrize("status", ["timeout", "output_limit", "nonzero", "partial"])
def test_program_failure_and_partial_stream_do_not_supply_a_strict_witness(status: str) -> None:
    grade, cases = saved_grade(("OK", None if status == "partial" else "WRONG"))
    assert grade.execution is not None
    if status != "partial":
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
    result = analysis.observations(grade, cases, checker)
    assert not result.strict_semantic_failure and not result.complete_semantic_output
    assert not result.success and not result.behavioral_success


def test_unrestricted_valid_alternative_output_does_not_change_raw_grade_identity() -> None:
    grade, cases = saved_grade(("WRONG",))
    result = analysis.observations(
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
    assert result.success and result.behavioral_success and not result.raw_full_line_success


def test_source_drift_is_rejected_before_any_catalog_or_attempt_read(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(analysis, "sha256", lambda _: "0" * 64)
    with pytest.raises(ValueError, match="source drifted"):
        analysis.analyze(Plan.model_construct(), tmp_path, object.__new__(Catalog))


def test_perfect_joint_cells_remain_visible_as_small_population_warnings() -> None:
    rows = population()
    for row in rows:
        if row.language == "c" and row.task == "planar-overlay":
            row.observation = replace(row.observation, success=True, behavioral_success=True)
    groups = analysis.group_summaries(rows)
    cell = groups["model_language_task"]["terra/c/planar-overlay"]
    assert cell["exact_successes"] == cell["behavioral_successes"] == 3
    assert cell["small_population_ceiling_warning"] is True
    assert gates_pass(rows)  # Pooling gates cannot turn three observations into a ranking.


def synthetic_catalog_plan(tmp_path: Path) -> tuple[Catalog, Plan]:
    from langbench.catalog.models import Language, Naming, Task, Variant
    from langbench.experiments.plan import ExperimentConfig, freeze
    from scripts.repair_analysis import CLI_SHA256, IMAGE

    root = tmp_path / "catalog"
    for task_id in analysis.TASKS:
        family = root / task_id
        (family / "evaluator").mkdir(parents=True)
        (family / "evaluator" / "behavior.py").write_text(
            "def observe(*args):\n"
            "    raise AssertionError('invalid source must not reach checker')\n"
        )
        task = Task(
            id=task_id,
            title="Synthetic data only",
            cases=tuple(
                Case(
                    id=str(i),
                    kind="regression" if i < 16 else "feature",
                    requirement="synthetic",
                    stdin=str(i),
                    stdout="OK",
                )
                for i in range(96)
            ),
            examples=tuple(
                Case(
                    id=f"public-{i}",
                    kind="feature",
                    requirement="synthetic",
                    stdin=str(i),
                    stdout="OK",
                )
                for i in range(8)
            ),
        )
        (family / "task.json").write_text(task.model_dump_json())
        (family / "contract.md").write_text("Non-executable synthetic fixture.\n")
        for language in analysis.LANGUAGES:
            variant = Variant(
                task=task_id,
                language=Language(language),
                naming=Naming.DESCRIPTIVE,
                source="solution."
                + {"c": "h", "javascript": "mjs", "python": "py", "rust": "rs"}[language],
                build="never-build",
                run="never-run",
            )
            directory = family / "variants" / language / "descriptive"
            (directory / "starter").mkdir(parents=True)
            (directory / "starter" / variant.source).write_text("non-executable starter\n")
            (directory / "variant.json").write_text(variant.model_dump_json())
    catalog = Catalog(root)
    config = ExperimentConfig.model_validate(
        {
            "name": "synthetic-v10",
            "interaction": "agentic-shell",
            "seed": 20261104,
            "repetitions": 3,
            "parallelism": 4,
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


def test_frozen_design_accepts_only_the_declared_36_terra_resource_pins(tmp_path: Path) -> None:
    catalog, plan = synthetic_catalog_plan(tmp_path)
    assert analysis.frozen_design(plan, catalog)
    for key, value in (("seed", 20261103), ("repetitions", 2), ("parallelism", 3)):
        wrong = plan.model_copy(update={"config": plan.config.model_copy(update={key: value})})
        assert not analysis.frozen_design(wrong, catalog)
    wrong_budget = plan.config.budget.model_copy(update={"program_seconds": 29})
    assert not analysis.frozen_design(
        plan.model_copy(update={"config": plan.config.model_copy(update={"budget": wrong_budget})}),
        catalog,
    )


@pytest.mark.parametrize("fault", ["unverified-counter", "foreign-identity", "later-source-error"])
def test_pinned_accounting_rejects_unchecked_claims_and_retains_valid_usage_after_source_errors(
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
    report = analysis.analyze(plan, directory.parent, catalog)
    row = next(r for r in report["observations"] if r["attempt_id"] == attempt.id)
    assert row["artifact_issues"] and report["decision"] == "do-not-admit"
    expected = 7 if fault == "later-source-error" else 0
    assert report["population"]["known_tokens_lower_bound"] == expected
    assert row["usage_accounting_validated"] == (fault == "later-source-error")
    assert report["population"]["complete_token_total"] is None
    assert report["population"]["allocated_subscription_usd"] is None


def test_drifted_catalog_cannot_load_a_private_checker(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    catalog, plan = synthetic_catalog_plan(tmp_path)
    (catalog.root / "planar-overlay" / "contract.md").write_text("changed after freeze")

    def forbidden(*args: Any) -> Any:
        raise AssertionError("drifted catalog must not import evaluator code")

    monkeypatch.setattr(integration_analysis, "load_behavior", forbidden)
    with pytest.raises(ValueError, match="catalog changed"):
        analysis.analyze(plan, tmp_path / "attempts", catalog)


def test_cli_preserves_first_analysis_before_reading_any_new_inputs(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    import sys

    output = tmp_path / "analysis.json"
    output.write_text("held first analysis\n")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "feature-analysis",
            "absent-plan",
            "absent-attempts",
            "--catalog",
            "absent-catalog",
            "--output",
            str(output),
        ],
    )
    with pytest.raises(SystemExit) as failure:
        analysis.main()
    assert failure.value.code == 2
    assert output.read_text() == "held first analysis\n"
