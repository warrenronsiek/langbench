# @feature reporting
# @spec docs/features/reporting.md
# @entrypoint analyze
# @boundary Catalog-bound checker and saved-audit diagnostics remain open JSON evidence.
"""Prospective V10 feature integration calibration for 36 Terra conversations."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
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

TASKS = frozenset({"planar-overlay", "trace-deoptimization", "uniform-controller"})
LANGUAGES = frozenset({"c", "javascript", "python", "rust"})
OPERATIONAL = frozenset(integration_analysis.OPERATIONAL)
FROZEN_CALCULATOR = "e582f8aff54faa980edecbfca896968701041d92e5593dcb51660db5c5142358"


@dataclass(frozen=True)
class FeatureObservation:
    success: bool = False
    raw_full_line_success: bool = False
    behavioral_success: bool = False
    strict_semantic_failure: bool = False
    complete_semantic_output: bool = False
    state_effect_mismatches: int = 0
    nontrivial_feature_successes: int = 0
    # Private observers may add domain-specific diagnostics after their flags are validated.
    case_observations: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class AttemptObservation:
    attempt_id: str
    model: str
    language: str
    task: str
    naming: str
    repetition: int
    recorded: bool = False
    graded: bool = False
    status: AttemptStatus | Literal["missing"] = "missing"
    changed_source: bool = False
    observation: FeatureObservation = field(default_factory=FeatureObservation)
    known_tokens: int | None = None
    total_tokens: int | None = None
    reported_known_tokens: int | None = None
    reported_total_tokens: int | None = None
    usage_accounting_validated: bool = False
    artifact_issues: list[str] = field(default_factory=list)
    # The pinned audit owns provider, tool, source and context diagnostic schemas.
    evidence: dict[str, Any] = field(default_factory=dict)

    @property
    def changed_state_effect_witness(self) -> bool:
        return (
            self.observation.strict_semantic_failure
            and self.observation.complete_semantic_output
            and self.changed_source
            and self.status == "completed"
        )

    @property
    def calibrated_witness(self) -> bool:
        return (
            self.recorded
            and self.graded
            and self.changed_state_effect_witness
            and self.observation.nontrivial_feature_successes > 0
            and not self.artifact_issues
        )

    def record(self) -> dict[str, Any]:
        value = asdict(self)
        del value["evidence"], value["observation"]
        return {
            **self.evidence,
            **value,
            **asdict(self.observation),
            "changed_state_effect_witness": self.changed_state_effect_witness,
            "calibrated_witness": self.calibrated_witness,
        }


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def observations(
    grade: Grade,
    cases: tuple[Case, ...],
    observe: Callable[[str, str, str | None], dict[str, Any]],
) -> FeatureObservation:
    """Keep V8's output semantics and validate the new prospective eligibility flag."""
    pending = iter(cases)

    def classify(stdin: str, expected: str, actual: str | None) -> dict[str, Any]:
        case = next(pending)
        value = observe(stdin, expected, actual)
        if not isinstance(value, dict) or type(value.get("nontrivial_feature_success")) is not bool:
            raise ValueError("checker nontrivial feature success must be a boolean")
        if value["nontrivial_feature_success"] and (
            case.kind != "feature" or value.get("behavioral_success") is not True
        ):
            raise ValueError("checker nontrivial feature success contradicts case evidence")
        return value

    value = integration_analysis.observations(grade, cases, classify)
    return FeatureObservation(
        **value,
        nontrivial_feature_successes=sum(
            case["nontrivial_feature_success"] for case in value["case_observations"]
        ),
    )


