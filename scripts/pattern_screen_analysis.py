# @feature reporting
# @spec docs/features/reporting.md
# @entrypoint analyze
# @boundary Private checker observations and pinned audit diagnostics remain open JSON evidence.
"""Prospective three-attempt Python contextual-pattern unification screen."""

import argparse
import hashlib
import json
from collections import Counter
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Literal

from langbench.catalog.models import Case
from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade
from langbench.experiments.plan import Plan, validate_plan
from langbench.experiments.runner import AttemptResult, AttemptStatus
from scripts import integration_analysis, repair_analysis

TASK = "contextual-pattern"
VARIANT = TASK + "/python/descriptive"
FROZEN_OBSERVATION_SOURCE = "e582f8aff54faa980edecbfca896968701041d92e5593dcb51660db5c5142358"
FROZEN_AUDIT_SOURCE = "8843368a69f496843dfd00ecb7b2027ebc07a2656a3a9c1c3aa823cbfa495043"
FROZEN_CONTROL_SOURCE = "1b97149a6e8b68ec01f0a784224efc332bab62dc3aa34bda8aec45d7759e2fe2"
OPERATIONAL = frozenset(integration_analysis.OPERATIONAL)


@dataclass(frozen=True)
class SemanticObservation:
    success: bool = False
    raw_full_line_success: bool = False
    behavioral_success: bool = False
    strict_semantic_failure: bool = False
    complete_semantic_output: bool = False
    semantic_disagreements: int = 0
    nontrivial_feature_successes: int = 0
    case_observations: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class ScreenAttempt:
    attempt_id: str
    repetition: int
    task: str = TASK
    language: str = "python"
    naming: str = "descriptive"
    model: str = "terra"
    recorded: bool = False
    graded: bool = False
    status: AttemptStatus | Literal["missing"] = "missing"
    changed_source: bool = False
    observation: SemanticObservation = field(default_factory=SemanticObservation)
    known_tokens: int | None = None
    total_tokens: int | None = None
    usage_accounting_validated: bool = False
    artifact_issues: list[str] = field(default_factory=list)
    # Open saved-provider/source/tool diagnostics belong to the pinned audit boundary.
    evidence: dict[str, Any] = field(default_factory=dict)

    @property
    def calibrated_witness(self) -> bool:
        return (
            self.recorded
            and self.graded
            and not self.artifact_issues
            and self.status == "completed"
            and self.changed_source
            and self.observation.complete_semantic_output
            and self.observation.strict_semantic_failure
            and self.observation.nontrivial_feature_successes > 0
        )

    def record(self) -> dict[str, Any]:
        value = asdict(self)
        del value["evidence"], value["observation"]
        return {
            **self.evidence,
            **value,
            **asdict(self.observation),
            "calibrated_witness": self.calibrated_witness,
        }


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def positive_result(text: str | None) -> bool:
    try:
        return text is not None and int(text.split()[0]) == 1
    except (ValueError, IndexError):
        return False


def observations(
    grade: Grade,
    cases: tuple[Case, ...],
    observe: Callable[[str, str, str | None], dict[str, Any]],
) -> SemanticObservation:
    """Preserve the pinned semantic/completeness mechanism and reject false positive flags."""
    pending = iter(cases)

    def classify(stdin: str, expected: str, actual: str | None) -> dict[str, Any]:
        case = next(pending)
        value = observe(stdin, expected, actual)
        if not isinstance(value, dict) or type(value.get("nontrivial_feature_success")) is not bool:
            raise ValueError("checker nontrivial positive success must be a boolean")
        if value["nontrivial_feature_success"] and (
            case.kind != "feature"
            or value.get("behavioral_success") is not True
            or not positive_result(expected)
            or not positive_result(actual)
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


def summarize(rows: list[ScreenAttempt]) -> dict[str, Any]:
    value = repair_analysis.summarize(
        [
            {
                **row.record(),
                "program_outcome": row.evidence.get("raw_program_outcome", "unavailable"),
            }
            for row in rows
        ]
    )
    del value["changed_state_effect_mismatch_attempts"], value["state_effect_mismatch_attempts"]
    value["raw_program_outcomes"] = value.pop("program_outcomes")
    return {
        **value,
        "raw_full_line_successes": sum(r.observation.raw_full_line_success for r in rows),
        "semantic_error_attempts": sum(r.observation.semantic_disagreements > 0 for r in rows),
        "strict_semantic_failure_attempts": sum(
            r.observation.strict_semantic_failure for r in rows
        ),
        "calibrated_witness_attempts": sum(r.calibrated_witness for r in rows),
        "nontrivial_positive_successes": sum(
            r.observation.nontrivial_feature_successes for r in rows
        ),
    }


def frozen_design(plan: Plan, catalog: Catalog) -> bool:
    population = Counter((a.variant, a.model, a.repetition) for a in plan.attempts)
    pins = {
        key: (m.provider, m.model, m.reasoning_effort, m.codex.version, m.codex.sha256)
        for key, m in plan.config.models.items()
        if m.codex is not None
    }
    b = plan.config.budget
    return (
        set(population) == {(VARIANT, "terra", i) for i in range(3)}
        and set(population.values()) == {1}
        and plan.image == repair_analysis.IMAGE
        and plan.config.interaction == "agentic-shell"
        and plan.config.seed == 20261106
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
        and len(catalog.task(TASK).cases) == 80
        and all(c.kind == "feature" for c in catalog.task(TASK).cases)
        and len(catalog.task(TASK).examples) == 8
        and all(c.kind == "feature" for c in catalog.task(TASK).examples)
    )


def analyze(plan: Plan, directory: Path, catalog: Catalog) -> dict[str, Any]:
    for name, expected in (
        ("integration_analysis.py", FROZEN_OBSERVATION_SOURCE),
        ("repair_analysis.py", FROZEN_AUDIT_SOURCE),
        ("control_analysis.py", FROZEN_CONTROL_SOURCE),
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
        "purpose": "V11 three-attempt Python contextual-pattern unification screen",
        "population": summarize(rows),
        "observations": [r.record() for r in rows],
        "artifact_issues": issues,
        "gates": gates,
        "decision": "admit" if all(g["passed"] for g in gates.values()) else "do-not-admit",
        "screen_diagnosis": screen_diagnosis(rows)
        if not issues and gates["frozen_design"]["passed"]
        else "invalid_or_incomplete",
        "analysis_sha256": sha256(Path(__file__)),
        "shared_observation_source_sha256": FROZEN_OBSERVATION_SOURCE,
        "shared_saved_evidence_audit_sha256": FROZEN_AUDIT_SOURCE,
        "shared_control_source_sha256": FROZEN_CONTROL_SOURCE,
        "behavior_checker_sha256": sha256(catalog.root / TASK / "evaluator/behavior.py"),
        "interpretation": (
            "Three predefined Python/Terra slots retained; this is a development screen, "
            "not a language comparison. Any principal substitution may satisfy required "
            "and behavioral correctness; raw byte identity/program outcomes are diagnostic. "
            "Strict errors concern existence, soundness or principality, not naming/format. "
            "A calibrated witness requires a completed changed normally exited whole80-complete "
            "program, a genuine semantic error and at least one correct independently "
            "prespecified nontrivial positive case in the same final submission. FAIL-only, "
            "unsupported, unknown, malformed, partial and unchanged sources cannot alone "
            "supply the witness. No candidate execution or regrading. Validated known tokens "
            "remain lower bounds; complete usage and subscription USD remain unknown when "
            "unsupported. A future four-language12-attempt cohort must be separately frozen."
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
