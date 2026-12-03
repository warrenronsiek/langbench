# @feature history
# @feature reporting
# @spec docs/features/history.md
# @spec docs/features/reporting.md
# @entrypoint prepare
# @entrypoint publish
# @boundary Closed typed rows and independent archive receipts gate immutable Nexus records.
"""Prepare final source-control aggregates; publish only by an explicit separate invocation."""

import argparse
import hashlib
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Literal
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from pydantic import BaseModel, JsonValue, TypeAdapter

from langbench.catalog.models import Record
from langbench.experiments.plan import Plan
from langbench.history.nexus import PlanRegistration, _command, _NexusBundle
from scripts.domain_analysis import InputEvidence, require
from scripts.source_control_analysis import Group, Observation, Report, paired, summarize
from scripts.source_control_audit import Verification
from scripts.source_control_prereg import Preparation, _contains, verify_download
from scripts.source_control_run import Closure, Release, Study, sha

PROJECT = Path(__file__).resolve().parents[1]
ROWS = TypeAdapter(list[Observation])
OBJECT = TypeAdapter(dict[str, JsonValue])
Metric = Literal["outcomes", "resources", "feedback-contrast", "source-contrast"]
FACTORS = (
    ("model",),
    ("population", "feedback"),
    ("model", "domain", "language", "representation", "feedback"),
    ("task", "model", "language", "representation", "feedback"),
)
OUTCOMES = {
    "scheduled",
    "recorded",
    "graded",
    "pending",
    "source_correct",
    "normal_completed",
    "normal_correct",
    "statuses",
    "program_outcomes",
    "compilation_checks",
    "failed_compilation_checks",
}


class Aggregate(Record):
    role: str
    metric: Metric
    subject: str
    inputs: tuple[str, ...]
    value: dict[str, JsonValue]


class CapturedRecord(BaseModel):
    lifecycle: "Lifecycle | None" = None
    id: str
    title: str
    occurred_at: datetime
    body: dict[str, JsonValue]


class Frontier(BaseModel):
    id: str
    state: str


class Lifecycle(BaseModel):
    initial_state: str
    frontiers: tuple[Frontier, ...]
    truncated: bool


class Reply(BaseModel):
    record: CapturedRecord


class RecordFile(BaseModel):
    records: tuple[CapturedRecord, ...]


class Prepared(Record):
    evidence_sha256: str
    records_sha256: str
    closure_time: str
    run_ids: dict[str, str]
    artifact_id: str
    source_inputs: tuple[InputEvidence, ...]


def validate_report(report: Report, rows: list[Observation]) -> None:
    require(
        report.snapshot_mode == "final"
        and len(rows) == len({r.id for r in rows}) == 6000
        and all(r.recorded for r in rows),
        "Publication requires 6000 closed scheduled observations",
    )
    expected_groups: list[Group] = []
    for factors in FACTORS:
        groups: dict[tuple[str, ...], list[Observation]] = defaultdict(list)
        for row in rows:
            groups[tuple(str(getattr(row, factor)) for factor in factors)].append(row)
        expected_groups.extend(
            Group(dimensions=dict(zip(factors, key, strict=True)), statistics=summarize(group))
            for key, group in sorted(groups.items())
        )
    labels = {r.arm for r in rows}
    require(
        len(labels) == 8
        and report.totals == summarize(rows)
        and report.arms
        == {label: summarize([r for r in rows if r.arm == label]) for label in labels}
        and report.groups == tuple(expected_groups)
        and report.contrasts
        == (
            paired(rows, "feedback", "raw", "checked"),
            paired(rows, "source", "plain", "no-implementation"),
            paired(rows, "source", "golfed", "no-implementation"),
        ),
        "Final report differs from its exact observation table",
    )
    require(
        sorted(c.scheduled_pairs for c in report.contrasts) == [1500, 1500, 3000],
        "Final paired populations differ from the declared study",
    )


