# @feature reporting
# @spec docs/features/reporting.md
# @boundary Independent saved-evidence V8 review; no providers or candidate execution.
import shutil
from pathlib import Path
from typing import Any

import pytest

from langbench.catalog.models import Case, Language, Naming, Task, Variant
from langbench.catalog.store import Catalog
from langbench.execution.grading import CaseResult, Grade
from langbench.execution.sandbox import CommandResult
from langbench.experiments.plan import ExperimentConfig, freeze
from langbench.experiments.runner import AttemptResult
from scripts.integration_analysis import (
    LANGUAGES,
    TASKS,
    admission_gates,
    analyze,
    observations,
)
from scripts.repair_analysis import CLI_SHA256, IMAGE


def coherent_grade(actuals: tuple[str | None, ...]) -> tuple[Grade, tuple[Case, ...]]:
    cases = tuple(
        Case(id=f"case-{i}", kind="feature", requirement="review", stdin=str(i), stdout="OK")
        for i in range(len(actuals))
    )
    lines = [value for value in actuals if value is not None]
    command = CommandResult(status="exited", exit_code=0, stdout="", stderr="", seconds=0)
    execution = command.model_copy(update={"stdout": "\n".join(lines) + "\n"})
    return Grade(
        build=command,
        execution=execution,
        protocol_error=None
        if len(lines) == len(cases)
        else f"expected {len(cases)} output lines, received {len(lines)}",
        cases=tuple(
            CaseResult(
                id=c.id,
                kind=c.kind,
                requirement=c.requirement,
                expected=c.stdout,
                actual=value,
                passed=value == c.stdout,
            )
            for c, value in zip(cases, actuals, strict=True)
        ),
    ), cases


def classify(_stdin: str, expected: str, actual: str | None) -> dict[str, Any]:
    complete = actual in {expected, "WRONG"}
    good = actual == expected
    return {
        "exact_success": good,
        "behavioral_success": good,
        "strict_semantic_failure": complete and not good,
        "complete_semantic_output": complete,
    }


@pytest.mark.parametrize("status", ["timeout", "output_limit"])
def test_review_complete_partial_stdout_never_certifies_normal_strict_failure(status: str) -> None:
    grade, cases = coherent_grade(("WRONG", "OK"))
    assert grade.execution is not None
    grade = grade.model_copy(
        update={
            "execution": grade.execution.model_copy(update={"status": status, "exit_code": None})
        }
    )
    observed = observations(grade, cases, classify)
    assert not observed["success"] and not observed["behavioral_success"]
    assert not observed["strict_semantic_failure"]


def test_review_failed_build_with_absent_outputs_is_safe() -> None:
    grade, cases = coherent_grade((None, None))
    grade = grade.model_copy(
        update={
            "build": grade.build.model_copy(update={"exit_code": 1}),
            "execution": None,
            "protocol_error": None,
        }
    )
    observed = observations(grade, cases, classify)
    assert not any(
        observed[key]
        for key in (
            "success",
            "behavioral_success",
            "strict_semantic_failure",
            "complete_semantic_output",
        )
    )


def test_review_complete_wrong_case_cannot_hide_another_malformed_case() -> None:
    grade, cases = coherent_grade(("WRONG", "MALFORMED"))
    observed = observations(grade, cases, classify)
    assert observed["state_effect_mismatches"] == 1
    assert not observed["strict_semantic_failure"]


def test_review_checker_booleans_must_not_be_integer_claims() -> None:
    grade, cases = coherent_grade(("OK",))
    with pytest.raises(ValueError, match="invalid observation"):
        observations(
            grade,
            cases,
            lambda *_: {
                "exact_success": 1,
                "behavioral_success": True,
                "strict_semantic_failure": False,
                "complete_semantic_output": True,
            },
        )


