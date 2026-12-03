# @feature reporting
# @spec docs/features/reporting.md
# @entrypoint project
# @boundary SavedInputs decodes opaque saved JSON; all measurement state is typed below.
"""Project closed saved domain-cross evidence without inference, execution or regrading."""

import argparse
import csv
import hashlib
import itertools
import json
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Literal

from langbench.catalog.models import Language, ProblemDomain, Record, Representation
from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade
from langbench.experiments.plan import Attempt, Plan, validate_plan
from langbench.experiments.runner import (
    AttemptResult,
    AttemptStatus,
    CompilationCheck,
    PendingAttempt,
)


class InputEvidence(Record):
    path: str
    sha256: str
    bytes: int


class SavedInputs:
    def __init__(self) -> None:
        self.files: dict[str, InputEvidence] = {}

    def read(self, path: Path) -> bytes:
        raw = path.read_bytes()
        name = str(path.resolve())
        self.files[name] = InputEvidence(
            path=name, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw)
        )
        return raw

    def json(self, path: Path) -> Any:
        return json.loads(self.read(path), parse_float=Decimal)


class Accounting(Record):
    trace_available: bool
    requests: int
    known_tokens_lower_bound: int
    unavailable_token_requests: int
    reported_charge_subtotal: Decimal
    unavailable_request_charges: int


class CheckCounts(Record):
    passed: int
    total: int

    @classmethod
    def observed(
        cls, grade: Grade | None, kind: Literal["feature", "regression"]
    ) -> "CheckCounts | None":
        if grade is None:
            return None
        cases = [case for case in grade.cases if case.kind == kind]
        return cls(passed=sum(case.passed for case in cases), total=len(cases))


class Row(Record):
    id: str
    task: str
    model: str
    domain: ProblemDomain
    language: Language
    representation: Representation
    repetition: int
    recorded: bool
    status: AttemptStatus | Literal["pending", "provider-blocked", "pending-active"]
    graded: bool
    feature_checks: CheckCounts | None
    regression_checks: CheckCounts | None
    source_correct: bool | None
    normal_correct: bool | None
    unchanged: bool | None
    clean_changed_wrong: bool
    program_outcome: str
    result_sha256: str | None
    pending_state_sha256: str | None
    source_sha256: str | None
    compilation_checks: int
    last_compilation_passed: bool | None
    final_revision_compiled: bool | None
    implementation_seconds: float | None
    infrastructure_seconds: float | None
    accounting: Accounting


class Statistics(Record):
    scheduled: int
    recorded: int
    pending: int
    graded: int
    feature_checks: CheckCounts
    regression_checks: CheckCounts
    source_correct: int
    normal_correct: int
    clean_changed_wrong: int
    unchanged: int
    statuses: dict[str, int]
    program_outcomes: dict[str, int]
    requests: int
    known_tokens_lower_bound: int
    unavailable_token_requests: int
    unavailable_trace_rows: int
    reported_charge_subtotal: Decimal
    unavailable_request_charges: int
    complete_reported_charge_total: Decimal | None
    implementation_seconds_subtotal: float
    infrastructure_seconds_subtotal: float
    unavailable_clock_rows: int


class FactorSummary(Record):
    model: str
    domain: ProblemDomain
    language: Language
    representation: Representation
    task: str | None = None
    statistics: Statistics


class DomainSummary(Record):
    domain: ProblemDomain
    statistics: Statistics


class Concordance(Record):
    pairs: int
    left_only_success: int
    right_only_success: int
    both_success: int
    neither_success: int
    left_minus_right: int
    difference_fraction: str | None


class MatchedStatistics(Record):
    scheduled_pairs: int
    unavailable_pairs: int
    both_normally_completed: int
    both_graded: Concordance
    both_normal_and_graded: Concordance


class PairObservation(Record):
    task: str
    repetition: int
    left_id: str
    right_id: str
    left_correct: bool | None
    right_correct: bool | None
    both_normal: bool


class Contrast(Record):
    axis: Literal["language", "representation"]
    model: str
    domain: ProblemDomain
    language: Language | None = None
    representation: Representation | None = None
    left: str
    right: str
    statistics: MatchedStatistics
    pairs: tuple[PairObservation, ...]