def aggregate_values(report: Report, rows: list[Observation]) -> tuple[Aggregate, ...]:
    values = []
    for label, statistics in report.arms.items():
        data = statistics.model_dump(mode="json")
        for metric in ("outcomes", "resources"):
            selected = {
                key: value
                for key, value in data.items()
                if (
                    key in OUTCOMES
                    if metric == "outcomes"
                    else key not in OUTCOMES or key in ("scheduled", "recorded", "pending")
                )
            }
            values.append(
                Aggregate(
                    role=f"{metric}-{label}",
                    metric=metric,
                    subject=label,
                    inputs=(label,),
                    value=selected,
                )
            )
    for population in ("cs-existing", "no-implementation"):
        for transport in ("openrouter", "haiku"):
            selected_rows = [
                r for r in rows if r.population == population and r.transport == transport
            ]
            contrast = paired(selected_rows, "feedback", "raw", "checked")
            labels = tuple(
                f"{population}-{feedback}-{transport}" for feedback in ("raw", "checked")
            )
            values.append(
                Aggregate(
                    role=f"feedback-{population}-{transport}",
                    metric="feedback-contrast",
                    subject=labels[1],
                    inputs=labels,
                    value=contrast.model_dump(mode="json", exclude={"pairs"}),
                )
            )
    for feedback in ("raw", "checked"):
        for transport in ("openrouter", "haiku"):
            selected_rows = [r for r in rows if r.feedback == feedback and r.transport == transport]
            labels = (
                f"cs-existing-{feedback}-{transport}",
                f"no-implementation-{feedback}-{transport}",
            )
            for source in ("plain", "golfed"):
                contrast = paired(selected_rows, "source", source, "no-implementation")
                values.append(
                    Aggregate(
                        role=f"source-{source}-{feedback}-{transport}",
                        metric="source-contrast",
                        subject=labels[1],
                        inputs=labels,
                        value=contrast.model_dump(mode="json", exclude={"pairs"}),
                    )
                )
    return tuple(values)


def _definitions(study: Study, release: Release, rows: list[Observation]) -> dict[str, str]:
    run_ids = {}
    by_id = {row.id: row for row in rows}
    scheduled = set()
    for arm in study.arms:
        plan = Plan.model_validate_json(arm.plan.read_bytes())
        definition = PlanRegistration.model_validate_json(arm.definition.read_bytes())
        require(
            sha(arm.plan) == release.arms[arm.label].plan_sha256
            and sha(arm.definition) == release.arms[arm.label].definition_sha256,
            "Released arm or definition changed",
        )
        run_ids[arm.label] = definition.run_id
        for attempt in plan.attempts:
            row = by_id[attempt.id]
            require(
                (
                    row.arm,
                    row.population,
                    row.transport,
                    row.model,
                    row.repetition,
                    row.domain,
                    f"{row.task}/{row.language}/{row.representation}",
                    row.feedback,
                )
                == (
                    arm.label,
                    arm.population,
                    arm.transport,
                    attempt.model,
                    attempt.repetition,
                    attempt.domain,
                    attempt.variant,
                    "raw" if plan.config.completion == "model-stop" else "checked",
                ),
                "Observation coordinate differs from its frozen plan",
            )
            scheduled.add(attempt.id)
    require(
        scheduled == by_id.keys() and len(run_ids) == len(set(run_ids.values())) == 8,
        "Frozen plans and report identities differ",
    )
    return run_ids


