# @feature reporting
# @spec docs/features/reporting.md
# @entrypoint project
# @boundary Closed or explicitly approved saved epochs; pinned legacy calculator decodes rows.
"""Project logical slots across declared source epochs without relabeling observations."""

import argparse
import csv
import hashlib
import itertools
import json
import runpy
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from pydantic import TypeAdapter

from langbench.catalog.models import Language, ProblemDomain, Record, Representation
from langbench.catalog.store import Catalog
from langbench.experiments.continuation import (
    ContinuedSlot,
    FileBinding,
    RetainedSlot,
    load_continuation,
    restoration_starts,
)
from langbench.experiments.plan import Plan
from langbench.experiments.restoration import AttemptRestoration, SavedTool
from langbench.experiments.runner import AttemptResult

CALCULATOR_PATH = Path(__file__).resolve().with_name("domain_analysis.py")
CALCULATOR_SHA256 = "11e395dfdfaa3f3147e2f90c63ae71c25c9588f1c4544291f42404ce636d2517"
AccountingSource = Literal["retained-parent", "child-cumulative", "parent-prefix-pending"]
if TYPE_CHECKING:
    from scripts.domain_analysis import (
        DomainReport,
        DomainSummary,
        FactorSummary,
        InputEvidence,
        Row,
        SavedInputs,
        accounting,
        contrast,
        observe,
        require,
        summarize,
    )
else:
    if hashlib.sha256(CALCULATOR_PATH.read_bytes()).hexdigest() != CALCULATOR_SHA256:
        raise ValueError("Pinned saved-row calculator changed")
    _calculator = runpy.run_path(str(CALCULATOR_PATH))
    DomainReport = _calculator["DomainReport"]
    DomainSummary = _calculator["DomainSummary"]
    FactorSummary = _calculator["FactorSummary"]
    InputEvidence = _calculator["InputEvidence"]
    Row = _calculator["Row"]
    SavedInputs = _calculator["SavedInputs"]
    accounting = _calculator["accounting"]
    contrast = _calculator["contrast"]
    observe = _calculator["observe"]
    require = _calculator["require"]
    summarize = _calculator["summarize"]


class SlotLineage(Record):
    logical_slot_id: str
    child_slot_id: str
    row_id: str
    observation_id: str | None
    role: Literal["retained", "continued", "fresh"]
    source_epoch: Literal["parent", "child"]
    source_plan_sha256: str
    source_harness_digest: str
    accounting_source: AccountingSource
    trace_prefix_requests: int
    request_sha256: str | None
    trace_prefix_sha256: str | None
    retired_response_indices: tuple[int, ...]
    restoration_receipt_sha256: str | None
    parent_started_at: str | None
    resumed_at: str | None
    carried_active_seconds: float
    carried_infrastructure_seconds: float
    repair_gap_seconds: float | None


class SourceLineage(Record):
    schema_version: Literal[1] = 1
    continuation_manifest_sha256: str
    parent_plan_sha256: str
    child_plan_sha256: str
    parent_harness_digest: str
    child_harness_digest: str
    retained: int
    continued: int
    fresh: int
    slots: tuple[SlotLineage, ...]
    clock_note: str


class SavedSnapshot(SavedInputs):
    def read(self, path: Path) -> bytes:
        previous = self.files.get(str(path.resolve()))
        raw = super().read(path)
        require(
            previous is None or self.files[str(path.resolve())] == previous,
            "Saved input changed during projection; use a stable evidence snapshot",
        )
        return raw


def _bind(binding: FileBinding, inputs: SavedInputs) -> None:
    # The public continuation validator has verified these exact bytes already.
    path = str(binding.path.resolve())
    inputs.files[path] = InputEvidence(path=path, sha256=binding.sha256, bytes=binding.bytes)


