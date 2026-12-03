# @feature reporting
# @spec docs/features/reporting.md
# @entrypoint project
# @boundary Projection audits saved sources, oracle flags, usage, and paired populations only.
"""Project the new 6,000 observations without model calls, execution, or regrading."""

import argparse
import hashlib
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path
from typing import Literal

from pydantic import TypeAdapter

from langbench.catalog.models import ProblemDomain, Record, Representation, SpecimenLanguage
from langbench.catalog.store import Catalog
from langbench.cli import _save_new
from langbench.execution.sandbox import CommandResult
from langbench.experiments.plan import Attempt, Plan, validate_plan
from langbench.experiments.restoration import CompilationCheck, PendingAttempt
from langbench.experiments.runner import AttemptResult
from scripts.continuation_analysis import SavedSnapshot
from scripts.domain_analysis import Accounting, accounting, audit_grade, require
from scripts.haiku_analysis import CliAccounting
from scripts.haiku_analysis import observe as observe_cli
from scripts.source_control_matrix import Population, Transport, configurations
from scripts.source_control_run import Arm, Closure, Study

Feedback = Literal["raw", "checked"]
Axis = Literal["feedback", "source"]


class Coordinates(Record):
    id: str
    arm: str
    population: Population
    transport: Transport
    feedback: Feedback
    model: str
    task: str
    domain: ProblemDomain
    language: SpecimenLanguage
    representation: Representation
    repetition: int


class Observation(Coordinates):
    recorded: bool
    graded: bool
    status: str
    source_correct: bool | None
    program_outcome: str
    result_sha256: str | None = None
    source_sha256: str | None = None
    compilation_checks: int = 0
    failed_compilation_checks: int = 0
    final_source_compiled: bool | None = None
    implementation_seconds: float | None = None
    infrastructure_seconds: float | None = None
    api_accounting: Accounting | None = None
    cli_accounting: CliAccounting | None = None


class Statistics(Record):
    scheduled: int
    recorded: int
    graded: int
    pending: int
    source_correct: int
    normal_completed: int
    normal_correct: int
    statuses: dict[str, int]
    program_outcomes: dict[str, int]
    compilation_checks: int
    failed_compilation_checks: int
    api_requests: int
    api_known_tokens_lower_bound: int
    api_reported_charge_subtotal: Decimal
    api_unavailable_token_requests: int
    api_unavailable_request_charges: int
    api_unavailable_trace_rows: int
    cli_requests: int
    cli_known_tokens: int
    cli_estimated_usd_subtotal: Decimal
    cli_unavailable_usage_requests: int
    cli_unavailable_estimate_requests: int
    cli_unavailable_trace_rows: int
    cli_billed_usd: None = None
    implementation_seconds_subtotal: float
    infrastructure_seconds_subtotal: float


class Contrast(Record):
    axis: Axis
    left: str
    right: str
    scheduled_pairs: int
    both_graded: int
    unavailable_pairs: int
    left_correct: int
    right_correct: int
    both_success: int
    left_only_success: int
    right_only_success: int
    neither_success: int
    pairs: tuple[tuple[str, str], ...]


class Group(Record):
    dimensions: dict[str, str]
    statistics: Statistics


class Report(Record):
    snapshot_mode: Literal["partial", "final"]
    totals: Statistics
    arms: dict[str, Statistics]
    groups: tuple[Group, ...]
    contrasts: tuple[Contrast, ...]
    interpretation: str
    model_program_and_nexus_calls: Literal[0] = 0


