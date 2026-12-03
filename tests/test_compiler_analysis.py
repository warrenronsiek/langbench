# @feature reporting
# @spec docs/features/reporting.md
# @boundary Synthetic saved compiler observations; no providers or candidate execution.
import hashlib
import json
import runpy
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any, cast

import pytest

from langbench.catalog.models import Case, Task, Variant
from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade
from langbench.execution.submission import source_packet
from langbench.experiments.plan import ExperimentConfig, Plan, freeze
from langbench.experiments.runner import AttemptResult
from langbench.providers.api import Turn


def compiler_population(tmp_path: Path) -> tuple[Plan, Path, Catalog]:
    root = tmp_path / "catalog"
    for family in ("closure-values", "closure-cells"):
        task_directory = root / family
        task_directory.mkdir(parents=True)
        public_case = Case(
            id="public", kind="feature", requirement="visible", stdin="1", stdout="1"
        )
        hidden = (
            Case(id="legacy", kind="regression", requirement="legacy", stdin="0 1", stdout="OK U"),
            Case(
                id="compiled",
                kind="feature",
                requirement="compile",
                stdin="1 1",
                stdout="IR 1 1 10 0 1 RUN OK I 1 F 9 T 0 H 0",
            ),
        )
        task = Task(id=family, title=family, cases=hidden, examples=(public_case,))
        (task_directory / "task.json").write_text(task.model_dump_json())
        (task_directory / "contract.md").write_text("Compile into the fixed VM.")
        for language in ("python", "javascript", "rust", "c"):
            extension = {"python": "py", "javascript": "mjs", "rust": "rs", "c": "h"}[language]
            variant = Variant.model_validate(
                {
                    "task": family,
                    "language": language,
                    "naming": "descriptive",
                    "source": f"solution.{extension}",
                    "build": "",
                    "run": "runner",
                }
            )
            specimen = task_directory / "variants" / language / "descriptive"
            (specimen / "starter").mkdir(parents=True)
            (specimen / "starter" / variant.source).write_text("starter\n")
            (specimen / "variant.json").write_text(variant.model_dump_json())
    catalog = Catalog(root)
    config = ExperimentConfig.model_validate(
        {
            "name": "synthetic-compiler",
            "interaction": "source-revision",
            "repetitions": 3,
            "models": {
                label: {
                    "provider": "codex",
                    "model": model,
                    "reasoning_effort": "medium",
                    "codex": {"version": "test", "sha256": "a" * 64},
                }
                for label, model in (("terra", "gpt-6.1-terra"), ("luna", "gpt-6-luna"))
            },
            "budget": {
                "max_turns": 3,
                "max_output_tokens": "provider-default",
                "max_reported_tokens": 360000,
                "max_seconds": 600,
            },
        }
    )
    plan = freeze(config, catalog, "sha256:synthetic")
    directory = tmp_path / "attempts"
    command = {"status": "exited", "exit_code": 0, "stdout": "", "stderr": "", "seconds": 0}
    for attempt in plan.attempts:
        saved = directory / attempt.id
        saved.mkdir(parents=True)
        variant = catalog.variant(attempt.variant)
        task = catalog.task(variant.task)
        workspace = tmp_path / "public" / attempt.id
        workspace.parent.mkdir(exist_ok=True)
        catalog.materialize(variant, workspace)
        initial = source_packet(catalog, variant, workspace)
        (saved / "prompt.txt").write_text(initial)
        source = "delivered\n"
        digest = hashlib.sha256(source.encode()).hexdigest()
        public = Grade.model_validate(
            {
                "build": command,
                "execution": command,
                "protocol_error": None,
                "cases": [
                    {
                        "id": case.id,
                        "kind": case.kind,
                        "requirement": case.requirement,
                        "expected": case.stdout,
                        "actual": case.stdout,
                        "passed": True,
                    }
                    for case in task.examples
                ],
            }
        )
        turns = tuple(
            Turn(
                text=json.dumps({"source": source}),
                calls=(),
                usage=None,
                cumulative_tokens=index * 10,
                model=config.models[attempt.model].model,
                stop="completed",
                termination="complete",
            )
            for index in (1, 2, 3)
        )
        prompt = initial
        for index in (1, 2, 3):
            revision = saved / "revisions" / str(index)
            revision.mkdir(parents=True)
            (revision / "prompt.txt").write_text(prompt)
            (revision / "source.txt").write_text(source)
            (revision / "source.sha256").write_text(digest + "\n")
            (revision / "public-grade.json").write_text(public.model_dump_json())
            prompt = json.dumps(
                {
                    "public_feedback": public.model_dump(mode="json"),
                    "instruction": "Return complete source.",
                }
            )
        (saved / "submission.txt").write_text(source)
        (saved / "turns.json").write_text("[" + ",".join(t.model_dump_json() for t in turns) + "]")
        cases = [
            {
                "id": case.id,
                "kind": case.kind,
                "requirement": case.requirement,
                "expected": case.stdout,
                "actual": case.stdout,
                "passed": True,
            }
            for case in task.cases
        ]
        if attempt.repetition == 2:
            cases[1].update(actual="IR 1 1 10 0 1 RUN OK I 2 F 9 T 0 H 0", passed=False)
        grade = Grade.model_validate(
            {"build": command, "execution": command, "protocol_error": None, "cases": cases}
        )
        result = AttemptResult(
            attempt=attempt,
            started_at="2026-10-31T00:00:00Z",
            image=plan.image,
            catalog_digest=plan.catalog_digest,
            harness_digest=plan.harness_digest,
            prompt_digest=hashlib.sha256(initial.encode()).hexdigest(),
            source_digest=digest,
            status="completed",
            error=None,
            turns=turns,
            tool_calls=0,
            implementation_seconds=1,
            grade=grade,
            total_tokens=None,
            cost_usd=None,
            known_tokens=30,
        )
        (saved / "result.json").write_text(result.model_dump_json())
    return plan, directory, catalog