def admission_gates(rows: list[AttemptObservation]) -> dict[str, dict[str, bool]]:
    population = Counter((r.model, r.language, r.task, r.repetition) for r in rows)
    expected = {
        ("terra", language, task, repetition)
        for language in LANGUAGES
        for task in TASKS
        for repetition in range(3)
    }
    complete = (
        len(rows) == 36
        and len({r.attempt_id for r in rows}) == 36
        and set(population) == expected
        and set(population.values()) == {1}
        and all(r.recorded and r.graded for r in rows)
    )
    gates = {
        "complete_36_observations": {"passed": complete},
        "source_artifact_integrity": {"passed": not any(r.artifact_issues for r in rows)},
        "zero_terminal_operational_outcomes": {
            "passed": all(r.status not in OPERATIONAL for r in rows)
        },
    }
    for dimension, labels in (("language", LANGUAGES), ("task", TASKS)):
        groups = [[r for r in rows if getattr(r, dimension) == label] for label in labels]
        size = 9 if dimension == "language" else 12
        for attribute, metric in (("success", "exact"), ("behavioral_success", "behavioral")):
            gates[f"primary_{dimension}_{metric}_interior"] = {
                "passed": complete
                and all(
                    1 <= sum(getattr(r.observation, attribute) for r in group) < size
                    for group in groups
                )
            }
        gates[f"primary_{dimension}_calibrated_witness"] = {
            "passed": complete and all(any(r.calibrated_witness for r in group) for group in groups)
        }
    return gates


def group_summaries(rows: list[AttemptObservation]) -> dict[str, dict[str, dict[str, Any]]]:
    groups: dict[str, dict[str, list[AttemptObservation]]] = {
        dimension: defaultdict(list)
        for dimension in ("model_language", "model_task", "model_language_task")
    }
    for row in rows:
        groups["model_language"][f"{row.model}/{row.language}"].append(row)
        groups["model_task"][f"{row.model}/{row.task}"].append(row)
        groups["model_language_task"][f"{row.model}/{row.language}/{row.task}"].append(row)
    return {
        dimension: {
            key: {
                **summarize(group),
                **(
                    {
                        "small_population_ceiling_warning": any(
                            all(getattr(row.observation, metric) for row in group)
                            for metric in ("success", "behavioral_success")
                        )
                    }
                    if dimension == "model_language_task"
                    else {}
                ),
            }
            for key, group in sorted(values.items())
        }
        for dimension, values in groups.items()
    }


def summarize(rows: list[AttemptObservation]) -> dict[str, Any]:
    return {
        **repair_analysis.summarize([row.record() for row in rows]),
        "raw_full_line_successes": sum(row.observation.raw_full_line_success for row in rows),
        "strict_semantic_failure_attempts": sum(
            row.observation.strict_semantic_failure for row in rows
        ),
        "calibrated_witness_attempts": sum(row.calibrated_witness for row in rows),
        "nontrivial_feature_successes": sum(
            row.observation.nontrivial_feature_successes for row in rows
        ),
    }


def frozen_design(plan: Plan, catalog: Catalog) -> bool:
    actual = Counter((a.variant, a.model, a.repetition) for a in plan.attempts)
    expected = {
        (f"{task}/{language}/descriptive", "terra", repetition)
        for task in TASKS
        for language in LANGUAGES
        for repetition in range(3)
    }
    pins = {
        key: (m.provider, m.model, m.reasoning_effort, m.codex.version, m.codex.sha256)
        for key, m in plan.config.models.items()
        if m.codex is not None
    }
    budget = plan.config.budget
    return (
        set(actual) == expected
        and set(actual.values()) == {1}
        and plan.image == repair_analysis.IMAGE
        and plan.config.interaction == "agentic-shell"
        and plan.config.seed == 20261104
        and plan.config.repetitions == 3
        and plan.config.parallelism == 4
        and set(plan.config.models) == {"terra"}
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
            "terra": (
                "codex",
                "gpt-6.1-terra",
                "medium",
                "codex-cli 0.162.1",
                repair_analysis.CLI_SHA256,
            )
        }
        and all(
            len(catalog.task(task).cases) == 96
            and len(catalog.task(task).examples) == 8
            and Counter(c.kind for c in catalog.task(task).cases)
            == {"feature": 80, "regression": 16}
            for task in TASKS
        )
    )


