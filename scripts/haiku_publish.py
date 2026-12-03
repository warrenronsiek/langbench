# @feature history
# @feature reporting
# @spec docs/features/history.md
# @spec docs/features/reporting.md
# @entrypoint prepare
# @entrypoint publish
# @boundary Nexus bundles and independently audited report files cross the publication boundary.
"""Prepare, then explicitly publish a closed Haiku report and five aggregate observations."""

import argparse
import hashlib
import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from pydantic import BaseModel, ConfigDict, JsonValue, TypeAdapter

from langbench.history.nexus import PlanRegistration, _command, _NexusBundle
from scripts.haiku_analysis import ARMS, Observation, Report, compare, summarize

PROJECT = Path(__file__).resolve().parents[1]
ROW_LIST = TypeAdapter(list[Observation])
JSON_OBJECT = TypeAdapter(dict[str, JsonValue])
OUTCOMES = (
    "scheduled",
    "recorded",
    "pending",
    "graded",
    "source_correct",
    "normal_completed",
    "normal_correct",
    "statuses",
    "program_outcomes",
    "compilation_checks",
    "failed_compilation_checks",
)


class PreregistrationRecord(BaseModel):
    id: str
    body: dict[str, JsonValue]


class Preregistration(BaseModel):
    records: tuple[PreregistrationRecord, ...]


class CapturedRecord(BaseModel):
    id: str
    title: str
    occurred_at: datetime
    body: dict[str, JsonValue]


class CapturedReply(BaseModel):
    record: CapturedRecord