def summarize(rows: list[Observation]) -> Statistics:
    api = [r.api_accounting for r in rows if r.api_accounting is not None]
    cli = [r.cli_accounting for r in rows if r.cli_accounting is not None]
    return Statistics(
        scheduled=len(rows),
        recorded=sum(r.recorded for r in rows),
        graded=sum(r.graded for r in rows),
        pending=sum(not r.recorded for r in rows),
        source_correct=sum(r.source_correct is True for r in rows),
        normal_completed=sum(r.status == "completed" for r in rows),
        normal_correct=sum(r.status == "completed" and r.source_correct is True for r in rows),
        statuses=dict(Counter(r.status for r in rows)),
        program_outcomes=dict(Counter(r.program_outcome for r in rows)),
        compilation_checks=sum(r.compilation_checks for r in rows),
        failed_compilation_checks=sum(r.failed_compilation_checks for r in rows),
        api_requests=sum(a.requests for a in api),
        api_known_tokens_lower_bound=sum(a.known_tokens_lower_bound for a in api),
        api_reported_charge_subtotal=sum((a.reported_charge_subtotal for a in api), Decimal(0)),
        api_unavailable_token_requests=sum(a.unavailable_token_requests for a in api),
        api_unavailable_request_charges=sum(a.unavailable_request_charges for a in api),
        api_unavailable_trace_rows=sum(not a.trace_available for a in api),
        cli_requests=sum(a.requests for a in cli),
        cli_known_tokens=sum(a.known_tokens for a in cli),
        cli_estimated_usd_subtotal=sum(
            (a.cli_estimated_usd or Decimal(0) for a in cli), Decimal(0)
        ),
        cli_unavailable_usage_requests=sum(a.unavailable_usage_requests for a in cli),
        cli_unavailable_estimate_requests=sum(a.unavailable_estimate_requests for a in cli),
        cli_unavailable_trace_rows=sum(not a.trace_available for a in cli),
        implementation_seconds_subtotal=sum(r.implementation_seconds or 0 for r in rows),
        infrastructure_seconds_subtotal=sum(r.infrastructure_seconds or 0 for r in rows),
    )


def paired(rows: list[Observation], axis: Axis, left: str, right: str) -> Contrast:
    eligible = [r for r in rows if axis == "feedback" or r.domain == ProblemDomain.CS]

    def value(row: Observation) -> str:
        return row.feedback if axis == "feedback" else row.representation

    def key(row: Observation) -> tuple[str | int, ...]:
        return (
            row.model,
            row.task,
            row.language,
            row.repetition,
            row.representation if axis == "feedback" else row.feedback,
        )

    left_rows = {key(r): r for r in eligible if value(r) == left}
    right_rows = {key(r): r for r in eligible if value(r) == right}
    require(len(left_rows) == sum(value(r) == left for r in eligible), "Duplicate left pair")
    require(len(right_rows) == sum(value(r) == right for r in eligible), "Duplicate right pair")
    require(left_rows.keys() == right_rows.keys(), "Pair populations differ")
    pairs = [(row, right_rows[k]) for k, row in sorted(left_rows.items())]
    graded = [(a, b) for a, b in pairs if a.graded and b.graded]
    counts = Counter((a.source_correct, b.source_correct) for a, b in graded)
    return Contrast(
        axis=axis,
        left=left,
        right=right,
        scheduled_pairs=len(pairs),
        both_graded=len(graded),
        unavailable_pairs=len(pairs) - len(graded),
        left_correct=sum(a.source_correct is True for a, _ in pairs),
        right_correct=sum(b.source_correct is True for _, b in pairs),
        both_success=counts[True, True],
        left_only_success=counts[True, False],
        right_only_success=counts[False, True],
        neither_success=counts[False, False],
        pairs=tuple((a.id, b.id) for a, b in pairs),
    )


