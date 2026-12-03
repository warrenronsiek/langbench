# @feature history
# @spec docs/features/history.md
# @entrypoint publish_attempt
# @entrypoint publish_verification
# @entrypoint register_plan
# @boundary Nexus record JSON is isolated here; callers supply typed observations and exact bytes.
"""Record caller-run evidence through Nexus's supported CLI, without executing evaluations twice."""

import hashlib
import io
import json
import subprocess
import zipfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, JsonValue

from langbench.catalog.models import Record, Task
from langbench.catalog.store import Catalog
from langbench.execution.grading import FixtureValidation
from langbench.experiments.plan import Plan, harness_evidence_files, validate_plan
from langbench.experiments.runner import AttemptResult
from langbench.providers.api import ModelConfig


class VerificationEvidence(Record):
    image: str
    fixtures: tuple[FixtureValidation, ...]
    runtime_output_bytes: int = Field(default=131072, ge=1, le=1048576)
    program_seconds: float = Field(default=10, gt=0, le=60)


class ReportedMetric(Record):
    name: str
    unit: str
    value: str | None
    definition: str


class Publication(Record):
    title: str
    occurred_at: str
    case_identity: str
    target_identity: str
    kind: Literal["fixture-verification", "model-attempt"]
    state: Literal["completed", "failed", "interrupted"] = "completed"
    model: ModelConfig | None
    metrics: tuple[ReportedMetric, ...]
    definition_artifacts: tuple[str, ...] = ()


class Reply(BaseModel):
    ok: bool


class PlanRegistration(Record):
    run_id: str
    evidence: str
    digest: str
    byte_size: int
    occurred_at: str


ATTEMPT_METRICS = (
    ReportedMetric(
        name="full-task-success",
        unit="boolean",
        value=None,
        definition=(
            "1 only when build, execution, protocol, and every evaluator case pass; "
            "0 for a graded failure; unavailable without a grade."
        ),
    ),
    ReportedMetric(
        name="total-reported-tokens",
        unit="tokens",
        value=None,
        definition=(
            "Inclusive input plus output tokens over all implementation turns; "
            "unavailable if any usage is unknown."
        ),
    ),
    ReportedMetric(
        name="implementation-cost",
        unit="USD",
        value=None,
        definition=(
            "Configured dated token-price estimate, including failed turns; "
            "unavailable without complete accounting and pricing."
        ),
    ),
    ReportedMetric(
        name="implementation-time",
        unit="seconds",
        value=None,
        definition=(
            "Caller-measured implementation duration, excluding subsequent grading and archival."
        ),
    ),
)


