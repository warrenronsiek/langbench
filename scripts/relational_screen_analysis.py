# @feature reporting
# @spec docs/features/reporting.md
# @entrypoint analyze
# @boundary Private JSON observers and pinned source/provider diagnostics remain open evidence.
"""Prospective three-attempt Python correlated-query compiler screen."""

import argparse
import json
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from typing import Any

from langbench.catalog.models import Case
from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade
from langbench.experiments.plan import Plan, validate_plan
from langbench.experiments.runner import AttemptResult
from scripts import integration_analysis, repair_analysis
from scripts.pattern_screen_analysis import (
    FROZEN_AUDIT_SOURCE,
    FROZEN_CONTROL_SOURCE,
    FROZEN_OBSERVATION_SOURCE,
    sha256,
)
from scripts.pattern_screen_analysis import (
    OPERATIONAL as OPERATIONAL,
)
from scripts.pattern_screen_analysis import (
    ScreenAttempt as ScreenAttempt,
)
from scripts.pattern_screen_analysis import (
    SemanticObservation as SemanticObservation,
)
from scripts.pattern_screen_analysis import (
    summarize as summarize,
)

TASK = "correlated-query"
VARIANT = TASK + "/python/descriptive"
FROZEN_SCREEN_SOURCE = "579854b19a237179a7c28815e6090ba6974ad9e9ab025c86cbbc78a7a642fe05"


def observations(
    grade: Grade,
    cases: tuple[Case, ...],
    observe: Callable[[str, str, str | None], dict[str, Any]],
) -> SemanticObservation:
    """Use pinned completeness rules with prospective correct-feature JSON eligibility."""
    pending = iter(cases)

    def classify(stdin: str, expected: str, actual: str | None) -> dict[str, Any]:
        case = next(pending)
        value = observe(stdin, expected, actual)
        if not isinstance(value, dict) or type(value.get("nontrivial_feature_success")) is not bool:
            raise ValueError("checker nontrivial positive success must be a boolean")
        if value["nontrivial_feature_success"] and (
            case.kind != "feature" or value.get("behavioral_success") is not True
        ):
            raise ValueError("checker nontrivial positive success contradicts case evidence")
        return value

    raw = integration_analysis.observations(grade, cases, classify)
    disagreements = raw.pop("state_effect_mismatches")
    return SemanticObservation(
        **raw,
        semantic_disagreements=disagreements,
        nontrivial_feature_successes=sum(
            row["nontrivial_feature_success"] for row in raw["case_observations"]
        ),
    )


def admission_gates(rows: list[ScreenAttempt]) -> dict[str, dict[str, bool]]:
    population = Counter((r.model, r.task, r.language, r.naming, r.repetition) for r in rows)
    expected = {("terra", TASK, "python", "descriptive", i) for i in range(3)}
    complete = (
        len(rows) == 3
        and len({r.attempt_id for r in rows}) == 3
        and set(population) == expected
        and set(population.values()) == {1}
        and all(r.recorded and r.graded for r in rows)
    )
    return {
        "complete_3_observations": {"passed": complete},
        "source_artifact_integrity": {"passed": not any(r.artifact_issues for r in rows)},
        "zero_terminal_operational_outcomes": {
            "passed": all(r.status not in OPERATIONAL for r in rows)
        },
        "required_exact_interior": {
            "passed": complete and 1 <= sum(r.observation.success for r in rows) <= 2
        },
        "behavioral_interior": {
            "passed": complete and 1 <= sum(r.observation.behavioral_success for r in rows) <= 2
        },
        "calibrated_semantic_witness": {
            "passed": complete and any(r.calibrated_witness for r in rows)
        },
    }


def screen_diagnosis(rows: list[ScreenAttempt]) -> str:
    gates = admission_gates(rows)
    if not all(
        gates[k]["passed"]
        for k in (
            "complete_3_observations",
            "source_artifact_integrity",
            "zero_terminal_operational_outcomes",
        )
    ):
        return "invalid_or_incomplete"
    exact = sum(r.observation.success for r in rows)
    behavioral = sum(r.observation.behavioral_success for r in rows)
    if exact == 3 or behavioral == 3:
        return "reject_ceiling"
    if exact == 0 or behavioral == 0:
        return "reject_floor"
    return "mixed"


def frozen_design(plan: Plan, catalog: Catalog) -> bool:
    population = Counter((a.variant, a.model, a.repetition) for a in plan.attempts)
    pins = {
        key: (m.provider, m.model, m.reasoning_effort, m.codex.version, m.codex.sha256)
        for key, m in plan.config.models.items()
        if m.codex is not None
    }
    b = plan.config.budget
    task = catalog.task(TASK)
    return (
        set(population) == {(VARIANT, "terra", i) for i in range(3)}
        and set(population.values()) == {1}
        and plan.image == repair_analysis.IMAGE
        and plan.config.interaction == "agentic-shell"
        and plan.config.seed == 20261107
        and plan.config.repetitions == 3
        and plan.config.parallelism == 4
        and set(plan.config.models) == {"terra"}
        and (
            b.max_turns,
            b.max_seconds,
            b.max_reported_tokens,
            b.max_output_tokens,
            b.tool_seconds,
            b.runtime_output_bytes,
            b.program_seconds,
        )
        == (60, 1200, 720000, "provider-default", 90, 1048576, 30)
        and pins
        == {
            "terra": (
                "codex",
                "gpt-6.1-terra",
                "medium",
                "codex-cli 0.162.1",
                repair_analysis.CLI_SHA256,
            )
        }
        and len(task.cases) == 96
        and Counter(c.kind for c in task.cases) == {"feature": 80, "regression": 16}
        and len(task.examples) == 8
        and all(c.kind == "feature" for c in task.examples)
    )


