# @feature experiments
# @spec docs/features/experiments.md
# @boundary Synthetic local outcomes exercise the retained read-only calibration analysis.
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


def synthetic_pilot(
    tmp_path: Path,
    family_languages: tuple[tuple[str, ...], ...] = (("python", "javascript"), ("rust", "c")) * 5,
) -> tuple[Plan, Path, Catalog]:
    root = tmp_path / "catalog"
    variants = []
    for index, languages in enumerate(family_languages):
        family = f"family-{index}"
        directory = root / family
        directory.mkdir(parents=True)
        public = Case(id="public", kind="regression", requirement="visible", stdin="1", stdout="1")
        hidden = Case(id="hidden", kind="feature", requirement="hidden", stdin="2", stdout="2")
        task = Task(id=family, title=family, cases=(hidden,), examples=(public,))
        (directory / "task.json").write_text(task.model_dump_json())
        (directory / "contract.md").write_text("Return the supplied integer.")
        for language in languages:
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
            specimen = directory / "variants" / language / "descriptive"
            (specimen / "starter").mkdir(parents=True)
            (specimen / "starter" / variant.source).write_text("starter\n")
            (specimen / "variant.json").write_text(variant.model_dump_json())
            variants.append(variant.id)
    catalog = Catalog(root)
    config = ExperimentConfig.model_validate(
        {
            "name": "synthetic-pilot",
            "interaction": "source-revision",
            "models": {
                label: {
                    "provider": "codex",
                    "model": model,
                    "reasoning_effort": "medium",
                    "codex": {"version": "test", "sha256": "a" * 64},
                }
                for label, model in (("terra", "gpt-6.1-terra"), ("luna", "gpt-6-luna"))
            },
            "variants": variants,
            "repetitions": 1,
            "budget": {
                "max_turns": 3,
                "max_output_tokens": "provider-default",
                "max_reported_tokens": 180000,
                "max_seconds": 600,
            },
        }
    )
    plan = freeze(config, catalog, "sha256:synthetic")
    results = tmp_path / "attempts"
    for attempt in plan.attempts:
        directory = results / attempt.id
        directory.mkdir(parents=True)
        variant = catalog.variant(attempt.variant)
        workspace = tmp_path / "public" / attempt.id
        workspace.parent.mkdir(exist_ok=True)
        catalog.materialize(variant, workspace)
        prompt = source_packet(catalog, variant, workspace)
        (directory / "prompt.txt").write_text(prompt)
        source = f"delivered {attempt.id}\n"
        digest = hashlib.sha256(source.encode()).hexdigest()
        success = int(variant.task.rsplit("-", 1)[1]) >= 4

        def graded(case: Case, passed: bool) -> Grade:
            command = {"status": "exited", "exit_code": 0, "stdout": "", "stderr": "", "seconds": 0}
            return Grade.model_validate(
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
                            "actual": case.stdout if passed else "wrong",
                            "passed": passed,
                        }
                    ],
                }
            )

        public_grade = graded(catalog.task(variant.task).examples[0], True)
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
        for index in (1, 2, 3):
            revision = directory / "revisions" / str(index)
            revision.mkdir(parents=True)
            (revision / "source.txt").write_text(source)
            (revision / "source.sha256").write_text(digest + "\n")
            (revision / "public-grade.json").write_text(public_grade.model_dump_json())
            (revision / "prompt.txt").write_text(prompt)
            prompt = json.dumps(
                {
                    "public_feedback": public_grade.model_dump(mode="json"),
                    "instruction": "Return complete source.",
                }
            )
        (directory / "submission.txt").write_text(source)
        (directory / "turns.json").write_text(
            "[" + ",".join(turn.model_dump_json() for turn in turns) + "]"
        )
        result = AttemptResult(
            attempt=attempt,
            started_at="2026-10-31T00:00:00Z",
            image=plan.image,
            catalog_digest=plan.catalog_digest,
            harness_digest=plan.harness_digest,
            prompt_digest=hashlib.sha256((directory / "prompt.txt").read_bytes()).hexdigest(),
            source_digest=digest,
            status="completed",
            error=None,
            turns=turns,
            tool_calls=0,
            implementation_seconds=1,
            grade=graded(catalog.task(variant.task).cases[0], success),
            total_tokens=None,
            cost_usd=None,
            known_tokens=30,
        )
        (directory / "result.json").write_text(result.model_dump_json())
    return plan, results, catalog


def analyzer() -> Callable[[Plan, Path, Catalog], dict[str, Any]]:
    module = runpy.run_path("scripts/challenge_analysis.py")
    return cast(Callable[[Plan, Path, Catalog], dict[str, Any]], module["analyze"])


def test_calibration_analysis_applies_all_predeclared_gates_and_explicit_denominators(
    tmp_path: Path,
) -> None:
    plan, results, catalog = synthetic_pilot(tmp_path)
    report = analyzer()(plan, results, catalog)
    assert report["decision"] == "admit"
    assert all(gate["passed"] for gate in report["gates"].values())
    assert report["population"]["scheduled"] == 40
    assert report["population"]["graded"] == 40
    assert report["population"]["successes"] == 24
    assert report["population"]["scheduled_success_rate"] == 0.6
    assert report["population"]["graded_success_rate"] == 0.6
    assert report["pooled_semantic_failure_families"] == [f"family-{i}" for i in range(4)]
    assert report["groups"]["model"]["luna"]["semantic_failures"] == 8
    assert report["groups"]["model"]["terra"]["successes"] == 12


