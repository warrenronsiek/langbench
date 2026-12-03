# @feature reporting
# @spec docs/features/reporting.md
# @boundary Read-only retained compiler Grades; never runs providers or candidate programs.
"""Audit compiler calibration with separate canonical-IR and execution observations."""

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from langbench.catalog.store import Catalog
from langbench.experiments.plan import Plan
from langbench.experiments.runner import AttemptResult
from scripts import challenge_analysis

LEVELS = {"closure-values", "closure-cells"}
LANGUAGES = {"python", "javascript", "rust", "c"}
MODELS = {"terra", "luna"}


def executed_observables(line: str | None) -> str | None:
    """Read the fixed runner's full RUN witness; do not reinterpret or execute its IR."""
    if line is None or not line.startswith("IR ") or line.count(" RUN ") != 1:
        return None
    ir, observables = line[3:].split(" RUN ")
    if not ir or any(re.fullmatch(r"-?[0-9]+", token) is None for token in ir.split(" ")):
        return None
    return observables if observables.startswith(("OK ", "ERROR ")) else None


def compiler_observation(result: AttemptResult, task_modes: dict[str, str]) -> dict[str, Any]:
    """Separate exact delivery, executable output, and rejected/missing compiler IR."""
    grade = result.grade
    assert grade is not None
    counts = Counter(
        {
            "compiled_cases": 0,
            "run_matches": 0,
            "observable_mismatches": 0,
            "witness_only_cases": 0,
            "ir_rejections": 0,
            "unsupported": 0,
            "missing_or_other_output": 0,
            "legacy_cases": 0,
            "legacy_mismatches": 0,
        }
    )
    for case in grade.cases:
        if task_modes[case.id] == "0":
            counts["legacy_cases"] += 1
            counts["legacy_mismatches"] += not case.passed
            continue
        counts["compiled_cases"] += 1
        expected = executed_observables(case.expected)
        if expected is None:
            raise ValueError("compiled gold case lacks complete IR/RUN witness")
        actual = executed_observables(case.actual)
        if actual is not None:
            if actual == expected:
                counts["run_matches"] += 1
                counts["witness_only_cases"] += not case.passed
            else:
                counts["observable_mismatches"] += 1
        elif case.actual is not None and case.actual.startswith("IR_ERROR "):
            counts["ir_rejections"] += 1
        elif case.actual == "UNSUPPORTED":
            counts["unsupported"] += 1
        else:
            counts["missing_or_other_output"] += 1
    normal = (
        grade.build.status == "exited"
        and grade.build.exit_code == 0
        and grade.execution is not None
        and grade.execution.status == "exited"
        and grade.execution.exit_code == 0
        and grade.protocol_error is None
    )
    compiled = counts["compiled_cases"]
    behavior = (
        normal
        and compiled > 0
        and counts["run_matches"] == compiled
        and counts["legacy_mismatches"] == 0
    )
    return {
        **counts,
        "observable_mismatches": counts["observable_mismatches"] if normal else 0,
        "unconfirmed_run_differences": counts["observable_mismatches"] if not normal else 0,
        "normal_execution": normal,
        "behavioral_success": behavior,
        "valid_ir_all_cases": normal
        and compiled > 0
        and counts["run_matches"] + counts["observable_mismatches"] == compiled,
        "witness_only_failure": behavior and not grade.success,
    }


def compiler_cell(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "scheduled": len(rows),
        "graded": sum(row["graded"] for row in rows),
        "exact_successes": sum(row["success"] for row in rows),
        "behavioral_successes": sum(row.get("behavioral_success", False) for row in rows),
        "valid_ir_attempts": sum(row.get("valid_ir_all_cases", False) for row in rows),
        "observable_mismatch_attempts": sum(
            row.get("observable_mismatches", 0) > 0 for row in rows
        ),
        "unconfirmed_run_difference_attempts": sum(
            row.get("unconfirmed_run_differences", 0) > 0 for row in rows
        ),
        "witness_only_attempts": sum(row.get("witness_only_failure", False) for row in rows),
        "ir_rejection_attempts": sum(row.get("ir_rejections", 0) > 0 for row in rows),
        "unsupported_attempts": sum(row.get("unsupported", 0) > 0 for row in rows),
        "legacy_regression_attempts": sum(row.get("legacy_mismatches", 0) > 0 for row in rows),
    }