def prepare(root: Path, report_dir: Path, audit_path: Path, output: Path, project: Path) -> Path:
    report_path, rows_path, inputs_path = (
        report_dir / name for name in ("report.json", "attempts.json", "inputs.json")
    )
    study_path, release_path, closure_path = (
        root / name for name in ("study.json", "release.json", "DRIVER-CLOSED.json")
    )
    report = Report.model_validate_json(report_path.read_bytes())
    rows = ROWS.validate_json(rows_path.read_bytes())
    validate_report(report, rows)
    study = Study.model_validate_json(study_path.read_bytes())
    release = Release.model_validate_json(release_path.read_bytes())
    closure = Closure.model_validate_json(closure_path.read_bytes())
    audit = Verification.model_validate_json(audit_path.read_bytes())
    bindings = {
        "report_sha256": report_path,
        "attempts_sha256": rows_path,
        "inputs_sha256": inputs_path,
        "controller_closure_sha256": closure_path,
        "study_sha256": study_path,
        "release_sha256": release_path,
        "audit_source_sha256": PROJECT / "scripts/source_control_audit.py",
    }
    require(
        audit.mode == "final"
        and audit.pending == audit.ungraded_recorded == 0
        and (
            audit.recorded,
            audit.graded,
            audit.selected_observations,
            audit.verified_source_results,
            audit.exact_archives_verified,
            audit.distinct_actual_attempt_ids,
        )
        == (6000,) * 6
        and all(getattr(audit, key) == sha(path) for key, path in bindings.items())
        and audit.selection_sha256 is None,
        "Independent archive audit does not bind the complete final inputs",
    )
    require(
        {(Path(item.path).resolve(), item.sha256, item.bytes) for item in audit.input_bindings}
        == {(path.resolve(), sha(path), path.stat().st_size) for path in bindings.values()},
        "Independent archive audit input inventory differs",
    )
    require(
        closure.complete
        and closure.all_invocations_closed
        and not closure.errors
        and not closure.spend_stop
        and not closure.pending
        and closure.scheduled == closure.recorded == closure.archived == 6000
        and all(not p.partial_attempts for p in closure.arms.values())
        and closure.study_sha256 == sha(study_path)
        and closure.release_sha256 == sha(release_path),
        "Controller is not completely closed",
    )
    for binding in audit.input_bindings:
        path = Path(binding.path)
        require(
            path.stat().st_size == binding.bytes and sha(path) == binding.sha256,
            "Independent audit input changed",
        )
    run_ids = _definitions(study, release, rows)
    require(
        {d.arm: d.run_id for d in audit.definitions} == run_ids
        and len(audit.definitions) == 8
        and len(audit.observations) == 6000
        and {
            r.attempt_id: (r.arm, r.result_sha256, r.source_sha256, r.graded)
            for r in audit.observations
        }
        == {r.id: (r.arm, r.result_sha256, r.source_sha256, r.graded) for r in rows},
        "Archive audit observation or run population differs",
    )
    preparation = Preparation.model_validate_json((root / "preparation.json").read_bytes())
    require(preparation.study.sha256 == sha(study_path), "Preregistered study changed")
    prereg = RecordFile.model_validate_json((root / "preregistration/records.json").read_bytes())
    proof = OBJECT.validate_json((root / "preregistration/verification.json").read_bytes())
    require(
        proof.get("passed") is True
        and proof.get("download_exact") is True
        and proof.get("release_sha256") == sha(release_path)
        and proof.get("records_sha256") == sha(root / "preregistration/records.json")
        and proof.get("artifact_sha256") == sha(root / "preregistration/evidence.zip"),
        "Preregistration proof differs from the final release",
    )
    prior_publication_ids: list[str] = []
    for directory in (root / "pilot-publication", *sorted(root.glob("auxiliary-dependencies-*"))):
        records_path = directory / "records.json"
        if not records_path.is_file():
            continue
        prior_records = RecordFile.model_validate_json(records_path.read_bytes()).records
        prior_proof = OBJECT.validate_json((directory / "verification.json").read_bytes())
        require(
            prior_proof.get("passed") is True
            and prior_proof.get("download_exact") is True
            and prior_proof.get("records_sha256") == sha(records_path)
            and prior_proof.get("artifact_sha256") == sha(directory / "evidence.zip")
            and prior_proof.get("record_ids") == [r.id for r in prior_records],
            "Prior publication proof differs from its recorded evidence",
        )
        prior_publication_ids.extend(record.id for record in prior_records)
    members = {f"report/{path.name}": path for path in (report_path, rows_path, inputs_path)}
    for name in ("report.md", "business-secondary.json", "narrative-inputs.json"):
        if (report_dir / name).exists():
            members["report/" + name] = report_dir / name
    members.update(
        {
            "audit/verification.json": audit_path,
            **{
                f"execution/{p.name}": p
                for p in (
                    study_path,
                    release_path,
                    closure_path,
                    root / "preparation.json",
                    root / "pilot-selection.json",
                )
            },
            **{
                f"preregistration/{name}": root / "preregistration" / name
                for name in ("records.json", "verification.json", "evidence.zip")
            },
        }
    )
    for arm in study.arms:
        members[f"definitions/{arm.label}-plan.json"] = arm.plan
        members[f"definitions/{arm.label}-registration.json"] = arm.definition
    for name in (
        "__init__.py",
        "source_control_publish.py",
        "source_control_audit.py",
        "source_control_analysis.py",
        "source_control_matrix.py",
        "source_control_run.py",
        "source_control_prereg.py",
        "source_control_catalog.py",
        "source_control_report.py",
        "domain_run.py",
        "feedback_run.py",
        "domain_analysis.py",
        "continuation_analysis.py",
        "haiku_analysis.py",
        "haiku_archive_audit.py",
        "haiku_feedback_matrix.py",
        "feedback_analysis.py",
    ):
        members["scripts/" + name] = PROJECT / "scripts" / name
    for name in (
        "pilot-admission.json",
        "pilot-audit/pilot-context-verification.json",
        "pilot-archive-audit/verification.json",
        "pilot-publication/records.json",
        "pilot-publication/verification.json",
        "pilot-publication/evidence.zip",
        "pilot-publication/input-manifest.json",
        "pilot-publication/publication-version-receipt.json",
        "pilot-publication/publication-scope-correction.json",
        "pilot-publication/publish.py",
    ):
        if (root / name).is_file():
            members["operations/" + name] = root / name
    for pattern in (
        "controller-*-start.json",
        "controller-*-closed.json",
        "*launcher*.plist",
        "*launch*.sh",
        "scheduling-amendment-*/**/*",
        "recovery-*/**/*",
        "auxiliary-dependencies-*/snapshot.json",
        "auxiliary-dependencies-*/evidence.zip",
        "auxiliary-dependencies-*/records.json",
        "auxiliary-dependencies-*/verification.json",
        "auxiliary-dependencies-*/input-manifest.json",
        "auxiliary-dependencies-*/publication.py",
        "auxiliary-dependencies-*/record-*.readback.json",
    ):
        for path in root.glob(pattern):
            if path.is_file():
                members["operations/" + str(path.relative_to(root))] = path
    if (PROJECT / "docs/source-control-v1.md").exists():
        members["docs/source-control-v1.md"] = PROJECT / "docs/source-control-v1.md"
    inventory = tuple(
        InputEvidence(path=str(path.resolve()), sha256=sha(path), bytes=path.stat().st_size)
        for _, path in sorted(members.items())
    )
    output.mkdir(parents=True, exist_ok=False)
    evidence = output / "evidence.zip"
    with ZipFile(evidence, "x", compression=ZIP_DEFLATED) as archive:
        for (name, path), binding in zip(sorted(members.items()), inventory, strict=True):
            raw = path.read_bytes()
            require(
                len(raw) == binding.bytes and hashlib.sha256(raw).hexdigest() == binding.sha256,
                "Publication source changed while packaging",
            )
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            archive.writestr(info, raw)
        archive.writestr(
            "member-inventory.json",
            json.dumps(
                [
                    {**item.model_dump(), "member": name}
                    for (name, _), item in zip(sorted(members.items()), inventory, strict=True)
                ],
                indent=2,
            ),
        )
    bundle = _NexusBundle(evidence, "Final source-control study", closure.finished_at, project)
    artifact = bundle.add(
        "evidence",
        {
            "kind": "artifact",
            "media_type": "application/zip",
            "digest": bundle.digest,
            "byte_size": len(bundle.content),
            "backings": [{"kind": "stored_blob", "digest": bundle.digest}],
        },
    )
    change = bundle.add(
        "report-change",
        {
            "kind": "change",
            "motivation": {
                "state": "recorded",
                "reason": "user_requirement",
                "provenance": "contemporaneous",
                "problem": (
                    "The corrected CS and no-implementation matrix requires completed "
                    "aggregate evidence linked to its original frozen observations."
                ),
                "expected_behavior": (
                    "Preserve all 6000 coordinates and report matched compiler-feedback and"
                    " fresh-CS implementation-source contrasts."
                ),
                "rationale": (
                    "Retain the prior public-example overlap review, corrected grading "
                    "fixtures, preregistered motivation, exact deltas, and explicit "
                    "accounting availability."
                ),
            },
            "evidence": [
                {"kind": "record", "id": identifier}
                for identifier in (
                    artifact,
                    *preparation.parent_records,
                    *(r.id for r in prereg.records),
                    *prior_publication_ids,
                    *run_ids.values(),
                )
            ],
        },
    )
    descriptions = {
        "outcomes": (
            "Scheduled, recorded, graded, correctness, outcome, and compiler-check counts "
            "per exact planned arm."
        ),
        "resources": (
            "API reported fees and unavailable counters; CLI estimates stay separate from "
            "unavailable billed USD. Recorded clocks span administrative scheduling limits "
            "and exclude provider waits according to the frozen runner."
        ),
        "feedback-contrast": (
            "Raw versus checked on matched model, task, language, representation and "
            "repetition coordinates, grouped by source population and transport."
        ),
        "source-contrast": (
            "Fresh CS plain or golfed source versus no implementation, paired by model, "
            "task, language, feedback and repetition. Business historical baselines are "
            "excluded; twenty authored families limit generalization."
        ),
    }
    metrics = {
        name: bundle.add(
            "metric-" + name,
            {
                "kind": "metric",
                "identity": "langbench/source-control-" + name,
                "change_id": change,
                "name": name,
                "description": description,
                "unit": "JSON counts, decimal strings and explicit availability",
                "value_format": "JSON",
                "calculation": {
                    "description": description,
                    "source_artifacts": [artifact],
                    "population": (
                        "The exact 6000 newly scheduled observations in eight frozen plans."
                        " API arms contain 1200 and Haiku arms 300 observations each; each "
                        "source contrast uses only fresh CS."
                    ),
                    "aggregation": (
                        "Exact typed row counts and sums; full pair IDs and all factor "
                        "cells remain in the archived report."
                    ),
                    "exclusions": (
                        "No scheduled observation is dropped; business historical results "
                        "are outside this new population."
                    ),
                    "missing_data": (
                        "Retain ungraded and unavailable counters. Known fee and estimate "
                        "subtotals never establish complete billing."
                    ),
                },
            },
        )
        for name, description in descriptions.items()
    }
    for value in aggregate_values(report, rows):
        data = {
            **value.value,
            "saved_report_sha256": sha(report_path),
            "saved_rows_sha256": sha(rows_path),
            "report_member": "report/report.json",
            "rows_member": "report/attempts.json",
        }
        bundle.add(
            "measurement-" + value.role,
            {
                "kind": "measurement",
                "metric_id": metrics[value.metric],
                "subject": {"scope": "run", "id": run_ids[value.subject]},
                "value": {"storage": "inline", "text": json.dumps(data, sort_keys=True)},
                "inputs": [run_ids[label] for label in value.inputs],
                "evidence": [artifact],
                "replaces": None,
                "explanation": (
                    "Computed from the independently archive-audited final row table; no "
                    "attempt or grade is replaced."
                ),
            },
        )
    records_path = output / "records.json"
    records_path.write_text(
        json.dumps({"format_version": 1, "records": bundle.records}, indent=2) + "\n"
    )
    (output / "prepared.json").write_text(
        Prepared(
            evidence_sha256=bundle.digest,
            records_sha256=sha(records_path),
            closure_time=closure.finished_at,
            run_ids=run_ids,
            artifact_id=artifact,
            source_inputs=inventory,
        ).model_dump_json(indent=2)
        + "\n"
    )
    return records_path


