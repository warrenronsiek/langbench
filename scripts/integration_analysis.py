# @feature reporting
# @spec docs/features/reporting.md
# @entrypoint admission_gates
# @boundary Saved V8 observations are validated by the frozen analyzer before aggregation.
"""Prospective admission rules for the equal three-domain V8 cohort."""

import argparse
import hashlib
import importlib.util
import json
import sys
from collections import Counter, defaultdict
from collections.abc import Callable
from pathlib import Path
from typing import Any, cast

from langbench.catalog.models import Case
from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade
from langbench.experiments.plan import Plan, validate_plan
from langbench.experiments.runner import AttemptResult
from scripts.repair_analysis import (
    CLI_SHA256,
    IMAGE,
    audit_accounting,
    audit_attempt,
    program_outcome,
    summarize,
    trace_objects,
)

TASKS = {"planar-overlay", "trace-deoptimization", "uniform-controller"}
LANGUAGES = {"c", "javascript", "python", "rust"}
MODELS = {"terra", "luna"}
OPERATIONAL = {
    "missing",
    "infrastructure_error",
    "provider_error",
    "submission_error",
    "refused",
    "truncated",
    "budget_exhausted",
}
AUDIT_SOURCE_SHA256 = "8843368a69f496843dfd00ecb7b2027ebc07a2656a3a9c1c3aa823cbfa495043"
AUDIT_DEPENDENCY_SHA256 = "1b97149a6e8b68ec01f0a784224efc332bab62dc3aa34bda8aec45d7759e2fe2"


def admission_gates(rows: list[dict[str, Any]]) -> dict[str, Any]:
    population = Counter((r["model"], r["language"], r["task"]) for r in rows)
    expected = {(m, language, task) for m in MODELS for language in LANGUAGES for task in TASKS}
    complete = (
        len(rows) == 48
        and set(population) == expected
        and set(population.values()) == {2}
        and all(r["recorded"] and r["graded"] for r in rows)
    )
    groups: dict[str, dict[tuple[str, str], list[dict[str, Any]]]] = {
        dimension: defaultdict(list) for dimension in ("language", "task")
    }
    for row in rows:
        for dimension, values in groups.items():
            values[row["model"], row[dimension]].append(row)
    gates: dict[str, Any] = {
        "complete_48_observations": {"passed": complete},
        "source_artifact_integrity": {
            "passed": not any(r["artifact_issues"] for r in rows),
        },
        "zero_terminal_operational_outcomes": {
            "passed": all(r["status"] not in OPERATIONAL for r in rows),
        },
    }
    for dimension, values in groups.items():
        size = 6 if dimension == "language" else 8
        primary = [group for (model, _), group in values.items() if model == "terra"]
        for field, label in (("success", "exact"), ("behavioral_success", "behavioral")):
            gates[f"primary_{dimension}_{label}_interior"] = {
                "passed": complete
                and all(1 <= sum(r[field] for r in group) < size for group in primary)
            }
        gates[f"primary_{dimension}_semantic_witness"] = {
            "passed": complete
            and all(
                any(
                    r["strict_semantic_failure"]
                    and r["changed_source"]
                    and r["status"] == "completed"
                    for r in group
                )
                for group in primary
            )
        }
    diagnostic = [group for (model, _), group in groups["language"].items() if model == "luna"]
    gates["diagnostic_no_language_ceiling"] = {
        "passed": complete
        and all(
            sum(r["success"] for r in group) < 6 and sum(r["behavioral_success"] for r in group) < 6
            for group in diagnostic
        )
    }
    return gates


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_behavior(catalog: Catalog, task: str) -> Callable[[str, str, str | None], dict[str, Any]]:
    """Load only trusted evaluator code bound by the already validated catalog."""
    path = catalog.root / task / "evaluator" / "behavior.py"
    if not path.is_file() or path.is_symlink():
        raise ValueError(f"missing trusted behavioral checker: {task}")
    spec = importlib.util.spec_from_file_location("v8_behavior_" + task.replace("-", "_"), path)
    if spec is None or spec.loader is None:
        raise ValueError("behavior checker cannot be imported")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    operation = getattr(module, "observe", None)
    if not callable(operation):
        raise ValueError("behavior checker lacks observe")
    return cast(Callable[[str, str, str | None], dict[str, Any]], operation)