class DomainReport(Record):
    schema_version: int = 1
    plan_sha256: str
    totals: Statistics
    groups: tuple[FactorSummary, ...]
    task_cells: tuple[FactorSummary, ...]
    domains: tuple[DomainSummary, ...]
    paired: tuple[Contrast, ...]
    interpretation: str
    model_or_program_executions: Literal[0] = 0
    nexus_mutations: Literal[0] = 0


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def accounting(path: Path, model: str, inputs: SavedInputs) -> Accounting:
    if not path.exists():
        return Accounting(
            trace_available=False,
            requests=0,
            known_tokens_lower_bound=0,
            unavailable_token_requests=0,
            reported_charge_subtotal=Decimal(0),
            unavailable_request_charges=0,
        )
    events = inputs.json(path)
    require(isinstance(events, list), "Provider trace must be an array")
    requests = tokens = missing_tokens = missing_charges = 0
    money = Decimal(0)
    for event in events:
        require(isinstance(event, dict), "Provider trace event must be an object")
        if "request" not in event:
            continue
        require(
            isinstance(event["request"], dict) and event["request"].get("model") == model,
            "Requested model differs from frozen plan",
        )
        requests += 1
        response = event.get("response")
        usage = response.get("usage") if isinstance(response, dict) else None
        usage = usage if isinstance(usage, dict) else {}
        observed = [usage.get("input_tokens"), usage.get("output_tokens")]
        known = [v for v in observed if type(v) is int and v >= 0]
        tokens += sum(known)
        missing_tokens += len(known) != 2
        try:
            charge = Decimal(str(usage["cost"]))
            require(charge.is_finite() and charge >= 0, "Invalid reported charge")
            money += charge
        except (KeyError, ValueError, TypeError, InvalidOperation):
            missing_charges += 1
    return Accounting(
        trace_available=True,
        requests=requests,
        known_tokens_lower_bound=tokens,
        unavailable_token_requests=missing_tokens,
        reported_charge_subtotal=money,
        unavailable_request_charges=missing_charges,
    )


def audit_grade(result: AttemptResult, catalog: Catalog, attempt: Attempt) -> str:
    grade = result.grade
    if grade is None:
        return "ungraded"
    task = catalog.task(catalog.variant(attempt.variant).task)
    require(
        [(c.id, c.kind, c.requirement, c.expected) for c in grade.cases]
        == [(c.id, c.kind, c.requirement, c.stdout) for c in task.cases],
        "Saved grade population differs from evaluator fixtures",
    )
    lines: list[str] = []
    if grade.build.exit_code == 0:
        require(grade.execution is not None, "Successful saved build lacks execution evidence")
        assert grade.execution is not None
        lines = grade.execution.stdout.splitlines()
        expected_protocol = (
            None
            if len(lines) == len(grade.cases)
            else f"expected {len(grade.cases)} output lines, received {len(lines)}"
        )
        require(grade.protocol_error == expected_protocol, "Saved protocol marker differs")
    else:
        require(grade.execution is None, "Failed saved build unexpectedly executed")
    for index, case in enumerate(grade.cases):
        actual = lines[index].strip() if index < len(lines) else None
        require(
            case.actual == actual
            and case.passed == (index < len(lines) and actual == case.expected),
            "Saved grade flags or output binding differ",
        )
    if grade.build.status != "exited":
        return "build_" + grade.build.status
    if grade.build.exit_code != 0:
        return "build_failure"
    assert grade.execution is not None
    if grade.execution.status != "exited":
        return "program_" + grade.execution.status
    if grade.execution.exit_code != 0:
        return "program_failure"
    if grade.protocol_error is not None:
        return "incomplete_output"
    return "exact_success" if grade.success else "wrong_answer"