def observe(
    spec: Arm, plan: Plan, attempt: Attempt, catalog: Catalog, inputs: SavedSnapshot
) -> Observation:
    feedback: Feedback = "checked" if plan.config.completion == "compile-gated" else "raw"
    variant = catalog.variant(attempt.variant)
    task = catalog.task(variant.task)
    require(task.domain is not None and variant.representation is not None, "Missing factors")
    assert task.domain is not None and variant.representation is not None
    common = Coordinates(
        id=attempt.id,
        arm=spec.label,
        population=spec.population,
        transport=spec.transport,
        feedback=feedback,
        model=attempt.model,
        task=task.id,
        domain=task.domain,
        language=variant.language,
        representation=variant.representation,
        repetition=attempt.repetition,
    ).model_dump()
    directory = spec.output / "attempts" / attempt.id
    if spec.transport == "haiku":
        native = observe_cli(feedback, plan, attempt, spec.output / "attempts", catalog, inputs)
        return Observation(
            **common,
            **native.model_dump(
                include={
                    "recorded",
                    "graded",
                    "status",
                    "source_correct",
                    "program_outcome",
                    "result_sha256",
                    "source_sha256",
                    "compilation_checks",
                    "failed_compilation_checks",
                    "final_source_compiled",
                    "implementation_seconds",
                    "infrastructure_seconds",
                }
            ),
            cli_accounting=native.accounting,
        )
    charges = accounting(
        directory / "provider.json", plan.config.models[attempt.model].model, inputs
    )
    result_path, pending_path = directory / "result.json", directory / "pending-state.json"
    require(not (result_path.exists() and pending_path.exists()), "Result overlaps pending state")
    result = (
        AttemptResult.model_validate_json(inputs.read(result_path))
        if result_path.exists()
        else None
    )
    pending = (
        PendingAttempt.model_validate_json(inputs.read(pending_path))
        if pending_path.exists()
        else None
    )
    saved = result or pending
    if saved is not None:
        require(
            (saved.attempt, saved.image, saved.catalog_digest, saved.harness_digest)
            == (attempt, plan.image, plan.catalog_digest, plan.harness_digest),
            "Frozen result binding differs",
        )
    source_hash = None
    if result is not None and result.source_digest is not None:
        source_hash = hashlib.sha256(inputs.read(directory / "submission.txt")).hexdigest()
        require(source_hash == result.source_digest, "Submitted source digest differs")
    require(
        result is None or result.grade is None or source_hash is not None, "Unbound source grade"
    )
    require(result is None or charges.trace_available, "Recorded attempt lacks provider trace")
    checks = saved.compilation_checks if saved is not None else ()
    require(feedback == "checked" or not checks, "Raw attempt received automatic compiler feedback")
    if checks:
        require(
            TypeAdapter(tuple[CompilationCheck, ...]).validate_json(
                inputs.read(directory / "compilation-checks.json")
            )
            == checks,
            "Compiler transcript differs",
        )
        for index, check in enumerate(checks, 1):
            folder = directory / "compilation" / str(index)
            require(
                hashlib.sha256(inputs.read(folder / "source.txt")).hexdigest()
                == check.source_sha256
                and CommandResult.model_validate_json(inputs.read(folder / "build.json"))
                == check.build,
                "Compilation source/build binding differs",
            )
    compiled = bool(
        checks
        and checks[-1].source_sha256 == source_hash
        and checks[-1].build.status == "exited"
        and checks[-1].build.exit_code == 0
    )
    require(
        not (feedback == "checked" and result is not None and result.status == "completed")
        or compiled,
        "Checked completion lacks passing final-source build",
    )
    outcome = audit_grade(result, catalog, attempt) if result else "ungraded"
    return Observation(
        **common,
        recorded=result is not None,
        graded=result is not None and result.grade is not None,
        status=result.status
        if result
        else "provider-blocked"
        if pending
        else "pending-active"
        if directory.exists()
        else "pending",
        source_correct=result.grade.success if result and result.grade else None,
        program_outcome=outcome,
        result_sha256=hashlib.sha256(inputs.read(result_path)).hexdigest() if result else None,
        source_sha256=source_hash,
        compilation_checks=len(checks),
        failed_compilation_checks=sum(
            c.build.status != "exited" or c.build.exit_code != 0 for c in checks
        ),
        final_source_compiled=compiled if checks else None,
        implementation_seconds=saved.implementation_seconds if saved else None,
        infrastructure_seconds=saved.infrastructure_seconds if saved else None,
        api_accounting=charges,
    )