def _continued(
    row: Row,
    restoration: AttemptRestoration,
    child: Plan,
    results: Path,
    parent_trace: Path,
    inputs: SavedInputs,
) -> tuple[Row, AccountingSource, str | None, str | None, float | None]:
    directory = results / row.id
    trace = directory / "provider.json"
    source: AccountingSource = "parent-prefix-pending"
    if trace.exists():
        # Prefix/receipt comparisons use the same JSON number decoding as the loader.
        # Monetary accounting independently retains the pinned Decimal boundary.
        events = json.loads(inputs.read(trace))
        prefix = list(restoration.provider.trace)
        require(
            isinstance(events, list) and events[: len(prefix)] == prefix,
            "Continued raw trace prefix differs from approved parent history",
        )
        source = "child-cumulative"
    else:
        row = row.model_copy(
            update={
                "accounting": accounting(parent_trace, child.config.models[row.model].model, inputs)
            }
        )
    if row.implementation_seconds is None:
        row = row.model_copy(
            update={
                "implementation_seconds": restoration.implementation_seconds,
                "infrastructure_seconds": restoration.infrastructure_seconds,
            }
        )
    receipt_path = directory / "restoration.json"
    receipt_sha = resumed = None
    gap = None
    if receipt_path.exists():
        receipt = json.loads(inputs.read(receipt_path))
        resumed = receipt.get("resumed_at")
        require(
            isinstance(resumed, str) and receipt == restoration.receipt(child, resumed),
            "Restoration receipt differs from approved context, source or budgets",
        )
        receipt_sha = inputs.files[str(receipt_path.resolve())].sha256
        elapsed = (
            datetime.fromisoformat(resumed.replace("Z", "+00:00"))
            - datetime.fromisoformat(restoration.parent_started_at.replace("Z", "+00:00"))
        ).total_seconds()
        residual = elapsed - restoration.implementation_seconds - restoration.infrastructure_seconds
        gap = residual if residual >= 0 else None
    if row.recorded:
        result = AttemptResult.model_validate(inputs.json(directory / "result.json"))
        require(
            result.turns[: len(restoration.turns)] == restoration.turns
            and result.compilation_checks[: len(restoration.compilation_checks)]
            == restoration.compilation_checks
            and result.implementation_seconds >= restoration.implementation_seconds
            and result.infrastructure_seconds >= restoration.infrastructure_seconds,
            "Continued accepted prefix or consumed clocks were reset",
        )
        require(source == "child-cumulative", "Recorded continuation lacks cumulative trace")
        tools_path = directory / "tools.json"
        tools = (
            TypeAdapter(tuple[SavedTool, ...]).validate_python(inputs.json(tools_path))
            if tools_path.exists()
            else ()
        )
        require(
            tools[: len(restoration.tools)] == restoration.tools,
            "Continued executed tool prefix differs",
        )
        if row.status != "infrastructure_error":
            require(
                receipt_sha is not None and resumed == result.started_at,
                "Recorded continuation lacks its exact restoration receipt",
            )
    return row, source, receipt_sha, resumed, gap