def observe(
    plan: Plan, attempt: Attempt, results: Path, catalog: Catalog, inputs: SavedInputs
) -> Row:
    variant = catalog.variant(attempt.variant)
    task = catalog.task(variant.task)
    require(
        task.domain is not None
        and attempt.domain == task.domain
        and variant.representation is not None,
        "Explicit domain/representation metadata is required and must match",
    )
    assert task.domain is not None and variant.representation is not None
    path = results / attempt.id
    charges = accounting(path / "provider.json", plan.config.models[attempt.model].model, inputs)
    result_path = path / "result.json"
    pending_path = path / "pending-state.json"
    if not result_path.exists():
        pending = (
            PendingAttempt.model_validate(inputs.json(pending_path))
            if pending_path.exists()
            else None
        )
        if pending is not None:
            require(
                pending.attempt == attempt
                and pending.image == plan.image
                and pending.catalog_digest == plan.catalog_digest
                and pending.harness_digest == plan.harness_digest,
                "Pending checkpoint differs from frozen attempt",
            )
        return Row(
            id=attempt.id,
            task=task.id,
            model=attempt.model,
            domain=task.domain,
            language=variant.language,
            representation=variant.representation,
            repetition=attempt.repetition,
            recorded=False,
            status="provider-blocked"
            if pending
            else "pending-active"
            if path.exists()
            else "pending",
            graded=False,
            feature_checks=None,
            regression_checks=None,
            source_correct=None,
            normal_correct=None,
            unchanged=None,
            clean_changed_wrong=False,
            program_outcome="ungraded",
            result_sha256=None,
            pending_state_sha256=inputs.files[str(pending_path.resolve())].sha256
            if pending
            else None,
            source_sha256=None,
            compilation_checks=len(pending.compilation_checks) if pending else 0,
            last_compilation_passed=(
                pending.compilation_checks[-1].build.status == "exited"
                and pending.compilation_checks[-1].build.exit_code == 0
                if pending and pending.compilation_checks
                else None
            ),
            final_revision_compiled=None,
            implementation_seconds=pending.implementation_seconds if pending else None,
            infrastructure_seconds=pending.infrastructure_seconds if pending else None,
            accounting=charges,
        )
    result = AttemptResult.model_validate(inputs.json(result_path))
    require(
        result.attempt == attempt
        and result.image == plan.image
        and result.catalog_digest == plan.catalog_digest
        and result.harness_digest == plan.harness_digest,
        "Saved result differs from frozen attempt",
    )
    require(charges.trace_available, "Recorded result is missing its provider trace")
    source_hash = None
    unchanged = None
    if result.source_digest is not None:
        source = inputs.read(path / "submission.txt")
        source_hash = hashlib.sha256(source).hexdigest()
        require(source_hash == result.source_digest, "Saved source digest differs")
        baseline = inputs.read(catalog.directory(variant) / "starter" / variant.source)
        unchanged = source == baseline
    checks = result.compilation_checks
    require(result.grade is None or source_hash is not None, "Saved grade lacks bound source")
    last_passed = (
        checks[-1].build.status == "exited" and checks[-1].build.exit_code == 0 if checks else None
    )
    final_compiled = bool(checks and checks[-1].source_sha256 == source_hash and last_passed)
    if plan.config.completion == "compile-gated" and result.status == "completed":
        require(
            final_compiled and bool(result.turns) and checks[-1].after_turn <= len(result.turns),
            "Completed attempt lacks passing compilation of final source",
        )
        saved_checks = inputs.json(path / "compilation-checks.json")
        require(
            isinstance(saved_checks, list)
            and tuple(CompilationCheck.model_validate(c) for c in saved_checks) == checks,
            "Saved compilation checks differ",
        )
    outcome = audit_grade(result, catalog, attempt)
    correct = result.grade.success if result.grade is not None else None
    return Row(
        id=attempt.id,
        task=task.id,
        model=attempt.model,
        domain=task.domain,
        language=variant.language,
        representation=variant.representation,
        repetition=attempt.repetition,
        recorded=True,
        status=result.status,
        graded=result.grade is not None,
        feature_checks=CheckCounts.observed(result.grade, "feature"),
        regression_checks=CheckCounts.observed(result.grade, "regression"),
        source_correct=correct,
        normal_correct=correct if result.status == "completed" else None,
        unchanged=unchanged,
        clean_changed_wrong=result.status == "completed"
        and unchanged is False
        and outcome == "wrong_answer",
        program_outcome=outcome,
        result_sha256=inputs.files[str(result_path.resolve())].sha256,
        pending_state_sha256=None,
        source_sha256=source_hash,
        compilation_checks=len(checks),
        last_compilation_passed=last_passed,
        final_revision_compiled=final_compiled if checks else None,
        implementation_seconds=result.implementation_seconds,
        infrastructure_seconds=result.infrastructure_seconds,
        accounting=charges,
    )