def synthetic_catalog_and_plan(tmp_path: Path) -> tuple[Catalog, Any]:
    catalog_root = tmp_path / "catalog"
    for task_id in TASKS:
        family = catalog_root / task_id
        family.mkdir(parents=True)
        cases = tuple(
            Case(
                id=f"hidden-{i}",
                kind="regression" if i < 16 else "feature",
                requirement="synthetic",
                stdin=f"0 {i}",
                stdout="OK",
            )
            for i in range(96)
        )
        examples = tuple(
            Case(
                id=f"public-{i}",
                kind="feature",
                requirement="public",
                stdin=f"0 public-{i}",
                stdout="OK",
            )
            for i in range(8)
        )
        task = Task(
            id=task_id,
            title="Non-executable synthetic audit fixture",
            cases=cases,
            examples=examples,
        )
        (family / "task.json").write_text(task.model_dump_json())
        (family / "contract.md").write_text("Synthetic data only.\n")
        evaluator = family / "evaluator"
        evaluator.mkdir()
        (evaluator / "behavior.py").write_text(
            "def observe(*args):\n"
            "    raise AssertionError('invalid evidence must not reach behavior classification')\n"
        )
        for language in LANGUAGES:
            directory = family / "variants" / language / "descriptive"
            (directory / "starter").mkdir(parents=True)
            variant = Variant(
                task=task_id,
                language=Language(language),
                naming=Naming.DESCRIPTIVE,
                source="solution."
                + {"python": "py", "javascript": "mjs", "rust": "rs", "c": "h"}[language],
                build="never-build",
                run="never-run",
            )
            (directory / "variant.json").write_text(variant.model_dump_json())
            (directory / "starter" / variant.source).write_text("non-executable baseline\n")
    catalog = Catalog(catalog_root)
    config = ExperimentConfig.model_validate(
        {
            "name": "independent-v8-audit",
            "interaction": "agentic-shell",
            "repetitions": 2,
            "parallelism": 4,
            "variants": [v.id for v in catalog.variants()],
            "models": {
                name: {
                    "provider": "codex",
                    "model": model,
                    "reasoning_effort": "medium",
                    "codex": {"version": "codex-cli 0.162.1", "sha256": CLI_SHA256},
                }
                for name, model in (("terra", "gpt-6.1-terra"), ("luna", "gpt-6-luna"))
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


def test_review_rejected_unverified_usage_is_not_a_known_lower_bound(tmp_path: Path) -> None:
    catalog, plan = synthetic_catalog_and_plan(tmp_path)
    attempt = plan.attempts[0]
    destination = tmp_path / "attempts"
    directory = destination / attempt.id
    directory.mkdir(parents=True)
    # A real startup-failure schema, corrupted only in the reported known counter.
    # The unchanged audit_attempt rejects this formula inconsistency itself.
    (directory / "provider.json").write_text("[]")
    result = AttemptResult(
        attempt=attempt,
        started_at="2026-11-01T00:00:00Z",
        image=plan.image,
        catalog_digest=plan.catalog_digest,
        harness_digest=plan.harness_digest,
        prompt_digest="0" * 64,
        source_digest=None,
        status="provider_error",
        error="Synthetic startup failure",
        turns=(),
        tool_calls=0,
        implementation_seconds=0,
        grade=None,
        total_tokens=None,
        cost_usd=None,
        known_tokens=999999999999,
    )
    (directory / "result.json").write_text(result.model_dump_json())
    report = analyze(plan, destination, catalog)
    row = next(r for r in report["observations"] if r["attempt_id"] == attempt.id)
    assert row["artifact_issues"] and report["decision"] == "do-not-admit"
    assert row["known_tokens"] is None
    assert report["population"]["known_tokens_lower_bound"] == 0


def test_review_foreign_population_and_budget_exhaustion_do_not_admit() -> None:
    rows: list[dict[str, Any]] = [
        {
            "model": model,
            "language": language,
            "task": task,
            "recorded": True,
            "graded": True,
            "status": "completed",
            "success": repetition == 0,
            "behavioral_success": repetition == 0,
            "changed_source": True,
            "strict_semantic_failure": repetition == 1,
            "artifact_issues": [],
        }
        for model in ("terra", "luna")
        for language in LANGUAGES
        for task in TASKS
        for repetition in range(2)
    ]
    original_task = rows[0]["task"]
    rows[0]["task"] = "foreign-domain"
    assert not admission_gates(rows)["complete_48_observations"]["passed"]
    rows[0]["task"] = original_task
    rows[0]["status"] = "budget_exhausted"
    assert not admission_gates(rows)["zero_terminal_operational_outcomes"]["passed"]


def test_review_frozen_audits_accept_all_eight_retained_shell_controls() -> None:
    from langbench.experiments.plan import Plan
    from scripts.repair_analysis import audit_attempt

    root = Path(__file__).resolve().parents[1]
    base = root / "results/shell-controls-v1"
    if not (base / "plan.json").is_file():
        pytest.skip("Retained engineering-control evidence is not installed")
    plan = Plan.model_validate_json((base / "plan.json").read_bytes())
    catalog = Catalog(root / "catalogs/shell-controls-v1")
    assert len(plan.attempts) == 8
    for attempt in plan.attempts:
        directory = base / "attempts" / attempt.id
        result = AttemptResult.model_validate_json((directory / "result.json").read_bytes())
        facts = audit_attempt(plan, attempt, directory, catalog, result)
        assert facts["changed_source"] and facts["provider_context_verified"]


@pytest.mark.parametrize("fault", ["source-digest", "stdout", "case-actual", "known-tokens"])
def test_review_reused_audit_rejects_in_memory_control_corruptions(fault: str) -> None:
    from langbench.experiments.plan import Plan
    from scripts.repair_analysis import audit_attempt

    root = Path(__file__).resolve().parents[1]
    base = root / "results/shell-controls-v1"
    if not (base / "plan.json").is_file():
        pytest.skip("Retained engineering-control evidence is not installed")
    plan = Plan.model_validate_json((base / "plan.json").read_bytes())
    attempt = next(
        a
        for a in plan.attempts
        if a.variant == "large-baseline/python/descriptive" and a.model == "terra"
    )
    directory = base / "attempts" / attempt.id
    result = AttemptResult.model_validate_json((directory / "result.json").read_bytes())
    grade = result.grade
    assert grade is not None
    execution = grade.execution
    assert execution is not None
    if fault == "source-digest":
        result = result.model_copy(update={"source_digest": "0" * 64})
    elif fault == "known-tokens":
        result = result.model_copy(update={"known_tokens": 999999999999})
    elif fault == "stdout":
        result = result.model_copy(
            update={
                "grade": grade.model_copy(
                    update={"execution": execution.model_copy(update={"stdout": ""})}
                )
            }
        )
    else:
        original = grade.cases
        cases = (
            original[0].model_copy(update={"actual": "invented false witness", "passed": False}),
            *original[1:],
        )
        result = result.model_copy(update={"grade": grade.model_copy(update={"cases": cases})})
    with pytest.raises(ValueError):
        audit_attempt(
            plan, attempt, directory, Catalog(root / "catalogs/shell-controls-v1"), result
        )


@pytest.mark.parametrize(
    "foreign_identity", [False, True], ids=["unrelated-grade-failure", "foreign-attempt-identity"]
)
def test_review_accounting_retention_requires_the_scheduled_identity(
    tmp_path: Path,
    foreign_identity: bool,
) -> None:
    from langbench.experiments.plan import Plan

    root = Path(__file__).resolve().parents[1]
    controls = root / "results/shell-controls-v1"
    if not (controls / "plan.json").is_file():
        pytest.skip("Retained engineering-control evidence is not installed")
    catalog, plan = synthetic_catalog_and_plan(tmp_path)
    attempt = plan.attempts[0]
    old_plan = Plan.model_validate_json((controls / "plan.json").read_bytes())
    old_attempt = next(
        a
        for a in old_plan.attempts
        if a.model == attempt.model and a.variant.split("/")[1] == attempt.variant.split("/")[1]
    )
    original = controls / "attempts" / old_attempt.id
    result = AttemptResult.model_validate_json((original / "result.json").read_bytes())
    destination = tmp_path / "attempts"
    directory = destination / attempt.id
    directory.mkdir(parents=True)
    for name in ("prompt.txt", "provider.json", "tools.json", "turns.json", "submission.txt"):
        shutil.copyfile(original / name, directory / name)
    # The actual saved usage/wire/terminal evidence stays coherent. The 308-case
    # Grade deliberately contradicts this synthetic catalog's 96-case population.
    result = result.model_copy(
        update={
            "attempt": old_attempt if foreign_identity else attempt,
            "catalog_digest": plan.catalog_digest,
            "harness_digest": plan.harness_digest,
            "image": plan.image,
        }
    )
    (directory / "result.json").write_text(result.model_dump_json())
    report = analyze(plan, destination, catalog)
    row = next(r for r in report["observations"] if r["attempt_id"] == attempt.id)
    assert row["artifact_issues"] and report["decision"] == "do-not-admit"
    assert result.known_tokens is not None and result.known_tokens > 0
    if foreign_identity:
        assert row["known_tokens"] is None and not row["usage_accounting_validated"]
        assert report["population"]["known_tokens_lower_bound"] == 0
    else:
        assert row["known_tokens"] == result.known_tokens and row["usage_accounting_validated"]
        assert report["population"]["known_tokens_lower_bound"] == result.known_tokens