def analyze(plan: Plan, directory: Path, catalog: Catalog) -> dict[str, Any]:
    """Apply the prospective 48-attempt gates without regrading or running submissions."""
    report = challenge_analysis.audit_population(plan, directory, catalog)
    rows = report["observations"]
    for row in rows:
        if not row["graded"]:
            continue
        try:
            task = catalog.task(row["task"])
            modes = {case.id: case.stdin.split()[0] for case in task.cases}
            if set(modes.values()) != {"0", "1"}:
                raise ValueError("task must contain both legacy and compiled cases")
            result = AttemptResult.model_validate_json(
                (directory / row["attempt_id"] / "result.json").read_text()
            )
            row.update(compiler_observation(result, modes))
        except (ValueError, OSError, UnicodeError) as failure:
            report["artifact_issues"].append(
                f"{row['attempt_id']}: compiler witness audit {type(failure).__name__}"
            )
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    model_language: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[f"{row['model']}/{row['language']}/{row['task']}"].append(row)
        model_language[f"{row['model']}/{row['language']}"].append(row)
    cells = {name: compiler_cell(group) for name, group in sorted(grouped.items())}
    model_languages = {name: compiler_cell(group) for name, group in sorted(model_language.items())}
    expected_cells = {
        f"{model}/{language}/{task}"
        for model in MODELS
        for language in LANGUAGES
        for task in LEVELS
    }
    expected_attempts = {
        (f"{task}/{language}/descriptive", model, repetition)
        for task in LEVELS
        for language in LANGUAGES
        for model in MODELS
        for repetition in range(3)
    }
    actual_attempts = Counter((a.variant, a.model, a.repetition) for a in plan.attempts)
    configured_models = {
        label: (model.provider, model.model, model.reasoning_effort)
        for label, model in plan.config.models.items()
    }
    budget = plan.config.budget
    design = (
        len(rows) == 48
        and set(cells) == expected_cells
        and set(actual_attempts) == expected_attempts
        and set(actual_attempts.values()) == {1}
        and set(plan.config.models) == MODELS
        and configured_models
        == {
            "terra": ("codex", "gpt-6.1-terra", "medium"),
            "luna": ("codex", "gpt-6-luna", "medium"),
        }
        and plan.config.interaction == "source-revision"
        and plan.config.repetitions == 3
        and budget.max_turns == 3
        and budget.max_seconds == 600
        and budget.max_reported_tokens == 360000
        and budget.max_output_tokens == "provider-default"
    )
    overall = report["population"]
    prohibited = {
        status: overall["outcomes"].get(status, 0)
        for status in sorted(challenge_analysis.NON_SEMANTIC)
    }
    gates = {
        "frozen_compiler_population": {
            "passed": design,
            "required": "48 attempts: 2 related levels x 4 languages x 2 models x 3 conversations; "
            "descriptive naming, 3 revisions, 600 seconds, 360000 reported tokens, "
            "provider-default",
        },
        "complete_observations": {
            "passed": overall["recorded"] == overall["graded"] == 48,
            "recorded": overall["recorded"],
            "graded": overall["graded"],
            "required": 48,
        },
        "source_artifact_integrity": {
            "passed": not report["artifact_issues"],
            "issue_count": len(report["artifact_issues"]),
        },
        "zero_nonsemantic_failures": {
            "passed": not any(prohibited.values()),
            "outcomes": prohibited,
        },
        "at_least_44_of_48_three_revisions": {
            "passed": overall["three_revisions"] >= 44,
            "observed": overall["three_revisions"],
            "required": 44,
        },
        "no_exact_ceiling_or_floor": {
            "passed": set(model_languages)
            == {f"{model}/{language}" for model in MODELS for language in LANGUAGES}
            and all(
                cell["scheduled"] == cell["graded"] == 6 and 1 <= cell["exact_successes"] <= 5
                for cell in model_languages.values()
            ),
            "required": "Each model/language group has 1..5 exact full successes in "
            "6 conversations across the two prospectively weighted levels",
        },
        "no_behavioral_ceiling_or_floor": {
            "passed": set(model_languages)
            == {f"{model}/{language}" for model in MODELS for language in LANGUAGES}
            and all(
                cell["scheduled"] == cell["graded"] == 6 and 1 <= cell["behavioral_successes"] <= 5
                for cell in model_languages.values()
            ),
            "required": "Each model/language group has 1..5 complete behavioral "
            "successes in 6 conversations, ignoring IR differences",
        },
        "actual_observable_failures_in_every_model_language": {
            "passed": set(model_languages)
            == {f"{model}/{language}" for model in MODELS for language in LANGUAGES}
            and all(cell["observable_mismatch_attempts"] >= 1 for cell in model_languages.values()),
            "required": "Each model/language has an actual returned VM observable mismatch; "
            "formatting, rejected IR, build failure and timeout alone cannot establish "
            "semantic hardness",
        },
    }
    report.update(
        purpose="Compiler-v5 development calibration; two related levels on one legacy core",
        compiler_cells=cells,
        compiler_model_language=model_languages,
        level_diagnostics={
            f"{metric}_{label}": [
                name
                for name, cell in cells.items()
                if cell["graded"] == 3 and cell[f"{metric}_successes"] == count
            ]
            for metric in ("exact", "behavioral")
            for label, count in (("ceilings", 3), ("floors", 0))
        },
        gates=gates,
        decision="admit" if all(g["passed"] for g in gates.values()) else "do-not-admit",
        analysis_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        shared_source_audit_sha256=hashlib.sha256(
            Path(challenge_analysis.__file__).read_bytes()
        ).hexdigest(),
        interpretation="Descriptive calibration, not independent families or confirmation. "
        "All sixteen level cells and their ceilings/floors remain visible; aggregate admission "
        "does not certify each level or authorize a larger comparison. Behavioral metrics "
        "compare saved full RUN output only; "
        "strict canonical grades are unchanged. Unknown subscription allocation remains unknown.",
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("attempts", type=Path)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Preserve the prior analysis and choose a new output path")
    report = analyze(
        Plan.model_validate_json(args.plan.read_text()), args.attempts, Catalog(args.catalog)
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(
        json.dumps(
            {
                key: report[key]
                for key in ("decision", "population", "gates", "compiler_cells", "artifact_issues")
            },
            indent=2,
        )
    )
    return 0 if report["decision"] == "admit" else 1


if __name__ == "__main__":
    raise SystemExit(main())