def analyze(plan: Plan, directory: Path, catalog: Catalog) -> dict[str, Any]:
    for filename, expected in (
        ("integration_analysis.py", FROZEN_CALCULATOR),
        ("repair_analysis.py", integration_analysis.AUDIT_SOURCE_SHA256),
        ("control_analysis.py", integration_analysis.AUDIT_DEPENDENCY_SHA256),
    ):
        if sha256(Path(__file__).with_name(filename)) != expected:
            raise ValueError("shared observation or saved-evidence source drifted")
    # Never import a private checker before validating its complete catalog binding.
    validate_plan(plan, catalog)
    checkers = {task: integration_analysis.load_behavior(catalog, task) for task in TASKS}
    expected_ids = {attempt.id for attempt in plan.attempts}
    issues = [
        f"foreign result directory: {path.parent.name}"
        for path in directory.glob("*/result.json")
        if path.parent.name not in expected_ids
    ]
    if len(expected_ids) != len(plan.attempts):
        issues.append("duplicate planned attempt IDs")
    rows = []
    for attempt in plan.attempts:
        task, language, naming = attempt.variant.split("/")
        row = AttemptObservation(
            attempt_id=attempt.id,
            model=attempt.model,
            language=language,
            task=task,
            naming=naming,
            repetition=attempt.repetition,
        )
        path = directory / attempt.id / "result.json"
        if not path.is_file():
            row.artifact_issues.append("missing result")
        else:
            row.recorded = True
            try:
                result = AttemptResult.model_validate_json(path.read_bytes())
                row.status, row.graded = result.status, result.grade is not None
                row.reported_known_tokens = result.known_tokens
                row.reported_total_tokens = result.total_tokens
                row.evidence.update(error=result.error, result_sha256=sha256(path))
                if result.attempt != attempt or (
                    result.image,
                    result.catalog_digest,
                    result.harness_digest,
                ) != (plan.image, plan.catalog_digest, plan.harness_digest):
                    raise ValueError("frozen attempt identity differs before accounting")
                # Retain validated expenditure even when unrelated later source/Grade checks fail.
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
                    row.evidence["program_outcome"] = repair_analysis.program_outcome(result.grade)
                    row.observation = observations(
                        result.grade, catalog.task(task).cases, checkers[task]
                    )
            except (ValueError, KeyError, IndexError, OSError, UnicodeError) as failure:
                row.artifact_issues.append(
                    str(failure) if isinstance(failure, ValueError) else type(failure).__name__
                )
        issues.extend(f"{attempt.id}: {issue}" for issue in row.artifact_issues)
        rows.append(row)
    gates = admission_gates(rows)
    gates["source_artifact_integrity"]["passed"] = not issues
    gates["frozen_design"] = {"passed": frozen_design(plan, catalog)}
    return {
        "purpose": "V10 new-feature integration development calibration with 36 Terra attempts",
        "population": summarize(rows),
        **group_summaries(rows),
        "observations": [row.record() for row in rows],
        "artifact_issues": issues,
        "gates": gates,
        "decision": "admit" if all(gate["passed"] for gate in gates.values()) else "do-not-admit",
        "analysis_sha256": sha256(Path(__file__)),
        "shared_integration_analysis_sha256": FROZEN_CALCULATOR,
        "shared_saved_evidence_audit_sha256": integration_analysis.AUDIT_SOURCE_SHA256,
        "shared_control_observation_sha256": integration_analysis.AUDIT_DEPENDENCY_SHA256,
        "behavior_checkers": {
            task: sha256(catalog.root / task / "evaluator" / "behavior.py")
            for task in sorted(TASKS)
        },
        "interpretation": (
            "All 36 predefined Terra slots retained; no new Luna model comparison. "
            "Required exact and behavioral accuracy are unchanged by witness eligibility. "
            "A calibrated witness requires a strict complete normally exited changed completed "
            "submission and at least one independently predesignated nontrivial new-feature "
            "behavioral success in that same final submission. Old strict mismatches remain "
            "separate. Raw Grade byte identity is separate from valid alternative mesh/IR. "
            "All 12 three-attempt joint cells remain visible; perfect small cells are warnings, "
            "not statistical rankings. No candidate execution or regrading. "
            "Known tokens are validated lower bounds; subscription USD remains unknown."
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