def _command(project: Path, arguments: list[str], stdin: str | None = None) -> str:
    try:
        result = subprocess.run(
            ["nexus", "eval", *arguments],
            input=stdin,
            text=True,
            capture_output=True,
            cwd=project,
            timeout=60,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as failure:
        raise RuntimeError(
            f"Nexus unavailable ({type(failure).__name__}); local evidence retained"
        ) from None
    if result.returncode != 0:
        raise RuntimeError(f"Nexus {arguments[0]} failed: {result.stderr.strip()}")
    if not Reply.model_validate_json(result.stdout).ok:
        raise RuntimeError("Nexus did not acknowledge the operation")
    return result.stdout


class _NexusBundle:
    """Upload one exact archive and publish its dependency-ordered bounded records."""

    def __init__(self, evidence: Path, title: str, occurred_at: str, project: Path) -> None:
        self.evidence = evidence
        self.title = title
        self.occurred_at = occurred_at
        self.project = project
        self.content = evidence.read_bytes()
        self.digest = hashlib.sha256(self.content).hexdigest()
        self.records: list[dict[str, JsonValue]] = []

    def add(self, role: str, body: dict[str, JsonValue]) -> str:
        identifier = "langbench-" + self.digest[:24] + "-" + role
        self.records.append(
            {
                "id": identifier,
                "title": f"{self.title}: {role}",
                "occurred_at": self.occurred_at,
                "body": body,
            }
        )
        return identifier

    def record(self) -> None:
        _command(self.project, ["upload", str(self.evidence.resolve())])
        for start in range(0, len(self.records), 64):
            _command(
                self.project,
                ["record", "-"],
                json.dumps({"format_version": 1, "records": self.records[start : start + 64]}),
            )


def _metric_definition(
    item: ReportedMetric, change: str, artifact: str, population: str
) -> dict[str, JsonValue]:
    return {
        "kind": "metric",
        "identity": "langbench/" + item.name,
        "change_id": change,
        "name": item.name,
        "description": item.definition,
        "unit": item.unit,
        "value_format": "decimal",
        "calculation": {
            "description": item.definition,
            "source_artifacts": [artifact],
            "population": population,
            "aggregation": "None.",
            "exclusions": "None.",
            "missing_data": "Unavailable; never fabricated as zero.",
        },
    }


def _publish(evidence: Path, publication: Publication, project: Path) -> str:
    bundle = _NexusBundle(evidence, publication.title, publication.occurred_at, project)
    add = bundle.add
    artifact = add(
        "evidence",
        {
            "kind": "artifact",
            "media_type": "application/zip" if evidence.suffix == ".zip" else "application/json",
            "byte_size": len(bundle.content),
            "digest": bundle.digest,
            "backings": [{"kind": "stored_blob", "digest": bundle.digest}],
        },
    )
    change = add(
        "motivation",
        {
            "kind": "change",
            "motivation": {
                "state": "recorded",
                "reason": "user_requirement",
                "provenance": "contemporaneous",
                "problem": (
                    "LangBench observations need durable, queryable evidence "
                    "outside local result directories."
                ),
                "expected_behavior": (
                    "Retain exact caller-run results and explicitly defined metrics in Nexus."
                ),
                "rationale": (
                    "Preserve evidence without changing tasks, "
                    "implementing models, or grading outcomes."
                ),
            },
            "evidence": [
                {"kind": "record", "id": identifier}
                for identifier in publication.definition_artifacts
            ],
        },
    )
    case = add(
        "case",
        {
            "kind": "case",
            "identity": publication.case_identity,
            "change_id": change,
            "expected_behavior": (
                (
                    "References satisfy all cases; starters preserve regressions "
                    "and miss at least one feature."
                )
                if publication.kind == "fixture-verification"
                else (
                    "The submitted source satisfies the public task contract "
                    "and preserves regression behavior."
                )
            ),
            "inputs": [artifact, *publication.definition_artifacts],
            "tags": ["langbench", publication.kind],
        },
    )
    suite = add(
        "suite",
        {
            "kind": "suite",
            "identity": "langbench/" + publication.kind,
            "change_id": change,
            "cases": [{"case_id": case, "grader_ids": [], "weight": 1.0, "split": "development"}],
            "aggregation": "Single caller-reported observation; no cross-task aggregation.",
        },
    )
    model_assignment: dict[str, JsonValue] = {
        "assignment": "unspecified",
        "reason": "No implementing model: deterministic fixture verification.",
    }
    if publication.model is not None:
        model = add(
            "model",
            {
                "kind": "model",
                "identity": publication.model.provider + "/" + publication.model.model,
                "change_id": change,
                "label": publication.model.model,
                "provider": publication.model.provider,
                "requested_model": publication.model.model,
                "parameters": [
                    {"name": "configuration", "value": publication.model.model_dump_json()}
                ],
            },
        )
        model_assignment = {"assignment": "fixed", "model_id": model}
    target = add(
        "target",
        {
            "kind": "target",
            "identity": publication.target_identity,
            "agent": "LangBench",
            "change_id": change,
            "components": [{"id": "runner", "role": publication.kind, "model": model_assignment}],
            "artifacts": [artifact, *publication.definition_artifacts],
        },
    )
    run = add(
        "run",
        {
            "kind": "run",
            "target_id": target,
            "suite_id": suite,
            "runner": "langbench",
            "runner_version": "0.1.0",
            "state": publication.state,
            "selected_cases": [case],
            "selection_rule": "One exact local evidence artifact; no retries or exclusions.",
            "capture": [
                {
                    "dimension": "evidence",
                    "state": "partial",
                    "producer": "langbench",
                    "reason": (
                        "Stored result bytes are exact. Runtime image bytes are not uploaded. "
                        "The artifact preserves missing accounting; "
                        "no model run is inferred from fixture checks."
                    ),
                }
            ],
        },
    )
    for index, item in enumerate(publication.metrics):
        metric = add(
            f"metric-{index}",
            _metric_definition(item, change, artifact, "This single recorded observation."),
        )
        value: dict[str, JsonValue] = (
            {"storage": "inline", "text": item.value}
            if item.value is not None
            else {"storage": "unavailable", "reason": "Caller could not establish this value."}
        )
        add(
            f"measurement-{index}",
            {
                "kind": "measurement",
                "metric_id": metric,
                "subject": {"scope": "run", "id": run},
                "value": value,
                "explanation": item.definition,
                "evidence": [artifact],
                "inputs": [run],
            },
        )
    bundle.record()
    return run


def publish_verification(evidence: Path, project: Path) -> str:
    report = VerificationEvidence.model_validate_json(evidence.read_text())
    publication = Publication(
        title="LangBench fixture verification",
        kind="fixture-verification",
        model=None,
        occurred_at=datetime.fromtimestamp(evidence.stat().st_mtime, UTC).isoformat(),
        case_identity="langbench/fixture-invariants",
        target_identity="langbench/fixture-checker",
        metrics=(
            ReportedMetric(
                name="validated-variants",
                unit="variants",
                value=str(sum(row.valid for row in report.fixtures)),
                definition=(
                    "Number of variants whose gold passes and starter preserves "
                    "regressions while missing feature behavior."
                ),
            ),
            ReportedMetric(
                name="checked-variants",
                unit="variants",
                value=str(len(report.fixtures)),
                definition="Number of variants included in this fixture-verification artifact.",
            ),
        ),
    )
    return _publish(evidence, publication, project)


def _archive_evidence(
    plan: Plan, catalog: Catalog, directory: Path, files: dict[str, bytes]
) -> Path:
    files["plan.json"] = plan.model_dump_json(indent=2).encode()
    files.update(harness_evidence_files())
    for path in sorted(catalog.root.rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            files["tasks/" + str(path.relative_to(catalog.root))] = path.read_bytes()
    packed = io.BytesIO()
    with zipfile.ZipFile(packed, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for filename, contents in sorted(files.items()):
            archive.writestr(zipfile.ZipInfo(filename, (1980, 1, 1, 0, 0, 0)), contents)
    directory.mkdir(parents=True, exist_ok=True)
    evidence = directory / "nexus-evidence.zip"
    evidence.write_bytes(packed.getvalue())
    return evidence


def _case_behavior(task: Task, catalog: Catalog) -> str:
    relative = task.id + "/contract.md"
    contract = (catalog.root / relative).read_bytes()
    if len(contract) <= 16384:
        return contract.decode()
    return (
        f"The complete normative public contract is retained in the linked evidence "
        f"archive at tasks/{relative}; {len(contract)} UTF-8 bytes, SHA-256 "
        f"{hashlib.sha256(contract).hexdigest()}. All obligations in that exact "
        "contract apply; this archive reference does not abridge the definition."
    )


def _case_assertions(task: Task, catalog: Catalog) -> list[JsonValue]:
    assertions: list[JsonValue] = [
        {"name": case.id, "expected_behavior": case.model_dump_json()} for case in task.cases
    ]
    if len(json.dumps(assertions).encode()) <= 32768:
        return assertions
    relative = task.id + "/task.json"
    return [
        {
            "name": "archived-evaluator-cases",
            "expected_behavior": (
                f"All {len(task.cases)} exact assertions are retained in the linked evidence "
                f"archive at tasks/{relative}; task.json SHA-256 "
                f"{hashlib.sha256((catalog.root / relative).read_bytes()).hexdigest()}. "
                "The cases field defines evaluator inputs and complete expected outputs; "
                "the separate examples field is public feedback only."
            ),
        }
    ]


def register_plan(
    plan: Plan,
    catalog: Catalog,
    project: Path,
    evidence_directory: Path,
    occurred_at: str,
) -> str:
    """Register exact experimental definitions before any implementing-model execution."""
    validate_plan(plan, catalog)
    evidence = _archive_evidence(
        plan,
        catalog,
        evidence_directory,
        {"registration.json": json.dumps({"occurred_at": occurred_at}, sort_keys=True).encode()},
    )
    bundle = _NexusBundle(
        evidence, f"LangBench frozen matrix {plan.config.name}", occurred_at, project
    )
    add = bundle.add
    artifact = add(
        "evidence",
        {
            "kind": "artifact",
            "media_type": "application/zip",
            "byte_size": len(bundle.content),
            "digest": bundle.digest,
            "backings": [{"kind": "stored_blob", "digest": bundle.digest}],
        },
    )
    change = add(
        "motivation",
        {
            "kind": "change",
            "motivation": {
                "state": "recorded",
                "reason": "user_requirement",
                "provenance": "contemporaneous",
                "problem": (
                    "Language, naming, and code-environment comparisons need frozen tasks, "
                    "grading definitions, model settings, and evidence before execution."
                ),
                "expected_behavior": (
                    "Preserve the exact matrix and neutral correctness/expenditure definitions "
                    "without claiming any implementing-model outcome."
                ),
                "rationale": (
                    "Separate pre-run measurement design from later observations and retain "
                    "the same contracts across matched variants."
                ),
            },
            "evidence": [{"kind": "record", "id": artifact}],
        },
    )
    grader = add(
        "grader",
        {
            "kind": "grader",
            "identity": "langbench/executable-grader",
            "change_id": change,
            "grading": {"method": "code", "artifact_id": artifact},
            "metric": {
                "name": "full-task-success",
                "unit": "boolean",
                "direction": "none",
                "minimum": 0,
                "maximum": 1,
                "threshold": None,
            },
        },
    )
    selected_tasks = sorted({catalog.variant(attempt.variant).task for attempt in plan.attempts})
    cases: list[str] = []
    for task_id in selected_tasks:
        task = catalog.task(task_id)
        cases.append(
            add(
                "case-" + task_id,
                {
                    "kind": "case",
                    "identity": "langbench/" + task_id,
                    "change_id": change,
                    "inputs": [artifact],
                    "expected_behavior": _case_behavior(task, catalog),
                    "assertions": _case_assertions(task, catalog),
                    "tags": ["langbench", "frozen-matrix", "synthetic", "evaluator-only"],
                },
            )
        )
    suite = add(
        "suite",
        {
            "kind": "suite",
            "identity": "langbench/" + plan.config.name,
            "change_id": change,
            "cases": [
                {
                    "case_id": case,
                    "grader_ids": [grader],
                    "weight": 1.0,
                    "split": "development",
                }
                for case in cases
            ],
            "aggregation": (
                "Full task success requires every regression and feature assertion. "
                "Compare matched task-family cells; repetitions are not independent tasks."
            ),
            "sampling": (
                f"{len(plan.attempts)} scheduled attempts; seeded order {plan.config.seed}; "
                f"{plan.config.repetitions} independent conversations per selected variant/model."
            ),
        },
    )
    components: list[JsonValue] = []
    for label, model_config in sorted(plan.config.models.items()):
        model = add(
            "model-" + label,
            {
                "kind": "model",
                "identity": model_config.provider + "/" + model_config.model,
                "change_id": change,
                "label": label,
                "provider": model_config.provider,
                "requested_model": model_config.model,
                "parameters": [{"name": "configuration", "value": model_config.model_dump_json()}],
            },
        )
        components.append(
            {
                "id": label,
                "role": "independent implementing instrument; not a jointly executed agent team",
                "model": {"assignment": "fixed", "model_id": model},
                "artifacts": [artifact],
            }
        )
    target = add(
        "target",
        {
            "kind": "target",
            "identity": "langbench/" + plan.config.name + "/configured-instruments",
            "agent": "LangBench",
            "change_id": change,
            "components": components,
            "artifacts": [artifact],
        },
    )
    for index, item in enumerate(ATTEMPT_METRICS):
        add(
            f"metric-{index}",
            _metric_definition(
                item, change, artifact, "Each future recorded implementing attempt in this matrix."
            ),
        )
    run = add(
        "run",
        {
            "kind": "run",
            "target_id": target,
            "suite_id": suite,
            "runner": "langbench",
            "runner_version": "0.1.0",
            "state": "planned",
            "selected_cases": [case for case in cases],
            "selection_rule": (
                "Exact variants, model configurations, repetition indices, and execution order "
                "are fixed by the archived plan.json; no model has been called by registration."
            ),
            "capture": [
                {
                    "dimension": "pre-run-definition",
                    "state": "exact",
                    "producer": "langbench",
                    "reason": "Uploaded plan, catalog, and harness bytes precede execution.",
                },
                {
                    "dimension": "execution",
                    "state": "unavailable",
                    "producer": "langbench",
                    "reason": (
                        "A planned run has no observations, calls, served-model claim, or usage. "
                        "The archive identifies the runtime image but does not upload its bytes."
                    ),
                },
            ],
        },
    )
    bundle.record()
    receipt = PlanRegistration(
        run_id=run,
        evidence=evidence.name,
        digest=bundle.digest,
        byte_size=len(bundle.content),
        occurred_at=occurred_at,
    )
    (evidence_directory / "nexus-plan.json").write_text(receipt.model_dump_json(indent=2) + "\n")
    return run


def _checked_attempt(plan: Plan, directory: Path, catalog: Catalog) -> AttemptResult:
    validate_plan(plan, catalog)
    result = AttemptResult.model_validate_json((directory / "result.json").read_text())
    if (
        result.attempt not in plan.attempts
        or result.catalog_digest != plan.catalog_digest
        or result.harness_digest != plan.harness_digest
        or result.image != plan.image
    ):
        raise ValueError("attempt does not belong to this frozen plan")
    return result


def _attempt_files(directory: Path) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    for filename in (
        "result.json",
        "submission.txt",
        "provider.json",
        "tools.json",
        "turns.json",
        "prompt.txt",
        "compilation-checks.json",
        "restoration.json",
    ):
        path = directory / filename
        if path.is_file():
            files["attempt/" + filename] = path.read_bytes()
    for revision in sorted((directory / "revisions").glob("*")):
        if not revision.is_dir() or not revision.name.isdecimal():
            continue
        for name in (
            "prompt.txt",
            "source.txt",
            "source.sha256",
            "public-grade.json",
            "edits.json",
        ):
            path = revision / name
            if path.is_file():
                files[f"attempt/revisions/{revision.name}/{name}"] = path.read_bytes()
    for check in sorted((directory / "compilation").glob("*")):
        if not check.is_dir() or not check.name.isdecimal():
            continue
        for name in ("source.txt", "build.json"):
            path = check / name
            if path.is_file():
                files[f"attempt/compilation/{check.name}/{name}"] = path.read_bytes()
    return files


def _attempt_publication(
    plan: Plan, result: AttemptResult, definitions: tuple[str, ...] = ()
) -> Publication:
    task, language, naming = result.attempt.variant.split("/")
    return Publication(
        title=f"LangBench {task}: {language}/{naming}",
        kind="model-attempt",
        state=(
            "completed"
            if result.status == "completed"
            else "interrupted"
            if result.status == "budget_exhausted"
            else "failed"
        ),
        occurred_at=result.started_at,
        case_identity="langbench/" + task,
        target_identity=f"langbench/{language}/{naming}/{result.attempt.model}",
        model=plan.config.models[result.attempt.model],
        definition_artifacts=definitions,
        metrics=tuple(
            item.model_copy(update={"value": value})
            for item, value in zip(
                ATTEMPT_METRICS,
                (
                    str(int(result.grade.success)) if result.grade else None,
                    str(result.total_tokens) if result.total_tokens is not None else None,
                    str(result.cost_usd) if result.cost_usd is not None else None,
                    str(result.implementation_seconds),
                ),
                strict=True,
            )
        ),
    )


def publish_attempt(plan: Plan, directory: Path, catalog: Catalog, project: Path) -> str:
    result = _checked_attempt(plan, directory, catalog)
    evidence = _archive_evidence(plan, catalog, directory, _attempt_files(directory))
    return _publish(evidence, _attempt_publication(plan, result), project)