def analyze(plan: Plan, directory: Path, catalog: Catalog) -> dict[str, Any]:
    for name, expected in (
        ("integration_analysis.py", FROZEN_OBSERVATION_SOURCE),
        ("repair_analysis.py", FROZEN_AUDIT_SOURCE),
        ("control_analysis.py", FROZEN_CONTROL_SOURCE),
        ("pattern_screen_analysis.py", FROZEN_SCREEN_SOURCE),
    ):
        if sha256(Path(__file__).with_name(name)) != expected:
            raise ValueError("shared observation or saved-evidence source drifted")
    validate_plan(plan, catalog)
    observe = integration_analysis.load_behavior(catalog, TASK)
    expected_ids = {a.id for a in plan.attempts}
    issues = [
        f"foreign result directory: {p.parent.name}"
        for p in directory.glob("*/result.json")
        if p.parent.name not in expected_ids
    ]
    if len(expected_ids) != len(plan.attempts):
        issues.append("duplicate planned attempt IDs")
    rows = []
    for attempt in plan.attempts:
        task, language, naming = attempt.variant.split("/")
        row = ScreenAttempt(
            attempt.id,
            attempt.repetition,
            task=task,
            language=language,
            naming=naming,
            model=attempt.model,
        )
        path = directory / attempt.id / "result.json"
        if not path.is_file():
            row.artifact_issues.append("missing result")
        else:
            row.recorded = True
            try:
                result = AttemptResult.model_validate_json(path.read_bytes())
                row.status, row.graded = result.status, result.grade is not None
                row.evidence.update(
                    error=result.error,
                    result_sha256=sha256(path),
                    reported_known_tokens=result.known_tokens,
                    reported_total_tokens=result.total_tokens,
                )
                if result.attempt != attempt or (
                    result.image,
                    result.catalog_digest,
                    result.harness_digest,
                ) != (plan.image, plan.catalog_digest, plan.harness_digest):
                    raise ValueError("frozen attempt identity differs before accounting")
                repair_analysis.audit_accounting(
                    result, repair_analysis.trace_objects(path.parent / "provider.json")
                )
                row.known_tokens, row.total_tokens = result.known_tokens, result.total_tokens
                row.usage_accounting_validated = True
                evidence = repair_analysis.audit_attempt(
                    plan, attempt, path.parent, catalog, result
                )
                row.evidence.update(evidence)
                row.changed_source = evidence["changed_source"]
                if result.grade is not None:
                    row.evidence["raw_program_outcome"] = repair_analysis.program_outcome(
                        result.grade
                    )
                    row.observation = observations(result.grade, catalog.task(task).cases, observe)
            except (ValueError, KeyError, IndexError, OSError, UnicodeError) as failure:
                row.artifact_issues.append(
                    str(failure) if isinstance(failure, ValueError) else type(failure).__name__
                )
        issues.extend(f"{attempt.id}: {i}" for i in row.artifact_issues)
        rows.append(row)
    gates = admission_gates(rows)
    gates["source_artifact_integrity"]["passed"] = not issues
    gates["frozen_design"] = {"passed": frozen_design(plan, catalog)}
    return {
        "purpose": "V12 three-attempt Python correlated-query compiler screen",
        "population": summarize(rows),
        "observations": [r.record() for r in rows],
        "artifact_issues": issues,
        "gates": gates,
        "decision": "admit" if all(g["passed"] for g in gates.values()) else "do-not-admit",
        "screen_diagnosis": screen_diagnosis(rows)
        if not issues and gates["frozen_design"]["passed"]
        else "invalid_or_incomplete",
        "analysis_sha256": sha256(Path(__file__)),
        "shared_screen_source_sha256": FROZEN_SCREEN_SOURCE,
        "shared_observation_source_sha256": FROZEN_OBSERVATION_SOURCE,
        "shared_saved_evidence_audit_sha256": FROZEN_AUDIT_SOURCE,
        "shared_control_source_sha256": FROZEN_CONTROL_SOURCE,
        "behavior_checker_sha256": sha256(catalog.root / TASK / "evaluator/behavior.py"),
        "interpretation": (
            "Three predefined Python/Terra slots retained; this is a development screen, "
            "not a language comparison. Required and behavioral correctness concern complete "
            "portable-plan result bags across every provided database, with duplicate "
            "multiplicity and NULLs retained. Raw JSON byte identity/program outcomes are "
            "diagnostic. A calibrated witness requires a changed completed normally exited "
            "whole96-complete compiler, a genuine result disagreement and at least one correct "
            "independently prespecified nontrivial feature case in the same submission. "
            "Unsupported, malformed, missing, partial and unchanged sources cannot alone "
            "supply the witness. No candidate execution or regrading. Validated known tokens "
            "remain lower bounds; complete usage and subscription USD remain unknown when "
            "unsupported. A future language comparison must be separately frozen."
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
    print(
        json.dumps(
            {k: report[k] for k in ("decision", "screen_diagnosis", "population", "gates")},
            indent=2,
        )
    )
    return 0 if report["decision"] == "admit" else 1


if __name__ == "__main__":
    raise SystemExit(main())