def summarize(rows: list[Row]) -> Statistics:
    missing = sum(r.accounting.unavailable_request_charges for r in rows)
    no_trace = sum(not r.accounting.trace_available for r in rows)
    money = sum((r.accounting.reported_charge_subtotal for r in rows), Decimal(0))
    return Statistics(
        scheduled=len(rows),
        recorded=sum(r.recorded for r in rows),
        pending=sum(not r.recorded for r in rows),
        graded=sum(r.graded for r in rows),
        feature_checks=CheckCounts(
            passed=sum(r.feature_checks.passed for r in rows if r.feature_checks is not None),
            total=sum(r.feature_checks.total for r in rows if r.feature_checks is not None),
        ),
        regression_checks=CheckCounts(
            passed=sum(r.regression_checks.passed for r in rows if r.regression_checks is not None),
            total=sum(r.regression_checks.total for r in rows if r.regression_checks is not None),
        ),
        source_correct=sum(r.source_correct is True for r in rows),
        normal_correct=sum(r.normal_correct is True for r in rows),
        clean_changed_wrong=sum(r.clean_changed_wrong for r in rows),
        unchanged=sum(r.unchanged is True for r in rows),
        statuses=dict(Counter(str(r.status) for r in rows)),
        program_outcomes=dict(Counter(r.program_outcome for r in rows)),
        requests=sum(r.accounting.requests for r in rows),
        known_tokens_lower_bound=sum(r.accounting.known_tokens_lower_bound for r in rows),
        unavailable_token_requests=sum(r.accounting.unavailable_token_requests for r in rows),
        unavailable_trace_rows=no_trace,
        reported_charge_subtotal=money,
        unavailable_request_charges=missing,
        complete_reported_charge_total=money if not missing and not no_trace else None,
        implementation_seconds_subtotal=sum(r.implementation_seconds or 0 for r in rows),
        infrastructure_seconds_subtotal=sum(r.infrastructure_seconds or 0 for r in rows),
        unavailable_clock_rows=sum(r.implementation_seconds is None for r in rows),
    )


def concordance(pairs: list[PairObservation]) -> Concordance:
    counts = Counter((p.left_correct, p.right_correct) for p in pairs)
    left, right = counts[True, False], counts[False, True]
    return Concordance(
        pairs=len(pairs),
        left_only_success=left,
        right_only_success=right,
        both_success=counts[True, True],
        neither_success=counts[False, False],
        left_minus_right=left - right,
        difference_fraction=f"{left - right}/{len(pairs)}" if pairs else None,
    )


def contrast(
    axis: Literal["language", "representation"],
    left: list[Row],
    right: list[Row],
    left_label: str,
    right_label: str,
) -> Contrast:
    keyed = {(r.task, r.repetition): r for r in right}
    require(len(keyed) == len(right), "Duplicate paired observation")
    pairs = []
    for row in sorted(left, key=lambda r: (r.task, r.repetition)):
        partner = keyed.pop((row.task, row.repetition))
        require(
            row.model == partner.model and row.domain == partner.domain,
            "Unrelated domains/models cannot be paired",
        )
        pairs.append(
            PairObservation(
                task=row.task,
                repetition=row.repetition,
                left_id=row.id,
                right_id=partner.id,
                left_correct=row.source_correct,
                right_correct=partner.source_correct,
                both_normal=row.status == partner.status == "completed",
            )
        )
    require(not keyed, "Unmatched paired observations")
    eligible = [p for p in pairs if p.left_correct is not None and p.right_correct is not None]
    normal = [p for p in eligible if p.both_normal]
    first = left[0]
    return Contrast(
        axis=axis,
        model=first.model,
        domain=first.domain,
        language=first.language if axis == "representation" else None,
        representation=first.representation if axis == "language" else None,
        left=left_label,
        right=right_label,
        statistics=MatchedStatistics(
            scheduled_pairs=len(pairs),
            unavailable_pairs=len(pairs) - len(eligible),
            both_normally_completed=sum(p.both_normal for p in pairs),
            both_graded=concordance(eligible),
            both_normal_and_graded=concordance(normal),
        ),
        pairs=tuple(pairs),
    )