@pytest.mark.parametrize(
    "damage",
    [
        "source-digest",
        "final-application",
        "hidden-feedback",
        "missing-result",
        "duplicate-result",
        "truncated",
    ],
)
def test_calibration_analysis_rejects_incomplete_or_corrupted_evidence(
    tmp_path: Path, damage: str
) -> None:
    plan, results, catalog = synthetic_pilot(tmp_path)
    directory = results / plan.attempts[0].id
    if damage == "source-digest":
        (directory / "revisions" / "2" / "source.sha256").write_text("0" * 64)
    elif damage == "final-application":
        (directory / "submission.txt").write_text("different source\n")
    elif damage == "hidden-feedback":
        result = AttemptResult.model_validate_json((directory / "result.json").read_text())
        assert result.grade is not None
        (directory / "revisions" / "1" / "public-grade.json").write_text(
            result.grade.model_dump_json()
        )
    elif damage == "missing-result":
        (directory / "result.json").unlink()
    elif damage == "duplicate-result":
        duplicate = results / "unexpected-copy"
        duplicate.mkdir()
        (duplicate / "result.json").write_bytes((directory / "result.json").read_bytes())
    else:
        result = AttemptResult.model_validate_json((directory / "result.json").read_text())
        (directory / "result.json").write_text(
            result.model_copy(update={"status": "truncated", "grade": None}).model_dump_json()
        )
    report = analyzer()(plan, results, catalog)
    assert report["decision"] == "do-not-admit"
    if damage == "missing-result":
        assert report["population"]["scheduled"] == 40
        assert report["population"]["recorded"] == 39
        assert report["population"]["graded"] == 39
    elif damage == "truncated":
        assert report["population"]["graded"] == 39
        assert report["population"]["outcomes"]["truncated"] == 1
    else:
        assert report["artifact_issues"]


@pytest.mark.parametrize("full_rounds,admit", [(36, True), (35, False)])
def test_calibration_analysis_uses_scheduled_population_for_ninety_percent_gate(
    tmp_path: Path, full_rounds: int, admit: bool
) -> None:
    plan, results, catalog = synthetic_pilot(tmp_path)
    for attempt in plan.attempts[: 40 - full_rounds]:
        directory = results / attempt.id
        result = AttemptResult.model_validate_json((directory / "result.json").read_text())
        result = result.model_copy(
            update={
                "status": "budget_exhausted",
                "turns": result.turns[:2],
                "known_tokens": 20,
                "implementation_seconds": 601,
            }
        )
        (directory / "result.json").write_text(result.model_dump_json())
        (directory / "turns.json").write_text(
            "[" + ",".join(turn.model_dump_json() for turn in result.turns) + "]"
        )
        shutil.rmtree(directory / "revisions" / "3")
    report = analyzer()(plan, results, catalog)
    assert not report["artifact_issues"]
    assert report["population"]["graded"] == 40
    gate = report["gates"]["at_least_90_percent_three_revisions"]
    assert gate["observed"] == full_rounds
    assert gate["passed"] is admit
    assert (report["decision"] == "admit") is admit


def test_calibration_analysis_rejects_unregistered_shorter_time_budget(tmp_path: Path) -> None:
    plan, results, catalog = synthetic_pilot(tmp_path)
    plan = plan.model_copy(
        update={
            "config": plan.config.model_copy(
                update={"budget": plan.config.budget.model_copy(update={"max_seconds": 120})}
            )
        }
    )
    report = analyzer()(plan, results, catalog)
    assert report["decision"] == "do-not-admit"
    assert not report["gates"]["frozen_calibration_population"]["passed"]


@pytest.mark.parametrize("omit_one_failure", [False, True])
def test_calibration_analysis_checks_each_model_and_distinct_failure_families(
    tmp_path: Path, omit_one_failure: bool
) -> None:
    plan, results, catalog = synthetic_pilot(tmp_path)
    failures = {
        ("terra", "family-0/python/descriptive"),
        ("terra", "family-1/rust/descriptive"),
        ("luna", "family-2/python/descriptive"),
        ("luna", "family-3/rust/descriptive"),
    }
    if omit_one_failure:
        failures.remove(("terra", "family-1/rust/descriptive"))
    for attempt in plan.attempts:
        path = results / attempt.id / "result.json"
        result = AttemptResult.model_validate_json(path.read_text())
        assert result.grade is not None
        success = (attempt.model, attempt.variant) not in failures
        cases = tuple(
            case.model_copy(
                update={"actual": case.expected if success else "wrong", "passed": success}
            )
            for case in result.grade.cases
        )
        grade = result.grade.model_copy(update={"cases": cases})
        path.write_text(result.model_copy(update={"grade": grade}).model_dump_json())
    report = analyzer()(plan, results, catalog)
    assert (report["decision"] == "admit") is not omit_one_failure
    assert report["groups"]["model"]["terra"]["semantic_failures"] == 2 - omit_one_failure
    assert report["groups"]["model"]["luna"]["semantic_failures"] == 2
    assert len(report["pooled_semantic_failure_families"]) == 4 - omit_one_failure
