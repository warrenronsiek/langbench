# @feature reporting
# @spec docs/features/reporting.md
# @entrypoint project
# @boundary Study, controller closure, and immutable saved evidence are decoded at input.
"""Compare checked and raw workspace attempts using saved grades and provider evidence."""

import argparse
from collections import defaultdict
from enum import StrEnum
from itertools import product
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, TypeAdapter

from langbench.catalog.models import ProblemDomain, Record, Representation, SpecimenLanguage
from langbench.catalog.store import Catalog
from langbench.experiments.continuation import ContinuationManifest, RetainedSlot
from langbench.experiments.plan import Attempt, Plan, tree_digest
from langbench.experiments.restoration import CompilationCheck, PendingAttempt
from langbench.experiments.runner import AttemptResult
from scripts.continuation_analysis import SavedSnapshot, SourceLineage
from scripts.domain_analysis import (
    CheckCounts,
    DomainReport,
    InputEvidence,
    MatchedStatistics,
    PairObservation,
    Row,
    Statistics,
    accounting,
    audit_grade,
    concordance,
    observe,
    require,
    summarize,
)

ROOT = Path(__file__).resolve().parents[1]
HISTORICAL = ROOT / "results/domain-cross-continuation-v1"
HISTORICAL_HASHES = {
    "plan.json": "dbbdea2b93651d0eea042dcfdffb5d6824ffe34c9fd072ec6ed867000986e61b",
    "continuation.json": "073042f834d77df8292389fa6bd6e8b0b00519cdcbbea55b7786bc2b0f448781",
    "reporting/final/manifest.json": (
        "581493ebfa6cb7b963a048eec27ac63e4164e64fc1f1cbca62c05d88cd680055"
    ),
    "audit/scan-0001/verification.json": (
        "14ee921c392cab27e1439e35d62eab2b32cea475a5430f3530d8bc1bd4895053"
    ),
    "completion/record-receipt.json": (
        "93a91c801faa211ba7d792f1c2fe82351f7de0a48f7f11a3bddb2611b5d47050"
    ),
}
LEGACY_LANGUAGES = ("c", "javascript", "python", "rust")
FreshArm = Literal["legacy-raw", "java-raw", "java-checked"]
Arm = Literal["legacy-checked", "legacy-raw", "java-raw", "java-checked"]
Feedback = Literal["checked", "raw"]
ARM_FEEDBACK: dict[Arm, Feedback] = {
    "legacy-checked": "checked",
    "legacy-raw": "raw",
    "java-raw": "raw",
    "java-checked": "checked",
}


class SnapshotMode(StrEnum):
    FINAL = "final"
    PARTIAL = "partial"


class ArmPaths(Record):
    label: FreshArm
    plan: Path
    catalog: Path
    runtime: Path
    output: Path


class Study(Record):
    arms: tuple[ArmPaths, ...]
    baseline: Path
    spend_limit_usd: str | float
    parallelism: int