def project(plan_path: Path, results: Path, catalog_root: Path, output: Path) -> DomainReport:
    require(not output.exists(), "Projection output already exists")
    inputs = SavedInputs()
    plan = Plan.model_validate(inputs.json(plan_path))
    catalog = Catalog(catalog_root)
    validate_plan(plan, catalog)
    require(
        plan.config.completion == "compile-gated" and len(plan.attempts) == 1920,
        "Expected prospective 1920-slot compile-gated cross product",
    )
    require(
        len(plan.config.models) == 4 and plan.config.repetitions == 3,
        "Expected four models and three repetitions",
    )
    require(
        {t.domain for t in catalog.tasks} == set(ProblemDomain)
        and all(sum(t.domain == d for t in catalog.tasks) == 10 for d in ProblemDomain),
        "Expected ten explicit tasks per domain",
    )
    expected = {a.id for a in plan.attempts}
    foreign = (
        [
            p.name
            for p in results.iterdir()
            if p.is_dir()
            and p.name not in expected
            and any(
                (p / n).exists() for n in ("result.json", "pending-state.json", "provider.json")
            )
        ]
        if results.exists()
        else []
    )
    require(not foreign, "Unplanned attempt evidence must not be dropped: " + str(foreign))
    actual = sum((results / a.id / "result.json").exists() for a in plan.attempts)
    closed = results.parent / "DRIVER-CLOSED.json"
    approval = results.parent / "partial-analysis-approval.json"
    if closed.exists():
        state = inputs.json(closed)
        require(
            state.get("all_invocations_closed") is True
            and state.get("scheduled") == 1920
            and state.get("recorded") == actual
            and state.get("pending") == 1920 - actual,
            "Driver is not completely closed or counts differ",
        )
    else:
        require(approval.exists(), "Closed driver or explicit root partial approval required")
        state = inputs.json(approval)
        require(
            state.get("status") == "ROOT_APPROVED_PARTIAL_DOMAIN_ANALYSIS"
            and state.get("plan_sha256") == inputs.files[str(plan_path.resolve())].sha256
            and state.get("results_path") == str(results.resolve())
            and bool(state.get("reason")),
            "Root partial approval bindings differ",
        )
    rows = [observe(plan, a, results, catalog, inputs) for a in plan.attempts]
    grouped: dict[tuple[str, ProblemDomain, Language, Representation], list[Row]] = defaultdict(
        list
    )
    cells: dict[tuple[str, ProblemDomain, Language, Representation, str], list[Row]] = defaultdict(
        list
    )
    domains: dict[ProblemDomain, list[Row]] = defaultdict(list)
    for row in rows:
        key = (row.model, row.domain, row.language, row.representation)
        grouped[key].append(row)
        cells[(*key, row.task)].append(row)
        domains[row.domain].append(row)
    require(
        len(grouped) == 64
        and {len(v) for v in grouped.values()} == {30}
        and len(cells) == 640
        and {len(v) for v in cells.values()} == {3},
        "Four-axis cross product is incomplete",
    )
    pairs = []
    for model, domain, language in itertools.product(
        sorted(plan.config.models), ProblemDomain, Language
    ):
        pairs.append(
            contrast(
                "representation",
                grouped[model, domain, language, Representation.PLAIN],
                grouped[model, domain, language, Representation.GOLFED],
                "plain",
                "golfed",
            )
        )
    for model, domain, representation in itertools.product(
        sorted(plan.config.models),
        ProblemDomain,
        (Representation.PLAIN, Representation.GOLFED),
    ):
        for left, right in itertools.combinations(Language, 2):
            pairs.append(
                contrast(
                    "language",
                    grouped[model, domain, left, representation],
                    grouped[model, domain, right, representation],
                    str(left),
                    str(right),
                )
            )
    report = DomainReport(
        plan_sha256=inputs.files[str(plan_path.resolve())].sha256,
        totals=summarize(rows),
        groups=tuple(
            FactorSummary(
                model=m, domain=d, language=language, representation=r, statistics=summarize(v)
            )
            for (m, d, language, r), v in sorted(grouped.items())
        ),
        task_cells=tuple(
            FactorSummary(
                model=m,
                domain=d,
                language=language,
                representation=r,
                task=t,
                statistics=summarize(v),
            )
            for (m, d, language, r, t), v in sorted(cells.items())
        ),
        domains=tuple(
            DomainSummary(domain=d, statistics=summarize(v)) for d, v in sorted(domains.items())
        ),
        paired=tuple(pairs),
        interpretation=(
            "Existing CS controls and new authored business tasks are different populations. "
            "Domain aggregates are descriptive, never paired across unrelated families. "
            "Only matched available grades support reported contrasts; availability and "
            "normal-completion selection may bias them. Repetitions and fixture checks are related "
            "observations. No significance, population, causal, equal-compute or universal ranking "
            "claim follows. API charges including recovering/blocked work are retained; "
            "configured price estimates are not reported spending. "
            "No model, program or grader was executed."
        ),
    )
    output.mkdir(parents=True)
    (output / "report.json").write_text(report.model_dump_json(indent=2) + "\n")
    (output / "attempts.json").write_text("[" + ",".join(r.model_dump_json() for r in rows) + "]\n")
    with (output / "attempts.csv").open("w", newline="") as stream:
        records = [r.model_dump(mode="json") for r in rows]
        writer = csv.DictWriter(stream, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(
            {k: json.dumps(v) if isinstance(v, dict) else v for k, v in row.items()}
            for row in records
        )
    md = [
        "# Domain-cross saved results",
        "",
        report.interpretation,
        "",
        f"Scheduled **1920**; recorded **{report.totals.recorded}**; "
        f"pending **{report.totals.pending}**.",
        f"Correct sources **{report.totals.source_correct}**; "
        f"normally completed correct **{report.totals.normal_correct}**.",
        f"Saved feature checks **{report.totals.feature_checks.passed}/"
        f"{report.totals.feature_checks.total}**; regression checks "
        f"**{report.totals.regression_checks.passed}/{report.totals.regression_checks.total}** "
        f"across **{report.totals.graded}** graded attempts. Ungraded checks are unavailable.",
        f"Reported charge subtotal **${report.totals.reported_charge_subtotal}**; "
        f"**{report.totals.unavailable_request_charges}** request charges unavailable. "
        f"Missing trace rows **{report.totals.unavailable_trace_rows}**. "
        "Complete invoice attribution unavailable.",
        "",
        "| Model | Domain | Language | Representation | Correct / scheduled | Graded | Pending |",
        "| --- | --- | --- | --- | ---: | ---: | ---: |",
    ]
    md.extend(
        f"| {g.model} | {g.domain} | {g.language} | {g.representation} | "
        f"{g.statistics.source_correct}/{g.statistics.scheduled} | "
        f"{g.statistics.graded} | {g.statistics.pending} |"
        for g in report.groups
    )
    md.extend(
        [
            "",
            "Paired available/normal concordance and exact paired IDs are in report.json. "
            "Ungraded correctness is unavailable, never false. Active implementation and "
            "infrastructure clocks are separate. Compiler checks bind the final source; "
            "this projection did not compile or regrade it.",
        ]
    )
    (output / "report.md").write_text("\n".join(md) + "\n")
    manifest = dict(
        plan_path=str(plan_path.resolve()),
        results_path=str(results.resolve()),
        catalog_path=str(catalog_root.resolve()),
        source=InputEvidence(
            path=str(Path(__file__).resolve()),
            sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            bytes=Path(__file__).stat().st_size,
        ).model_dump(mode="json"),
        inputs=[f.model_dump(mode="json") for _, f in sorted(inputs.files.items())],
        catalog_digest=plan.catalog_digest,
        harness_digest=plan.harness_digest,
        outputs=[
            dict(
                path=p.name,
                sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                bytes=p.stat().st_size,
            )
            for p in sorted(output.iterdir())
        ],
        model_or_program_executions=0,
        nexus_mutations=0,
    )
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("plan", "results", "catalog", "output"):
        parser.add_argument("--" + field, type=Path, required=True)
    args = parser.parse_args()
    report = project(args.plan, args.results, args.catalog, args.output)
    print(
        json.dumps(
            dict(
                scheduled=report.totals.scheduled,
                recorded=report.totals.recorded,
                pending=report.totals.pending,
                groups=len(report.groups),
                task_cells=len(report.task_cells),
                paired=len(report.paired),
            )
        )
    )


if __name__ == "__main__":
    main()