def _readback(records: tuple[CapturedRecord, ...], output: Path, project: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    for expected in records:
        raw = _command(project, ["get", expected.id])
        actual = Reply.model_validate_json(raw).record
        require(
            (actual.id, actual.title, actual.occurred_at)
            == (expected.id, expected.title, expected.occurred_at)
            and _contains(expected.body, actual.body),
            "Published record readback differs",
        )
        (output / (expected.id + ".json")).write_text(raw)


def publish(output: Path, project: Path) -> Path:
    prepared = Prepared.model_validate_json((output / "prepared.json").read_bytes())
    evidence, records_path = output / "evidence.zip", output / "records.json"
    require(
        sha(evidence) == prepared.evidence_sha256 and sha(records_path) == prepared.records_sha256,
        "Prepared publication changed",
    )
    for binding in prepared.source_inputs:
        path = Path(binding.path)
        require(
            path.stat().st_size == binding.bytes and sha(path) == binding.sha256,
            "Publication source changed after preparation",
        )
    records = RecordFile.model_validate_json(records_path.read_bytes()).records
    bundle = _NexusBundle(evidence, "Final source-control study", prepared.closure_time, project)
    bundle.records = [record.model_dump(mode="json", exclude={"lifecycle"}) for record in records]
    bundle.record()
    verify_download(project, evidence, output / "downloaded-evidence.zip")
    _readback(records, output / "readbacks", project)
    (output / "aggregate-verification.json").write_text(
        json.dumps(
            {
                "passed": True,
                "download_exact": True,
                "records_verified": len(records),
                "evidence_sha256": sha(evidence),
                "records_sha256": sha(records_path),
            },
            indent=2,
        )
    )
    lifecycle = _NexusBundle(evidence, "Final source-control study", prepared.closure_time, project)
    for label, run_id in prepared.run_ids.items():
        lifecycle.add(
            label + "-completed",
            {
                "kind": "lifecycle",
                "subject": {"scope": "run", "id": run_id},
                "state": "completed",
                "previous_id": None,
                "artifacts": [prepared.artifact_id],
            },
        )
    lifecycle_path = output / "lifecycle-records.json"
    lifecycle_path.write_text(
        json.dumps({"format_version": 1, "records": lifecycle.records}, indent=2) + "\n"
    )
    lifecycle.record()
    completed = RecordFile.model_validate_json(lifecycle_path.read_bytes()).records
    _readback(completed, output / "readbacks", project)
    frontiers = {}
    for record in completed:
        subject = OBJECT.validate_python(record.body["subject"])
        run_id = str(subject["id"])
        raw = _command(project, ["get", run_id])
        reply = Reply.model_validate_json(raw)
        require(
            reply.record.id == run_id
            and reply.record.lifecycle is not None
            and not reply.record.lifecycle.truncated
            and reply.record.lifecycle.initial_state == "planned"
            and [(f.id, f.state) for f in reply.record.lifecycle.frontiers]
            == [(record.id, "completed")],
            "Run completion frontier differs",
        )
        (output / "readbacks" / (run_id + ".json")).write_text(raw)
        assert reply.record.lifecycle is not None
        frontiers[run_id] = reply.record.lifecycle.model_dump(mode="json")
    verification = output / "verification.json"
    verification.write_text(
        json.dumps(
            {
                "passed": True,
                "download_exact": True,
                "evidence_sha256": prepared.evidence_sha256,
                "records_sha256": prepared.records_sha256,
                "aggregate_records_verified": len(records),
                "lifecycle_records_verified": len(completed),
                "record_ids": [record.id for record in (*records, *completed)],
                "run_lifecycles": frontiers,
                "model_program_calls": 0,
            },
            indent=2,
        )
        + "\n"
    )
    return verification


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--audit", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    if args.publish:
        print(publish(args.output, args.project))
    else:
        if args.root is None or args.report is None or args.audit is None:
            parser.error("Preparation requires --root, --report and --audit")
        print(prepare(args.root, args.report, args.audit, args.output, args.project))


if __name__ == "__main__":
    main()