class ClosureArm(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    plan_sha256: str
    scheduled: int
    recorded: int
    pending: int
    partial_attempts: tuple[str, ...]


class Closure(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    study_sha256: str
    scheduled: int
    recorded: int
    pending: int
    all_invocations_closed: bool
    arms: dict[FreshArm, ClosureArm]


class HistoricManifest(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    continuation_manifest_sha256: str
    child_plan_sha256: str
    source_lineage_sha256: str
    outputs: tuple[InputEvidence, ...]


class HistoricAudit(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    passed: Literal[True]
    report_sha256: str
    closure_sha256: str
    projection_sha256: str
    verified_archives: Literal[1920]
    exact_result_and_source_bindings: Literal[1920]


class Runtime(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    image: str


class FeedbackRow(Row):
    # The row is immutable, so widening its language cannot alter a legacy observation.
    language: SpecimenLanguage  # type: ignore[assignment]


class ArmObservation(Record):
    arm: Arm
    plan_slot_id: str
    source_epoch: Literal["parent", "child", "fresh"] = "fresh"
    row: FeedbackRow


class Cell(Record):
    model: str
    domain: ProblemDomain
    language: str
    representation: Representation


class CellSummary(Cell):
    feedback: Feedback
    statistics: Statistics


class FeedbackContrast(Cell):
    scope: Literal["java-compile-feedback", "legacy-shell-and-compile-feedback"]
    statistics: MatchedStatistics
    scheduled_source_correct_difference: str
    pairs: tuple[PairObservation, ...]


class FeedbackReport(Record):
    schema_version: Literal[1] = 1
    snapshot_mode: SnapshotMode
    totals: Statistics
    arms: dict[Arm, Statistics]
    groups: tuple[CellSummary, ...]
    paired: tuple[FeedbackContrast, ...]
    interpretation: str
    model_program_grader_or_nexus_calls: Literal[0] = 0


def compare(
    observations: list[ArmObservation],
) -> tuple[tuple[CellSummary, ...], tuple[FeedbackContrast, ...]]:
    cells: dict[tuple[str, ProblemDomain, str, Representation], list[ArmObservation]] = defaultdict(
        list
    )
    for observation in observations:
        row = observation.row
        cells[row.model, row.domain, str(row.language), row.representation].append(observation)
    groups: list[CellSummary] = []
    contrasts: list[FeedbackContrast] = []
    for (model, domain, language, representation), observations_in_cell in sorted(cells.items()):
        cell = Cell(model=model, domain=domain, language=language, representation=representation)
        by_feedback: dict[Feedback, dict[tuple[str, int], Row]] = {"checked": {}, "raw": {}}
        for observation in observations_in_cell:
            row = observation.row
            rows = by_feedback[ARM_FEEDBACK[observation.arm]]
            key = (row.task, row.repetition)
            require(key not in rows, "duplicate exact factor in feedback cell")
            rows[key] = row
        checked, raw = by_feedback["checked"], by_feedback["raw"]
        require(checked.keys() == raw.keys(), "checked and raw exact factor populations differ")
        groups.extend(
            CellSummary(
                model=model,
                domain=domain,
                language=language,
                representation=representation,
                feedback=feedback,
                statistics=summarize(list(rows.values())),
            )
            for feedback, rows in by_feedback.items()
        )
        pairs = tuple(
            PairObservation(
                task=task,
                repetition=repetition,
                left_id=left.id,
                right_id=right.id,
                left_correct=left.source_correct,
                right_correct=right.source_correct,
                both_normal=left.status == right.status == "completed",
            )
            for (task, repetition), left in sorted(checked.items())
            for right in (raw[task, repetition],)
        )
        graded = [
            pair
            for pair in pairs
            if pair.left_correct is not None and pair.right_correct is not None
        ]
        difference = sum(pair.left_correct is True for pair in pairs) - sum(
            pair.right_correct is True for pair in pairs
        )
        contrasts.append(
            FeedbackContrast(
                **cell.model_dump(),
                scope="java-compile-feedback"
                if language == "java"
                else "legacy-shell-and-compile-feedback",
                statistics=MatchedStatistics(
                    scheduled_pairs=len(pairs),
                    unavailable_pairs=len(pairs) - len(graded),
                    both_normally_completed=sum(pair.both_normal for pair in pairs),
                    both_graded=concordance(graded),
                    both_normal_and_graded=concordance(
                        [pair for pair in graded if pair.both_normal]
                    ),
                ),
                scheduled_source_correct_difference=f"{difference}/{len(pairs)}",
                pairs=pairs,
            )
        )
    return tuple(groups), tuple(contrasts)


def _historical(path: Path, inputs: SavedSnapshot) -> tuple[Plan, list[ArmObservation]]:
    for filename, expected in HISTORICAL_HASHES.items():
        target = path / filename
        inputs.read(target)
        require(
            inputs.files[str(target.resolve())].sha256 == expected,
            "Historical evidence changed: " + filename,
        )
    plan = Plan.model_validate_json(inputs.read(path / "plan.json"))
    continuation = ContinuationManifest.model_validate_json(inputs.read(path / "continuation.json"))
    report_path = path / "reporting/final"
    manifest = HistoricManifest.model_validate_json(inputs.read(report_path / "manifest.json"))
    audit = HistoricAudit.model_validate_json(
        inputs.read(path / "audit/scan-0001/verification.json")
    )
    for filename, expected in (
        ("DRIVER-CLOSED.json", audit.closure_sha256),
        ("audit/scan-0001/primary-evidence-audit.json", audit.report_sha256),
    ):
        target = path / filename
        inputs.read(target)
        require(
            inputs.files[str(target.resolve())].sha256 == expected,
            "Historical audit binding changed: " + filename,
        )
    saved: dict[str, bytes] = {}
    outputs = {entry.path: entry for entry in manifest.outputs}
    for filename in ("report.json", "attempts.json", "source-lineage.json"):
        target = report_path / filename
        saved[filename] = inputs.read(target)
        actual, bound = inputs.files[str(target.resolve())], outputs[filename]
        require(
            (actual.sha256, actual.bytes) == (bound.sha256, bound.bytes),
            "Historical projection bytes changed: " + filename,
        )
    require(
        manifest.child_plan_sha256
        == continuation.child_plan.sha256
        == HISTORICAL_HASHES["plan.json"]
        and manifest.continuation_manifest_sha256 == HISTORICAL_HASHES["continuation.json"]
        and outputs["report.json"].sha256 == audit.projection_sha256
        and outputs["source-lineage.json"].sha256 == manifest.source_lineage_sha256,
        "Historical projection and audit disagree",
    )
    report = DomainReport.model_validate_json(saved["report.json"])
    lineage = SourceLineage.model_validate_json(saved["source-lineage.json"])
    rows = TypeAdapter(tuple[Row, ...]).validate_json(saved["attempts.json"])
    by_id = {row.id: row for row in rows}
    slots = {slot.child_slot_id: slot for slot in lineage.slots}
    require(
        report.plan_sha256 == lineage.child_plan_sha256 == manifest.child_plan_sha256
        and lineage.parent_plan_sha256 == continuation.parent_plan.sha256
        and lineage.continuation_manifest_sha256 == manifest.continuation_manifest_sha256
        and (lineage.retained, lineage.continued, lineage.fresh) == (443, 5, 1472)
        and len(rows) == len(by_id) == len(slots) == len(continuation.slots) == 1920
        and summarize(list(rows)) == report.totals
        and report.totals.recorded == 1920,
        "Historical logical slots or saved report totals differ",
    )
    observations = []
    for slot in continuation.slots:
        mapped = slots[slot.child_attempt_id]
        retained = isinstance(slot, RetainedSlot)
        actual_id = slot.parent_attempt_id if retained else slot.child_attempt_id
        row = by_id.pop(actual_id)
        require(
            mapped.row_id == mapped.observation_id == row.id
            and mapped.role == slot.kind
            and mapped.source_epoch == ("parent" if retained else "child")
            and (not isinstance(slot, RetainedSlot) or slot.result.sha256 == row.result_sha256),
            "Historical observation differs from declared continuation lineage",
        )
        observations.append(
            ArmObservation(
                arm="legacy-checked",
                plan_slot_id=slot.child_attempt_id,
                source_epoch=mapped.source_epoch,
                row=FeedbackRow.model_validate(row.model_dump()),
            )
        )
    return plan, observations


def _population(plan: Plan, catalog: Catalog, languages: tuple[str, ...]) -> dict[str, Attempt]:
    require(tree_digest(catalog.root) == plan.catalog_digest, "Catalog differs from frozen plan")
    variants = {v.id: v for v in catalog.variants() if v.language in languages}
    require(
        len(catalog.tasks) == 20
        and sum(task.domain == "business" for task in catalog.tasks) == 10
        and sum(task.domain == "cs" for task in catalog.tasks) == 10
        and len(variants) == 40 * len(languages)
        and {(v.task, str(v.language), v.representation) for v in variants.values()}
        == set(
            product(
                (task.id for task in catalog.tasks),
                languages,
                (Representation.PLAIN, Representation.GOLFED),
            )
        )
        and len(plan.config.models) == 4
        and plan.config.repetitions == 3,
        "Frozen catalog or plan lacks the complete factor population",
    )
    attempts = {attempt.id: attempt for attempt in plan.attempts}
    require(
        len(attempts) == len(plan.attempts) == 480 * len(languages)
        and {(a.variant, a.model, a.repetition) for a in attempts.values()}
        == set(product(variants, plan.config.models, range(3)))
        and all(
            a.domain == catalog.task(variants[a.variant].task).domain for a in attempts.values()
        ),
        "Frozen plan lacks the complete, unique attempt product",
    )
    return attempts


def _inventory(path: Path, ids: set[str]) -> frozenset[Path]:
    if not path.exists():
        return frozenset()
    folders = tuple(path.iterdir())
    require(
        all(
            folder.is_dir() and not folder.is_symlink() and folder.name in ids for folder in folders
        ),
        "Foreign entry in saved attempts directory",
    )
    evidence = (
        "provider.json",
        "result.json",
        "pending-state.json",
        "submission.txt",
        "compilation-checks.json",
    )
    return frozenset(folders).union(
        folder / filename
        for folder in folders
        for filename in evidence
        if (folder / filename).exists()
    )


def _fresh(
    arm: ArmPaths, plan: Plan, historical: Plan, catalog: Catalog, inputs: SavedSnapshot
) -> tuple[list[ArmObservation], frozenset[Path]]:
    checked = arm.label == "java-checked"
    require(
        plan.config.interaction == "workspace-edit"
        and plan.config.completion == ("compile-gated" if checked else "model-stop")
        and plan.config.models == historical.config.models
        and plan.config.budget == historical.config.budget
        and plan.config.seed == historical.config.seed,
        "Fresh arm treatment, model panel, budgets or seed differ",
    )
    runtime = Runtime.model_validate_json(inputs.read(arm.runtime))
    require(runtime.image == plan.image, "Runtime image differs from frozen arm plan")
    if arm.label == "legacy-raw":
        require(
            plan.image == historical.image, "Legacy raw runtime differs from historical checked"
        )
    attempts = _population(
        plan, catalog, LEGACY_LANGUAGES if arm.label == "legacy-raw" else ("java",)
    )
    path = arm.output / "attempts"
    inventory = _inventory(path, set(attempts))
    observations = []
    for attempt in plan.attempts:
        row = (
            FeedbackRow.model_validate(observe(plan, attempt, path, catalog, inputs).model_dump())
            if arm.label == "legacy-raw"
            else _observe_java(plan, attempt, path, catalog, inputs)
        )
        require(
            checked or row.compilation_checks == 0,
            "Raw arm contains implementer compilation feedback",
        )
        observations.append(ArmObservation(arm=arm.label, plan_slot_id=attempt.id, row=row))
    return observations, inventory


def _observe_java(
    plan: Plan, attempt: Attempt, results: Path, catalog: Catalog, inputs: SavedSnapshot
) -> FeedbackRow:
    variant = catalog.variant(attempt.variant)
    require(variant.language == "java", "Java arm contains a different language")
    assert attempt.domain is not None and variant.representation is not None
    path = results / attempt.id
    result_path, pending_path = path / "result.json", path / "pending-state.json"
    require(
        not (result_path.exists() and pending_path.exists()),
        "Result and pending checkpoint overlap",
    )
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
            "Saved Java result or checkpoint differs from frozen attempt",
        )
    charges = accounting(path / "provider.json", plan.config.models[attempt.model].model, inputs)
    checks = saved.compilation_checks if saved else ()
    status = (
        result.status
        if result
        else "provider-blocked"
        if pending
        else "pending-active"
        if path.exists()
        else "pending"
    )
    unchanged = None
    source_hash = None
    if result is not None:
        require(charges.trace_available, "Recorded Java result is missing its provider trace")
        if result.source_digest is not None:
            source = inputs.read(path / "submission.txt")
            source_hash = inputs.files[str((path / "submission.txt").resolve())].sha256
            require(source_hash == result.source_digest, "Saved Java source digest differs")
            unchanged = source == inputs.read(
                catalog.directory(variant) / "starter" / variant.source
            )
    grade = result.grade if result else None
    require(grade is None or source_hash is not None, "Saved Java grade lacks bound source")
    last_passed = (
        checks[-1].build.status == "exited" and checks[-1].build.exit_code == 0 if checks else None
    )
    final_compiled = bool(last_passed and checks[-1].source_sha256 == source_hash)
    if (
        plan.config.completion == "compile-gated"
        and result is not None
        and result.status == "completed"
    ):
        require(
            final_compiled and checks[-1].after_turn <= len(result.turns),
            "Completed Java attempt lacks passing compilation of final source",
        )
        require(
            TypeAdapter(tuple[CompilationCheck, ...]).validate_json(
                inputs.read(path / "compilation-checks.json")
            )
            == checks,
            "Saved Java compilation checks differ",
        )
    outcome = audit_grade(result, catalog, attempt) if result else "ungraded"
    correct = grade.success if grade is not None else None
    return FeedbackRow(
        id=attempt.id,
        task=variant.task,
        model=attempt.model,
        domain=attempt.domain,
        language="java",
        representation=variant.representation,
        repetition=attempt.repetition,
        recorded=result is not None,
        status=status,
        graded=grade is not None,
        feature_checks=CheckCounts.observed(grade, "feature"),
        regression_checks=CheckCounts.observed(grade, "regression"),
        source_correct=correct,
        normal_correct=correct if status == "completed" else None,
        unchanged=unchanged,
        clean_changed_wrong=status == "completed"
        and unchanged is False
        and outcome == "wrong_answer",
        program_outcome=outcome,
        result_sha256=inputs.files[str(result_path.resolve())].sha256 if result else None,
        pending_state_sha256=inputs.files[str(pending_path.resolve())].sha256 if pending else None,
        source_sha256=source_hash,
        compilation_checks=len(checks),
        last_compilation_passed=last_passed,
        final_revision_compiled=final_compiled if checks else None,
        implementation_seconds=saved.implementation_seconds if saved else None,
        infrastructure_seconds=saved.infrastructure_seconds if saved else None,
        accounting=charges,
    )


def project(
    study_path: Path,
    controller: Path,
    output: Path,
    mode: SnapshotMode = SnapshotMode.FINAL,
    historical_path: Path = HISTORICAL,
) -> FeedbackReport:
    require(not output.exists(), "Projection output already exists")
    inputs = SavedSnapshot()
    for source in (
        Path(__file__),
        ROOT / "scripts/domain_analysis.py",
        ROOT / "scripts/continuation_analysis.py",
    ):
        inputs.read(source)
    study = Study.model_validate_json(inputs.read(study_path))
    require(
        len(study.arms) == 3
        and {arm.label for arm in study.arms} == {"legacy-raw", "java-raw", "java-checked"},
        "Study must identify all three fresh arms",
    )
    require(
        len({arm.output.resolve() for arm in study.arms}) == 3,
        "Study arm directories must be distinct",
    )
    inputs.read(study.baseline)
    historical, observations = _historical(historical_path, inputs)
    arms = {arm.label: arm for arm in study.arms}
    legacy_catalog = Catalog(arms["legacy-raw"].catalog)
    historical_slots = _population(historical, legacy_catalog, LEGACY_LANGUAGES)
    for observation in observations:
        attempt = historical_slots[observation.plan_slot_id]
        row = observation.row
        variant = legacy_catalog.variant(attempt.variant)
        require(
            (row.task, row.model, row.domain, row.language, row.representation, row.repetition)
            == (
                variant.task,
                attempt.model,
                attempt.domain,
                variant.language,
                variant.representation,
                attempt.repetition,
            ),
            "Historical observation factors differ from its logical slot",
        )
    plans = {label: Plan.model_validate_json(inputs.read(arm.plan)) for label, arm in arms.items()}
    require(
        plans["java-raw"].image == plans["java-checked"].image
        and plans["java-raw"].catalog_digest == plans["java-checked"].catalog_digest
        and len({plan.harness_digest for plan in plans.values()}) == 1,
        "Fresh arm Java runtime/catalog or shared harness differs",
    )
    inventories = {}
    for label, arm in arms.items():
        catalog = legacy_catalog if label == "legacy-raw" else Catalog(arm.catalog)
        require(catalog.tasks == legacy_catalog.tasks, "Fresh task contracts or cases differ")
        rows, inventory = _fresh(arm, plans[label], historical, catalog, inputs)
        inventories[label] = inventory
        observations.extend(rows)
    require(
        len(observations) == len({o.row.id for o in observations}) == 4800,
        "Logical study slots or actual observation IDs are duplicated",
    )
    groups, paired = compare(observations)
    totals = {
        label: summarize([o.row for o in observations if o.arm == label]) for label in ARM_FEEDBACK
    }
    closure_path = controller / "DRIVER-CLOSED.json"
    if mode == SnapshotMode.FINAL:
        closure = Closure.model_validate_json(inputs.read(closure_path))
        require(
            closure.study_sha256 == inputs.files[str(study_path.resolve())].sha256
            and closure.all_invocations_closed
            and (closure.scheduled, closure.recorded, closure.pending) == (2880, 2880, 0)
            and closure.arms.keys() == arms.keys(),
            "Final report requires a complete, closed controller snapshot",
        )
        for label, arm in arms.items():
            closed = closure.arms[label]
            counts = totals[label]
            require(
                closed.plan_sha256 == inputs.files[str(arm.plan.resolve())].sha256
                and (closed.scheduled, closed.recorded, closed.pending)
                == (counts.scheduled, counts.recorded, counts.pending)
                and counts.pending == 0
                and not closed.partial_attempts,
                "Final arm closure does not bind the complete saved results",
            )
    elif closure_path.exists():
        inputs.read(closure_path)
    for entry in tuple(inputs.files.values()):
        inputs.read(Path(entry.path))
    for label, arm in arms.items():
        require(
            inventories[label]
            == _inventory(arm.output / "attempts", {a.id for a in plans[label].attempts}),
            "Saved attempt inventory changed during projection; use a stable evidence snapshot",
        )
    report = FeedbackReport(
        snapshot_mode=mode,
        totals=summarize([o.row for o in observations]),
        arms=totals,
        groups=groups,
        paired=paired,
        interpretation=(
            "Source correctness uses scheduled slots. Pending and ungraded slots retain their "
            "own statuses. All paired differences are checked minus raw within exact factors. "
            "Java compares compile feedback with the same editing tools. The four legacy languages "
            "compare the combined shell and compile-check environment against file-only editing. "
            "Historical and fresh evidence come from different run periods."
        ),
    )
    output.mkdir(parents=True)
    (output / "report.json").write_text(report.model_dump_json(indent=2) + "\n")
    (output / "attempts.json").write_bytes(
        TypeAdapter(list[ArmObservation]).dump_json(observations, indent=2) + b"\n"
    )
    (output / "inputs.json").write_bytes(
        TypeAdapter(list[InputEvidence]).dump_json(
            sorted(inputs.files.values(), key=lambda entry: entry.path), indent=2
        )
        + b"\n"
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, required=True)
    parser.add_argument("--controller", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--historical", type=Path, default=HISTORICAL)
    parser.add_argument("--partial", action="store_true")
    args = parser.parse_args()
    try:
        report = project(
            args.study,
            args.controller,
            args.output,
            SnapshotMode.PARTIAL if args.partial else SnapshotMode.FINAL,
            args.historical,
        )
    except (OSError, KeyError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(f"{report.snapshot_mode}: {report.totals.recorded}/{report.totals.scheduled} recorded")


if __name__ == "__main__":
    main()