class ArchiveAudit(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    passed: bool
    logical_slots: int
    verified_source_results: int
    exact_archives_verified: int
    distinct_actual_attempt_ids: int
    supplemental_artifacts_verified: int
    report_sha256: str
    attempts_sha256: str
    inputs_sha256: str
    controller_closure_sha256: str
    lineage_sha256: str
    audit_source_sha256: str
    model_program_calls: int


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_final(report: Report) -> dict[str, dict[str, JsonValue]]:
    if (
        report.snapshot_mode != "final"
        or report.totals.scheduled != 1200
        or report.totals.recorded != 1200
        or report.totals.graded != 1200
        or report.totals.pending
        or set(report.arms) != {"raw", "checked"}
        or any(s.scheduled != 600 or s.recorded != 600 or s.pending for s in report.arms.values())
    ):
        raise ValueError(
            "Publication requires the closed 1,200-slot report with both 600-slot arms"
        )
    values: dict[str, dict[str, JsonValue]] = {}
    for arm, statistics in report.arms.items():
        data = statistics.model_dump(mode="json")
        values[f"outcomes-{arm}"] = {key: data[key] for key in OUTCOMES}
        values[f"resources-{arm}"] = {
            key: value
            for key, value in data.items()
            if key not in OUTCOMES or key in ("scheduled", "recorded", "pending")
        }
    contrast = next(c for c in report.paired if c.scope == "all")
    if contrast.statistics.scheduled_pairs != 600 or contrast.statistics.unavailable_pairs:
        raise ValueError("Publication requires all 600 feedback pairs")
    values["feedback-contrast"] = contrast.model_dump(mode="json", exclude={"pairs"})
    return values


def prepare(report_dir: Path, audit_path: Path, root: Path, output: Path, project: Path) -> Path:
    report_path = report_dir / "report.json"
    rows_path, inputs_path = report_dir / "attempts.json", report_dir / "inputs.json"
    closure_path, lineage_path = root / "DRIVER-CLOSED.json", root / "lineage.json"
    report = Report.model_validate_json(report_path.read_bytes())
    values = validate_final(report)
    rows = ROW_LIST.validate_json(rows_path.read_bytes())
    if (
        len(rows) != 1200
        or len({row.id for row in rows}) != 1200
        or report.totals != summarize(rows)
        or report.paired != compare(rows)
        or any(
            report.arms[arm] != summarize([row for row in rows if row.arm == arm]) for arm in ARMS
        )
    ):
        raise ValueError("Final report does not match its exact observation table")
    for arm in ARMS:
        arm_rows = [row for row in rows if row.arm == arm]
        values[f"outcomes-{arm}"]["source_harness_epochs"] = dict(
            Counter(row.source_harness_digest or "unavailable" for row in arm_rows)
        )
        values[f"outcomes-{arm}"]["retained_observations"] = sum(
            row.source_epoch == "parent-retained" for row in arm_rows
        )
    audit = ArchiveAudit.model_validate_json(audit_path.read_bytes())
    audit_source = PROJECT / "scripts/haiku_archive_audit.py"
    if (
        not audit.passed
        or audit.model_program_calls
        or (
            audit.logical_slots,
            audit.verified_source_results,
            audit.exact_archives_verified,
            audit.distinct_actual_attempt_ids,
            audit.supplemental_artifacts_verified,
        )
        != (1200, 1200, 1200, 1200, 2)
        or audit.report_sha256 != sha(report_path)
        or audit.attempts_sha256 != sha(rows_path)
        or audit.inputs_sha256 != sha(inputs_path)
        or audit.controller_closure_sha256 != sha(closure_path)
        or audit.lineage_sha256 != sha(lineage_path)
        or audit.audit_source_sha256 != sha(audit_source)
        or report.lineage_sha256 != sha(lineage_path)
    ):
        raise ValueError("Independent archive audit does not bind the final inputs")
    closure = JSON_OBJECT.validate_json(closure_path.read_bytes())
    if (
        not closure.get("complete")
        or not closure.get("all_invocations_closed")
        or closure.get("pending")
    ):
        raise ValueError("Controller is not completely closed")
    plans = {arm: root / arm / "plan.json" for arm in ARMS}
    if report.raw_plan_sha256 != sha(plans["raw"]) or report.checked_plan_sha256 != sha(
        plans["checked"]
    ):
        raise ValueError("Report plan identities differ")
    definitions = {
        arm: PlanRegistration.model_validate_json(
            (root / arm / "attempts/_definition/nexus-plan.json").read_bytes()
        )
        for arm in ARMS
    }
    members = {
        "report/" + name: report_dir / name
        for name in ("report.json", "report.md", "attempts.json", "inputs.json")
    }
    members.update(
        {
            "audit/verification.json": audit_path,
            "execution/DRIVER-CLOSED.json": closure_path,
            "execution/lineage.json": lineage_path,
            **{f"execution/{arm}-plan.json": path for arm, path in plans.items()},
            **{
                name: PROJECT / name
                for name in (
                    "scripts/haiku_publish.py",
                    "scripts/haiku_run.py",
                    "scripts/haiku_analysis.py",
                    "scripts/haiku_archive_audit.py",
                    "scripts/haiku_feedback_matrix.py",
                    "scripts/continuation_analysis.py",
                    "scripts/domain_analysis.py",
                )
            },
        }
    )
    members.update(
        {
            "operations/" + str(path.relative_to(root)): path
            for pattern in (
                "scheduling-amendment-*/**/*",
                "controller-*-start.json",
                "controller-*-closed.json",
                "*launcher*.plist",
            )
            for path in root.glob(pattern)
            if path.is_file()
        }
    )
    occurred_at = str(closure["finished_at"])
    prereg = Preregistration.model_validate_json(
        (root / "preregistration/records.json").read_bytes()
    )
    prior = [
        record.id for record in prereg.records if record.body.get("kind") in ("artifact", "change")
    ]
    for operation in sorted(root.glob("scheduling-amendment-*/records.json")):
        amendment = Preregistration.model_validate_json(operation.read_bytes())
        prior.extend(
            record.id
            for record in amendment.records
            if record.body.get("kind") in ("artifact", "change")
        )
    output.mkdir(parents=True, exist_ok=False)
    evidence = output / "evidence.zip"
    inventory = [
        {
            "path": str(path.resolve()),
            "member": name,
            "sha256": sha(path),
            "bytes": path.stat().st_size,
        }
        for name, path in sorted(members.items())
    ]
    with ZipFile(evidence, "x", compression=ZIP_DEFLATED) as archive:
        for name, path in sorted(members.items()):
            archive.write(path, name)
        archive.writestr("member-inventory.json", json.dumps(inventory, indent=2))
    bundle = _NexusBundle(evidence, "Final Haiku feedback companion", occurred_at, project)
    artifact = bundle.add(
        "evidence",
        {
            "kind": "artifact",
            "media_type": "application/zip",
            "byte_size": len(bundle.content),
            "digest": bundle.digest,
            "backings": [{"kind": "stored_blob", "digest": bundle.digest}],
        },
    )
    run_ids = {arm: definition.run_id for arm, definition in definitions.items()}
    change = bundle.add(
        "report-change",
        {
            "kind": "change",
            "motivation": {
                "state": "recorded",
                "reason": "user_requirement",
                "provenance": "contemporaneous",
                "problem": (
                    "The completed Haiku matrix needs cohort-level observations "
                    "linked to its exact source epochs and supplementary grades."
                ),
                "expected_behavior": (
                    "Expose both 600-coordinate arms and their paired contrast "
                    "with complete report and independent archive-audit evidence."
                ),
                "rationale": (
                    "Aggregate saved observations while preserving their actual "
                    "attempt IDs, source lineage, grading history, and unavailable "
                    "billing."
                ),
            },
            "evidence": [
                {"kind": "record", "id": identifier}
                for identifier in (artifact, *prior, *run_ids.values())
            ],
        },
    )
    descriptions = {
        "outcomes": (
            "Exact scheduled, recorded, graded, correctness, status, "
            "outcome and compiler-check counts."
        ),
        "resources": (
            "Aggregate CLI requests, reported tokens, time, estimates, and "
            "explicit missing usage. Billed USD stays unavailable. Attempt time sums span "
            "the worker limits declared in archived scheduling amendments and session receipts."
        ),
        "feedback-contrast": (
            "Checked minus raw on all 600 matched coordinates. Full pair "
            "identities remain in the archived report."
        ),
    }
    metrics = {}
    for name, description in descriptions.items():
        metrics[name] = bundle.add(
            "metric-" + name,
            {
                "kind": "metric",
                "identity": "langbench/haiku-cohort-" + name,
                "change_id": change,
                "name": name,
                "description": description,
                "unit": "JSON counts, decimal strings and explicit availability",
                "value_format": "JSON",
                "calculation": {
                    "description": description,
                    "source_artifacts": [artifact],
                    "population": (
                        "Each exact 600-coordinate arm, or their 600 matched pairs, "
                        "including retained observations from four source epochs and "
                        "both supplementary grades as declared in lineage.json."
                    ),
                    "aggregation": (
                        "The archived report and observation table define exact counts "
                        "and sums. Diagnostics remain separate."
                    ),
                    "exclusions": (
                        "No scheduled coordinate is omitted. Diagnostic candidates are "
                        "outside the scheduled population."
                    ),
                    "missing_data": (
                        "Preserve nulls and unavailable counters. CLI dollar estimates "
                        "do not establish billed USD."
                    ),
                },
            },
        )
    for name, value in values.items():
        value["saved_tables"] = {
            "report_member": "report/report.json",
            "report_sha256": sha(report_path),
            "rows_member": "report/attempts.json",
            "rows_sha256": sha(rows_path),
            "lineage_member": "execution/lineage.json",
            "lineage_sha256": sha(lineage_path),
        }
        arm = "raw" if name.endswith("-raw") else "checked"
        metric_name = name.removesuffix("-" + arm) if name != "feedback-contrast" else name
        bundle.add(
            "measurement-" + name,
            {
                "kind": "measurement",
                "metric_id": metrics[metric_name],
                "subject": {"scope": "run", "id": run_ids[arm]},
                "value": {"storage": "inline", "text": json.dumps(value, sort_keys=True)},
                "inputs": list(run_ids.values()),
                "evidence": [artifact],
                "replaces": None,
                "explanation": (
                    "Read from the independently audited final saved report. "
                    "Original per-attempt records, source epochs and supplementary "
                    "grades retain their IDs."
                ),
            },
        )
    records_path = output / "records.json"
    records_path.write_text(
        json.dumps({"format_version": 1, "records": bundle.records}, indent=2) + "\n"
    )
    (output / "prepared.json").write_text(
        json.dumps(
            {
                "evidence_sha256": bundle.digest,
                "records_sha256": sha(records_path),
                "record_ids": [record["id"] for record in bundle.records],
                "source_inputs": inventory,
            },
            indent=2,
        )
        + "\n"
    )
    return records_path


def _contains(expected: JsonValue, actual: JsonValue) -> bool:
    if isinstance(expected, dict):
        return isinstance(actual, dict) and all(
            key in actual and _contains(value, actual[key]) for key, value in expected.items()
        )
    if isinstance(expected, list):
        return (
            isinstance(actual, list)
            and len(expected) == len(actual)
            and all(_contains(left, right) for left, right in zip(expected, actual, strict=True))
        )
    return expected == actual


def publish(output: Path, project: Path) -> Path:
    prepared = json.loads((output / "prepared.json").read_bytes())
    records_path, evidence = output / "records.json", output / "evidence.zip"
    if (
        sha(records_path) != prepared["records_sha256"]
        or sha(evidence) != prepared["evidence_sha256"]
    ):
        raise ValueError("Prepared publication changed")
    for item in prepared["source_inputs"]:
        if sha(Path(item["path"])) != item["sha256"]:
            raise ValueError("Publication source changed after preparation")
    records = json.loads(records_path.read_bytes())["records"]
    bundle = _NexusBundle(
        evidence, "Final Haiku feedback companion", str(records[0]["occurred_at"]), project
    )
    bundle.records = records
    bundle.record()
    downloaded = output / "downloaded-evidence.zip"
    if not downloaded.exists():
        _command(project, ["download", bundle.digest, str(downloaded.resolve())])
    if downloaded.read_bytes() != evidence.read_bytes():
        raise ValueError("Published archive readback differs")
    for record in records:
        reply = _command(project, ["get", record["id"]])
        captured = CapturedReply.model_validate_json(reply).record
        if (
            captured.id != record["id"]
            or captured.title != record["title"]
            or captured.occurred_at != datetime.fromisoformat(str(record["occurred_at"]))
            or not _contains(record["body"], captured.body)
        ):
            raise ValueError("Published record readback differs")
        (output / (str(record["id"]) + ".readback.json")).write_text(reply)
    verification = output / "verification.json"
    verification.write_text(
        json.dumps(
            {
                "passed": True,
                "download_exact": True,
                "evidence_sha256": bundle.digest,
                "records_sha256": sha(records_path),
                "record_ids": prepared["record_ids"],
                "records_verified": len(records),
                "model_program_calls": 0,
            },
            indent=2,
        )
        + "\n"
    )
    return verification


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--audit", type=Path)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    if args.publish:
        print(publish(args.output, args.project))
    else:
        if args.report is None or args.audit is None or args.root is None:
            parser.error("Preparation requires --report, --audit, and --root")
        print(prepare(args.report, args.audit, args.root, args.output, args.project))


if __name__ == "__main__":
    main()