def project(
    plan_path: Path, results: Path, catalog_root: Path, continuation_path: Path, output: Path
) -> DomainReport:
    require(not output.exists(), "Projection output already exists")
    inputs = SavedSnapshot()
    inputs.read(CALCULATOR_PATH)
    plan = Plan.model_validate(inputs.json(plan_path))
    sidecar_sha = hashlib.sha256(inputs.read(continuation_path)).hexdigest()
    plan_sha = inputs.files[str(plan_path.resolve())].sha256
    closure_path = results.parent / "DRIVER-CLOSED.json"
    closure = None
    if closure_path.exists():
        closure = inputs.json(closure_path)
        require(
            closure.get("all_invocations_closed") is True
            and closure.get("recorded_attempt_retries") == 0
            and closure.get("plan_sha256") == plan_sha
            and closure.get("continuation_manifest_sha256") == sidecar_sha,
            "Closed continuation driver bindings differ",
        )
    else:
        approval = (
            inputs.json(results.parent / "partial-analysis-approval.json")
            if (results.parent / "partial-analysis-approval.json").exists()
            else {}
        )
        require(
            approval.get("status") == "ROOT_APPROVED_PARTIAL_CONTINUATION_ANALYSIS"
            and approval.get("plan_sha256") == plan_sha
            and approval.get("continuation_manifest_sha256") == sidecar_sha
            and approval.get("results_path") == str(results.resolve())
            and bool(approval.get("reason")),
            "Closed driver or exact root partial approval required",
        )
    catalog = Catalog(catalog_root)
    manifest = load_continuation(continuation_path, plan, catalog)
    parent = Plan.model_validate(inputs.json(manifest.parent_plan.path))
    for binding in (
        manifest.parent_plan,
        manifest.parent_definition,
        manifest.parent_closure,
        manifest.parent_audit,
        manifest.child_plan,
    ):
        _bind(binding, inputs)
    require(
        len(plan.attempts) == 1920
        and len(manifest.retained) == 443
        and len(manifest.restorations) == 5
        and len(manifest.fresh) == 1472,
        "Expected443 retained,5 continued and1472 fresh logical slots",
    )
    require(
        len(plan.config.models) == 4
        and plan.config.repetitions == 3
        and all(
            sum(task.domain == domain for task in catalog.tasks) == 10 for domain in ProblemDomain
        ),
        "Expected full four-axis domain matrix",
    )
    child_by_id = {attempt.id: attempt for attempt in plan.attempts}
    parent_by_id = {attempt.id: attempt for attempt in parent.attempts}
    starts = restoration_starts(
        manifest, tuple(child_by_id[slot.child_attempt_id] for slot in manifest.restorations)
    )
    for retained_slot in manifest.retained:
        _bind(retained_slot.result, inputs)
        _bind(retained_slot.archive, inputs)
    for continued_slot in manifest.restorations:
        _bind(continued_slot.approval, inputs)
    expected = {
        slot.child_attempt_id for slot in manifest.slots if not isinstance(slot, RetainedSlot)
    }
    for path in results.iterdir() if results.exists() else ():
        if path.is_dir() and path.name != "_definition":
            require(
                path.name in expected,
                "Unexpected or retained child attempt evidence must not be dropped",
            )
    rows, lineage = [], []
    epoch: Literal["parent", "child"]
    source: AccountingSource
    for slot in manifest.slots:
        restoration = None
        receipt_sha = resumed = gap = None
        if isinstance(slot, RetainedSlot):
            selected = parent_by_id[slot.parent_attempt_id]
            row = observe(parent, selected, manifest.parent_directory / "attempts", catalog, inputs)
            epoch, source, source_plan, digest = (
                "parent",
                "retained-parent",
                manifest.parent_plan.sha256,
                parent.harness_digest,
            )
            parent_started = AttemptResult.model_validate(inputs.json(slot.result.path)).started_at
        else:
            selected = child_by_id[slot.child_attempt_id]
            row = observe(plan, selected, results, catalog, inputs)
            epoch, source, source_plan, digest = (
                "child",
                "child-cumulative",
                plan_sha,
                plan.harness_digest,
            )
            parent_started = None
            if isinstance(slot, ContinuedSlot):
                restoration = starts[slot.child_attempt_id]
                # Retain the old inventory after child cumulative accounting replaces the prefix.
                parent_directory = manifest.parent_directory / "attempts" / slot.parent_attempt_id
                for file in restoration.evidence:
                    path = parent_directory / file.path
                    inputs.files[str(path.resolve())] = InputEvidence(
                        path=str(path.resolve()), sha256=file.sha256, bytes=file.bytes
                    )
                row, source, receipt_sha, resumed, gap = _continued(
                    row, restoration, plan, results, parent_directory / "provider.json", inputs
                )
                parent_started = restoration.parent_started_at
        rows.append(row)
        lineage.append(
            SlotLineage(
                logical_slot_id=slot.parent_attempt_id,
                child_slot_id=slot.child_attempt_id,
                row_id=row.id,
                observation_id=row.id if row.recorded else None,
                role=slot.kind,
                source_epoch=epoch,
                source_plan_sha256=source_plan,
                source_harness_digest=digest,
                accounting_source=source,
                trace_prefix_requests=len(restoration.provider.trace) if restoration else 0,
                request_sha256=restoration.request_sha256 if restoration else None,
                trace_prefix_sha256=restoration.trace_prefix_sha256 if restoration else None,
                retired_response_indices=restoration.retired_response_indices
                if restoration
                else (),
                restoration_receipt_sha256=receipt_sha,
                parent_started_at=parent_started,
                resumed_at=resumed,
                carried_active_seconds=restoration.implementation_seconds if restoration else 0,
                carried_infrastructure_seconds=restoration.infrastructure_seconds
                if restoration
                else 0,
                repair_gap_seconds=gap,
            )
        )
    totals = summarize(rows)
    if closure is not None:
        require(
            (closure.get("scheduled"), closure.get("recorded"), closure.get("pending"))
            == (1920, totals.recorded, totals.pending),
            "Closed logical population differs",
        )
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
        and {len(group) for group in grouped.values()} == {30}
        and len(cells) == 640
        and {len(group) for group in cells.values()} == {3},
        "Four-axis logical population is incomplete",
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
        plan_sha256=plan_sha,
        totals=totals,
        groups=tuple(
            FactorSummary(
                model=m, domain=d, language=lang, representation=rep, statistics=summarize(values)
            )
            for (m, d, lang, rep), values in sorted(grouped.items())
        ),
        task_cells=tuple(
            FactorSummary(
                model=m,
                domain=d,
                language=lang,
                representation=rep,
                task=task,
                statistics=summarize(values),
            )
            for (m, d, lang, rep, task), values in sorted(cells.items())
        ),
        domains=tuple(
            DomainSummary(domain=domain, statistics=summarize(values))
            for domain, values in sorted(domains.items())
        ),
        paired=tuple(pairs),
        interpretation=(
            "One 1920-slot logical population across explicitly different source epochs. "
            "Retained outcomes keep actual parent IDs, statuses and grades; continued/fresh "
            "slots use child IDs. Accounting uses retained parent traces plus child cumulative "
            "traces, with parent pending prefixes counted once until child traces exist. "
            "Active/infrastructure clocks are cumulative consumed work, not wall time; "
            "operator repair gaps are disclosed in source-lineage.json. Domain aggregates "
            "are descriptive and unrelated tasks are never paired. Available-grade/normal "
            "completion selection and related repetitions/checks limit comparisons. "
            "No significance, universal language ranking, equal compute or single unchanged "
            "harness claim. No model, program or grader executed."
        ),
    )
    sources = SourceLineage(
        continuation_manifest_sha256=sidecar_sha,
        parent_plan_sha256=manifest.parent_plan.sha256,
        child_plan_sha256=plan_sha,
        parent_harness_digest=parent.harness_digest,
        child_harness_digest=plan.harness_digest,
        retained=443,
        continued=5,
        fresh=1472,
        slots=tuple(lineage),
        clock_note=(
            "Repair gap is (new resume timestamp-old attempt start)-carried active/"
            "infrastructure durations; negative/unavailable residuals are null. It is an "
            "approximate caller-clock residual, not a physical snapshot or summed "
            "implementation time. In-flight partial clocks expose only saved consumed "
            "prefixes; current unsaved work is unavailable."
        ),
    )
    output.mkdir(parents=True)
    (output / "report.json").write_text(report.model_dump_json(indent=2) + "\n")
    (output / "attempts.json").write_text(
        "[" + ",".join(row.model_dump_json() for row in rows) + "]\n"
    )
    (output / "source-lineage.json").write_text(sources.model_dump_json(indent=2) + "\n")
    with (output / "attempts.csv").open("w", newline="") as stream:
        records = [row.model_dump(mode="json") for row in rows]
        writer = csv.DictWriter(stream, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(
            {
                key: json.dumps(value) if isinstance(value, dict) else value
                for key, value in row.items()
            }
            for row in records
        )
    text = [
        "# Combined logical continuation results",
        "",
        report.interpretation,
        "",
        f"Scheduled 1920; recorded {totals.recorded}; pending {totals.pending}. "
        "Retained 443; continued 5; fresh 1472.",
        f"Source correct {totals.source_correct}; normally completed correct "
        f"{totals.normal_correct}; graded {totals.graded}.",
        f"Reported charge subtotal ${totals.reported_charge_subtotal}; "
        f"unavailable request charges {totals.unavailable_request_charges}.",
        "",
        "| Model | Domain | Language | Representation | Correct/scheduled | Graded | Pending |",
        "| --- | --- | --- | --- | ---: | ---: | ---: |",
    ]
    text.extend(
        f"|{group.model}|{group.domain}|{group.language}|{group.representation}|{group.statistics.source_correct}/{group.statistics.scheduled}|{group.statistics.graded}|{group.statistics.pending}|"
        for group in report.groups
    )
    (output / "report.md").write_text("\n".join(text) + "\n")
    origin = dict(
        source=dict(
            path=str(Path(__file__).resolve()),
            sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            bytes=Path(__file__).stat().st_size,
        ),
        calculator_sha256=CALCULATOR_SHA256,
        continuation_manifest_sha256=sidecar_sha,
        parent_plan_sha256=manifest.parent_plan.sha256,
        child_plan_sha256=plan_sha,
        source_lineage_sha256=hashlib.sha256(
            (output / "source-lineage.json").read_bytes()
        ).hexdigest(),
        inputs=[item.model_dump(mode="json") for _, item in sorted(inputs.files.items())],
        outputs=[
            dict(
                path=path.name,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                bytes=path.stat().st_size,
            )
            for path in sorted(output.iterdir())
        ],
        model_program_grader_or_nexus_calls=0,
    )
    (output / "manifest.json").write_text(json.dumps(origin, indent=2) + "\n")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("plan", "results", "catalog", "continuation", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    project(args.plan, args.results, args.catalog, args.continuation, args.output)


if __name__ == "__main__":
    main()