def analyze(plan: Plan, directory: Path, catalog: Catalog) -> dict[str, Any]:
    module = runpy.run_path("scripts/compiler_analysis.py")
    operation = cast(Callable[[Plan, Path, Catalog], dict[str, Any]], module["analyze"])
    return operation(plan, directory, catalog)


def replace_failure(plan: Plan, directory: Path, replacement: str, repetition: int = 2) -> None:
    for attempt in plan.attempts:
        if attempt.repetition != repetition:
            continue
        path = directory / attempt.id / "result.json"
        result = AttemptResult.model_validate_json(path.read_text())
        assert result.grade is not None
        cases = (
            result.grade.cases[0],
            result.grade.cases[1].model_copy(
                update={
                    "actual": replacement,
                    "passed": replacement == result.grade.cases[1].expected,
                }
            ),
        )
        path.write_text(
            result.model_copy(
                update={"grade": result.grade.model_copy(update={"cases": cases})}
            ).model_dump_json()
        )


def test_compiler_analysis_accepts_variation_on_both_metrics(tmp_path: Path) -> None:
    plan, directory, catalog = compiler_population(tmp_path)
    report = analyze(plan, directory, catalog)
    assert report["decision"] == "admit"
    assert report["population"]["scheduled"] == report["population"]["graded"] == 48
    assert len(report["compiler_cells"]) == 16
    assert all(
        cell["exact_successes"] == cell["behavioral_successes"] == 2
        for cell in report["compiler_cells"].values()
    )
    assert all(
        cell["observable_mismatch_attempts"] == 1 for cell in report["compiler_cells"].values()
    )


@pytest.mark.parametrize(
    "replacement",
    [
        "IR 1 1 10 0 2 RUN OK I 1 F 9 T 0 H 0",
        "IR_ERROR SLOT",
        "UNSUPPORTED",
    ],
)
def test_compiler_analysis_cannot_call_serialization_or_ir_rejections_semantic_hardness(
    tmp_path: Path, replacement: str
) -> None:
    plan, directory, catalog = compiler_population(tmp_path)
    replace_failure(plan, directory, replacement)
    report = analyze(plan, directory, catalog)
    assert report["decision"] == "do-not-admit"
    assert not report["gates"]["actual_observable_failures_in_every_model_language"]["passed"]
    if replacement.startswith("IR "):
        assert all(
            cell["behavioral_successes"] == 3 and cell["witness_only_attempts"] == 1
            for cell in report["compiler_cells"].values()
        )
        assert not report["gates"]["no_behavioral_ceiling_or_floor"]["passed"]
    else:
        key = (
            "ir_rejection_attempts"
            if replacement.startswith("IR_ERROR")
            else "unsupported_attempts"
        )
        assert all(cell[key] == 1 for cell in report["compiler_cells"].values())


def test_compiler_analysis_rejects_ceiling_and_corrupt_evidence(tmp_path: Path) -> None:
    plan, directory, catalog = compiler_population(tmp_path)
    replace_failure(plan, directory, "IR 1 1 10 0 1 RUN OK I 1 F 9 T 0 H 0")
    report = analyze(plan, directory, catalog)
    assert report["decision"] == "do-not-admit"
    assert not report["gates"]["no_exact_ceiling_or_floor"]["passed"]
    (directory / plan.attempts[0].id / "revisions/3/source.sha256").write_text("0" * 64)
    report = analyze(plan, directory, catalog)
    assert report["artifact_issues"]
    assert not report["gates"]["source_artifact_integrity"]["passed"]


def test_compiler_analysis_rejects_missing_and_wrong_population(tmp_path: Path) -> None:
    plan, directory, catalog = compiler_population(tmp_path)
    (directory / plan.attempts[0].id / "result.json").unlink()
    report = analyze(plan, directory, catalog)
    assert report["decision"] == "do-not-admit"
    assert report["population"]["recorded"] == 47
    assert not report["gates"]["complete_observations"]["passed"]
    plan = plan.model_copy(update={"config": plan.config.model_copy(update={"repetitions": 1})})
    assert not analyze(plan, directory, catalog)["gates"]["frozen_compiler_population"]["passed"]