def project(
    study_path: Path, root: Path, output: Path, mode: Literal["partial", "final"]
) -> Report:
    inputs = SavedSnapshot()
    study = Study.model_validate_json(inputs.read(study_path))
    catalog = Catalog(study.catalog)
    for path in sorted(catalog.root.rglob("*")):
        if path.is_file():
            inputs.read(path)
    expected = {arm.label: arm for arm in configurations(catalog)}
    require({arm.label for arm in study.arms} == expected.keys(), "Study arm population differs")
    rows: list[Observation] = []
    for arm in study.arms:
        plan = Plan.model_validate_json(inputs.read(arm.plan))
        validate_plan(plan, catalog)
        require(
            plan.config == expected[arm.label].config, "Instrument differs from scheduled matrix"
        )
        rows.extend(observe(arm, plan, a, catalog, inputs) for a in plan.attempts)
    require(
        len(rows) == len({r.id for r in rows}) == 6000, "Expected 6000 distinct scheduled slots"
    )
    if mode == "final":
        closed = Closure.model_validate_json(inputs.read(root / "DRIVER-CLOSED.json"))
        require(
            closed.complete and closed.scheduled == closed.archived == closed.recorded == 6000,
            "Final projection requires 6000 closed, archived observations",
        )
        require(all(r.recorded for r in rows), "Final projection has pending observations")
    groups: list[Group] = []
    for factors in (
        ("model",),
        ("population", "feedback"),
        ("model", "domain", "language", "representation", "feedback"),
        ("task", "model", "language", "representation", "feedback"),
    ):
        populations: dict[tuple[str, ...], list[Observation]] = {}
        for row in rows:
            populations.setdefault(
                tuple(str(getattr(row, factor)) for factor in factors), []
            ).append(row)
        groups.extend(
            Group(dimensions=dict(zip(factors, key, strict=True)), statistics=summarize(group))
            for key, group in sorted(populations.items())
        )
    report = Report(
        snapshot_mode=mode,
        totals=summarize(rows),
        arms={arm.label: summarize([r for r in rows if r.arm == arm.label]) for arm in study.arms},
        groups=tuple(groups),
        contrasts=(
            paired(rows, "feedback", "raw", "checked"),
            paired(rows, "source", "plain", "no-implementation"),
            paired(rows, "source", "golfed", "no-implementation"),
        ),
        interpretation=(
            "Only new observations are included. Source contrasts use fresh CS families, "
            "with identical file editing tools. Business no-implementation observations are "
            "not pooled with historical existing-source attempts; historical checked "
            "OpenRouter languages included shell access. Repetitions and language/style "
            "crossings share twenty authored families, rather than representing 6000 "
            "independent tasks. API reported charges and subscription CLI estimates remain "
            "distinct; CLI billed cost is unavailable. Administrative scheduling and provider "
            "wait can affect wall time; implementation and infrastructure clocks retain "
            "their recorded meanings."
        ),
    )
    for evidence in tuple(inputs.files.values()):
        require(
            hashlib.sha256(Path(evidence.path).read_bytes()).hexdigest() == evidence.sha256,
            "Saved evidence changed during projection",
        )
    _save_new(output / "report.json", report.model_dump_json(indent=2))
    _save_new(
        output / "attempts.json",
        TypeAdapter(tuple[Observation, ...]).dump_json(tuple(rows), indent=2).decode(),
    )
    _save_new(
        output / "inputs.json",
        json.dumps([e.model_dump() for _, e in sorted(inputs.files.items())], indent=2),
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--mode", choices=("partial", "final"), default="partial")
    args = parser.parse_args()
    print(project(args.study, args.root, args.output, args.mode).totals.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