def observations(
    grade: Grade,
    cases: tuple[Case, ...],
    observe: Callable[[str, str, str | None], dict[str, Any]],
) -> dict[str, Any]:
    rows = []
    for case, saved in zip(cases, grade.cases, strict=True):
        value = observe(case.stdin, case.stdout, saved.actual)
        if not isinstance(value, dict) or any(
            type(value.get(key)) is not bool
            for key in (
                "exact_success",
                "behavioral_success",
                "strict_semantic_failure",
                "complete_semantic_output",
            )
        ):
            raise ValueError("behavior checker returned an invalid observation")
        if value["exact_success"] and not value["behavioral_success"]:
            raise ValueError("exact required output contradicts semantic validation")
        if (
            value["strict_semantic_failure"]
            and (value["behavioral_success"] or not value["complete_semantic_output"])
        ) or (value["behavioral_success"] and not value["complete_semantic_output"]):
            raise ValueError("checker semantic and completeness claims contradict each other")
        rows.append({"id": case.id, "kind": case.kind, "mode": case.stdin.split()[0], **value})
    normal = program_outcome(grade) in {"exact_success", "wrong_answer"}
    complete = normal and all(row["complete_semantic_output"] for row in rows)
    strict = complete and any(
        row["kind"] == "feature" and row["strict_semantic_failure"] for row in rows
    )
    return {
        "success": normal and all(row["exact_success"] for row in rows),
        "raw_full_line_success": grade.success,
        "behavioral_success": normal and all(row["behavioral_success"] for row in rows),
        "strict_semantic_failure": strict,
        "complete_semantic_output": complete,
        "state_effect_mismatches": sum(
            row["strict_semantic_failure"] for row in rows if row["kind"] == "feature"
        ),
        "case_observations": rows,
    }