def test_compiler_analysis_retains_a_stable_level_bracket_without_demanding_random_errors(
    tmp_path: Path,
) -> None:
    plan, directory, catalog = compiler_population(tmp_path)
    for attempt in plan.attempts:
        path = directory / attempt.id / "result.json"
        result = AttemptResult.model_validate_json(path.read_text())
        assert result.grade is not None
        success = attempt.variant.startswith("closure-values/")
        compiled = result.grade.cases[1]
        actual = compiled.expected if success else "IR 1 1 10 0 1 RUN OK I 2 F 9 T 0 H 0"
        grade = result.grade.model_copy(
            update={
                "cases": (
                    result.grade.cases[0],
                    compiled.model_copy(update={"actual": actual, "passed": success}),
                )
            }
        )
        path.write_text(result.model_copy(update={"grade": grade}).model_dump_json())
    report = analyze(plan, directory, catalog)
    assert report["decision"] == "admit"
    assert all(
        cell["exact_successes"] == cell["behavioral_successes"] == 3
        for cell in report["compiler_model_language"].values()
    )
    assert len(report["level_diagnostics"]["exact_ceilings"]) == 8
    assert len(report["level_diagnostics"]["exact_floors"]) == 8


def test_compiler_analysis_design_gate_rejects_a_stronger_mislabeled_model(tmp_path: Path) -> None:
    plan, directory, catalog = compiler_population(tmp_path)
    models = dict(plan.config.models)
    models["terra"] = models["terra"].model_copy(update={"model": "gpt-6.1-sol"})
    plan = plan.model_copy(update={"config": plan.config.model_copy(update={"models": models})})
    report = analyze(plan, directory, catalog)
    assert not report["gates"]["frozen_compiler_population"]["passed"]


def test_compiler_analysis_accepts_one_success_but_rejects_a_floor(tmp_path: Path) -> None:
    plan, directory, catalog = compiler_population(tmp_path)
    wrong = "IR 1 1 10 0 1 RUN ERROR TYPE F 9 T 0 H 0"
    replace_failure(plan, directory, wrong, repetition=1)
    report = analyze(plan, directory, catalog)
    assert report["decision"] == "admit"
    assert all(cell["behavioral_successes"] == 1 for cell in report["compiler_cells"].values())
    replace_failure(plan, directory, wrong, repetition=0)
    report = analyze(plan, directory, catalog)
    assert report["decision"] == "do-not-admit"
    assert not report["gates"]["no_behavioral_ceiling_or_floor"]["passed"]


@pytest.mark.parametrize("failure", ["timeout", "output_limit", "protocol"])
def test_compiler_analysis_partial_output_from_failed_execution_cannot_establish_hardness(
    tmp_path: Path,
    failure: str,
) -> None:
    plan, directory, catalog = compiler_population(tmp_path)
    replace_failure(plan, directory, "IR 1 1 10 0 1 RUN OK I 2")
    for attempt in plan.attempts:
        if attempt.repetition != 2:
            continue
        saved = directory / attempt.id / "result.json"
        result = AttemptResult.model_validate_json(saved.read_text())
        assert result.grade is not None and result.grade.execution is not None
        if failure == "protocol":
            grade = result.grade.model_copy(update={"protocol_error": "wrong line count"})
        else:
            execution = result.grade.execution.model_copy(
                update={"status": failure, "exit_code": None}
            )
            grade = result.grade.model_copy(update={"execution": execution})
        saved.write_text(result.model_copy(update={"grade": grade}).model_dump_json())
    report = analyze(plan, directory, catalog)
    assert report["decision"] == "do-not-admit"
    assert not report["gates"]["actual_observable_failures_in_every_model_language"]["passed"]
    assert all(
        cell["observable_mismatch_attempts"] == 0 for cell in report["compiler_cells"].values()
    )
    assert all(
        cell["unconfirmed_run_difference_attempts"] == 1
        for cell in report["compiler_cells"].values()
    )


@pytest.mark.parametrize("three_revisions,passed", [(44, True), (43, False)])
def test_compiler_analysis_checks_the_revision_threshold(
    tmp_path: Path, three_revisions: int, passed: bool
) -> None:
    plan, directory, catalog = compiler_population(tmp_path)
    for attempt in plan.attempts[: 48 - three_revisions]:
        saved = directory / attempt.id
        result = AttemptResult.model_validate_json((saved / "result.json").read_text())
        result = result.model_copy(
            update={
                "status": "budget_exhausted",
                "turns": result.turns[:2],
                "known_tokens": 20,
                "implementation_seconds": 601,
            }
        )
        (saved / "result.json").write_text(result.model_dump_json())
        (saved / "turns.json").write_text(
            "[" + ",".join(t.model_dump_json() for t in result.turns) + "]"
        )
        shutil.rmtree(saved / "revisions" / "3")
    report = analyze(plan, directory, catalog)
    assert not report["artifact_issues"]
    assert report["population"]["three_revisions"] == three_revisions
    assert report["gates"]["at_least_44_of_48_three_revisions"]["passed"] is passed
    assert (report["decision"] == "admit") is passed