def analyze(plan: Plan, directory: Path, catalog: Catalog) -> dict[str, Any]:
    # Do not load evaluator code from a catalog that has drifted after freeze.
    validate_plan(plan, catalog)
    for name, expected_digest in (
        ("repair_analysis.py", AUDIT_SOURCE_SHA256),
        ("control_analysis.py", AUDIT_DEPENDENCY_SHA256),
    ):
        if sha256(Path(__file__).with_name(name)) != expected_digest:
            raise ValueError("shared saved-evidence audit source drifted")
    checkers = {task: load_behavior(catalog, task) for task in TASKS}
    expected_ids = {attempt.id for attempt in plan.attempts}
    issues = [
        f"foreign result directory: {path.parent.name}"
        for path in directory.glob("*/result.json")
        if path.parent.name not in expected_ids
    ]
    if len(expected_ids) != len(plan.attempts):
        issues.append("duplicate planned attempt IDs")
    rows: list[dict[str, Any]] = []
    for attempt in plan.attempts:
        task, language, naming = attempt.variant.split("/")
        row: dict[str, Any] = {
            "attempt_id": attempt.id,
            "model": attempt.model,
            "task": task,
            "language": language,
            "naming": naming,
            "recorded": False,
            "graded": False,
            "status": "missing",
            "success": False,
            "raw_full_line_success": False,
            "behavioral_success": False,
            "strict_semantic_failure": False,
            "changed_source": False,
            "known_tokens": None,
            "total_tokens": None,
            "reported_known_tokens": None,
            "reported_total_tokens": None,
            "usage_accounting_validated": False,
            "artifact_issues": [],
        }
        path = directory / attempt.id / "result.json"
        if not path.is_file():
            row["artifact_issues"].append("missing result")
        else:
            row["recorded"] = True
            try:
                result = AttemptResult.model_validate_json(path.read_bytes())
                row.update(
                    status=result.status,
                    graded=result.grade is not None,
                    reported_known_tokens=result.known_tokens,
                    reported_total_tokens=result.total_tokens,
                    error=result.error,
                    result_sha256=sha256(path),
                )
                if result.attempt != attempt or (
                    result.image,
                    result.catalog_digest,
                    result.harness_digest,
                ) != (plan.image, plan.catalog_digest, plan.harness_digest):
                    raise ValueError("frozen attempt identity differs before accounting")
                # Accounting is a separate observation: reject an inconsistent
                # counter without discarding validated usage if a later source
                # or Grade check fails. Never summarize unchecked claims.
                audit_accounting(result, trace_objects(path.parent / "provider.json"))
                row.update(
                    known_tokens=result.known_tokens,
                    total_tokens=result.total_tokens,
                    usage_accounting_validated=True,
                )
                row.update(audit_attempt(plan, attempt, path.parent, catalog, result))
                if result.grade is not None:
                    row["program_outcome"] = program_outcome(result.grade)
                    row.update(observations(result.grade, catalog.task(task).cases, checkers[task]))
                    row["changed_state_effect_witness"] = (
                        row["strict_semantic_failure"]
                        and row["changed_source"]
                        and result.status == "completed"
                    )
            except (ValueError, KeyError, IndexError, OSError, UnicodeError) as failure:
                row["artifact_issues"].append(
                    str(failure) if isinstance(failure, ValueError) else type(failure).__name__
                )
        issues.extend(f"{attempt.id}: {issue}" for issue in row["artifact_issues"])
        rows.append(row)
    groups: dict[str, dict[str, list[dict[str, Any]]]] = {
        dimension: defaultdict(list)
        for dimension in ("model_language", "model_task", "model_language_task")
    }
    for row in rows:
        groups["model_language"][row["model"] + "/" + row["language"]].append(row)
        groups["model_task"][row["model"] + "/" + row["task"]].append(row)
        groups["model_language_task"][
            row["model"] + "/" + row["language"] + "/" + row["task"]
        ].append(row)
    summaries = {
        dimension: {key: summarize(group) for key, group in sorted(values.items())}
        for dimension, values in groups.items()
    }
    for dimension, values in groups.items():
        for key, group in values.items():
            summaries[dimension][key]["raw_full_line_successes"] = sum(
                row["raw_full_line_success"] for row in group
            )
    gates = admission_gates(rows)
    gates["source_artifact_integrity"]["passed"] = not issues
    actual = Counter((a.variant, a.model, a.repetition) for a in plan.attempts)
    expected = {
        (f"{task}/{language}/descriptive", model, repetition)
        for task in TASKS
        for language in LANGUAGES
        for model in MODELS
        for repetition in range(2)
    }
    pins = {
        key: (m.provider, m.model, m.reasoning_effort, m.codex.version, m.codex.sha256)
        for key, m in plan.config.models.items()
        if m.codex is not None
    }
    budget = plan.config.budget
    gates["frozen_design"] = {
        "passed": set(actual) == expected
        and set(actual.values()) == {1}
        and plan.image == IMAGE
        and plan.config.interaction == "agentic-shell"
        and plan.config.repetitions == 2
        and plan.config.parallelism == 4
        and (
            budget.max_turns,
            budget.max_seconds,
            budget.max_reported_tokens,
            budget.max_output_tokens,
            budget.tool_seconds,
            budget.runtime_output_bytes,
            budget.program_seconds,
        )
        == (60, 1200, 720000, "provider-default", 90, 1048576, 30)
        and pins
        == {
            "terra": ("codex", "gpt-6.1-terra", "medium", "codex-cli 0.162.1", CLI_SHA256),
            "luna": ("codex", "gpt-6-luna", "medium", "codex-cli 0.162.1", CLI_SHA256),
        }
        and all(
            len(catalog.task(task).cases) == 96
            and len(catalog.task(task).examples) == 8
            and Counter(c.kind for c in catalog.task(task).cases)
            == {"feature": 80, "regression": 16}
            for task in TASKS
        )
    }
    return {
        "purpose": "V8 matched three-domain feature integration development calibration",
        "population": summarize(rows),
        **summaries,
        "observations": rows,
        "artifact_issues": issues,
        "gates": gates,
        "decision": "admit" if all(g["passed"] for g in gates.values()) else "do-not-admit",
        "analysis_sha256": sha256(Path(__file__)),
        "shared_saved_evidence_audit_sha256": AUDIT_SOURCE_SHA256,
        "behavior_checkers": {
            task: sha256(catalog.root / task / "evaluator" / "behavior.py") for task in TASKS
        },
        "interpretation": (
            "All predefined tasks and scheduled slots retained. Required-output exact "
            "excludes unrestricted compiled IR spelling; raw whole-line success is separate. "
            "Strict witnesses require complete normally exited changed completed programs. "
            "No candidate execution or regrading. "
            "This is development calibration, not language ranking."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("attempts", type=Path)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("preserve the prior analysis; select a new output path")
    report = analyze(
        Plan.model_validate_json(args.plan.read_bytes()), args.attempts, Catalog(args.catalog)
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("decision", "population", "gates")}, indent=2))
    return 0 if report["decision"] == "admit" else 1


if __name__ == "__main__":
    raise SystemExit(main())
