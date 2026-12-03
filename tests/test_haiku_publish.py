# @feature history
# @feature reporting
# @spec docs/features/history.md
# @spec docs/features/reporting.md
# @boundary Synthetic closed report and archive-audit receipts exercise publication admission.

import json
from pathlib import Path
from typing import Any
from zipfile import ZipFile

import pytest

from langbench.history.nexus import _NexusBundle
from scripts import haiku_publish
from scripts.haiku_analysis import ARMS, Observation, Report, compare, summarize
from scripts.haiku_publish import prepare, publish, sha, validate_final


def observation_rows() -> list[Observation]:
    return [
        Observation.model_validate(
            {
                "arm": arm,
                "id": f"{arm}-{i}",
                "task": f"family-{i}",
                "language": "java",
                "domain": "business",
                "representation": "plain",
                "repetition": 0,
                "status": "completed",
                "recorded": True,
                "graded": True,
                "source_correct": arm == "checked",
                "program_outcome": "exact_success" if arm == "checked" else "wrong_answer",
            }
        )
        for arm in ARMS
        for i in range(600)
    ]


def closed_report() -> Report:
    rows = observation_rows()
    return Report(
        snapshot_mode="final",
        raw_plan_sha256="a" * 64,
        checked_plan_sha256="b" * 64,
        lineage_sha256="c" * 64,
        totals=summarize(rows),
        arms={arm: summarize([r for r in rows if r.arm == arm]) for arm in ARMS},
        groups=(),
        paired=compare(rows),
        interpretation="Synthetic publication fixture.",
    )


def test_final_measurements_keep_arm_denominators_and_unavailable_billing() -> None:
    report = closed_report()
    measurements = validate_final(report)
    assert measurements["outcomes-raw"]["scheduled"] == 600
    assert measurements["outcomes-checked"]["source_correct"] == 600
    assert measurements["resources-raw"]["billed_usd"] is None
    assert measurements["resources-raw"]["scheduled"] == 600
    assert measurements["feedback-contrast"]["scheduled_difference"] == "600/600"
    assert "pairs" not in measurements["feedback-contrast"]


def test_incomplete_report_never_becomes_final_publication() -> None:
    report = closed_report()
    partial = report.model_copy(update={"snapshot_mode": "partial"})
    with pytest.raises(ValueError, match="closed 1,200"):
        validate_final(partial)


def final_files(tmp_path: Path) -> tuple[Path, Path, Path]:
    root, report_dir = tmp_path / "run", tmp_path / "report"
    root.mkdir()
    report_dir.mkdir()
    for arm in ARMS:
        definition = root / arm / "attempts/_definition"
        definition.mkdir(parents=True)
        (root / arm / "plan.json").write_text("{}")
        (definition / "nexus-plan.json").write_text(
            json.dumps(
                {
                    "run_id": arm + "-run",
                    "evidence": "nexus-evidence.zip",
                    "digest": "e" * 64,
                    "byte_size": 0,
                    "occurred_at": "2026-11-22T00:00:00Z",
                }
            )
        )
    (root / "lineage.json").write_text("{}")
    (root / "DRIVER-CLOSED.json").write_text(
        json.dumps(
            {
                "complete": True,
                "all_invocations_closed": True,
                "pending": 0,
                "finished_at": "2026-11-22T00:00:00+00:00",
            }
        )
    )
    (root / "preregistration").mkdir()
    (root / "preregistration/records.json").write_text(
        json.dumps(
            {
                "records": [
                    {"id": "previous-artifact", "body": {"kind": "artifact"}},
                ]
            }
        )
    )
    report = closed_report().model_copy(
        update={
            "raw_plan_sha256": sha(root / "raw/plan.json"),
            "checked_plan_sha256": sha(root / "checked/plan.json"),
            "lineage_sha256": sha(root / "lineage.json"),
        }
    )
    (report_dir / "report.json").write_text(report.model_dump_json())
    (report_dir / "report.md").write_text("A synthetic closed report.")
    (report_dir / "attempts.json").write_text(
        json.dumps([row.model_dump(mode="json") for row in observation_rows()])
    )
    (report_dir / "inputs.json").write_text("[]")
    audit = tmp_path / "audit.json"
    audit.write_text(
        json.dumps(
            {
                "passed": True,
                "logical_slots": 1200,
                "verified_source_results": 1200,
                "exact_archives_verified": 1200,
                "distinct_actual_attempt_ids": 1200,
                "supplemental_artifacts_verified": 2,
                "model_program_calls": 0,
                "report_sha256": sha(report_dir / "report.json"),
                "attempts_sha256": sha(report_dir / "attempts.json"),
                "inputs_sha256": sha(report_dir / "inputs.json"),
                "controller_closure_sha256": sha(root / "DRIVER-CLOSED.json"),
                "lineage_sha256": sha(root / "lineage.json"),
                "audit_source_sha256": sha(
                    haiku_publish.PROJECT / "scripts/haiku_archive_audit.py"
                ),
            }
        )
    )
    return root, report_dir, audit


def test_preparation_requires_exact_independent_audit_before_network(tmp_path: Path) -> None:
    root, report_dir, audit = final_files(tmp_path)
    data = json.loads(audit.read_bytes())
    data["report_sha256"] = "f" * 64
    audit.write_text(json.dumps(data))
    output = tmp_path / "publication"
    with pytest.raises(ValueError, match="archive audit"):
        prepare(report_dir, audit, root, output, tmp_path)
    assert not output.exists()


def test_closed_publication_has_ten_records_and_verifies_readbacks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root, report_dir, audit = final_files(tmp_path)
    output = tmp_path / "publication"
    amendment = root / "scheduling-amendment-001"
    amendment.mkdir()
    (amendment / "original-controller.py").write_text("# original scheduling source\n")
    (amendment / "revised-controller.py").write_text("# amended scheduling source\n")
    (amendment / "amendment.json").write_text('{"workers_per_arm":4}')
    (root / "controller-001-start.json").write_text('{"workers_per_arm":1}')
    (root / "controller-001-closed.json").write_text('{"pending":1000}')
    (root / "launcher.plist").write_text("original launch definition")
    records_path = prepare(report_dir, audit, root, output, tmp_path)
    with ZipFile(output / "evidence.zip") as archive:
        assert (
            archive.read("operations/scheduling-amendment-001/amendment.json")
            == b'{"workers_per_arm":4}'
        )
        assert archive.read("operations/controller-001-start.json") == b'{"workers_per_arm":1}'
        assert archive.read("operations/controller-001-closed.json") == b'{"pending":1000}'
        assert archive.read("operations/launcher.plist") == b"original launch definition"
        assert archive.read("scripts/haiku_run.py")
    records = json.loads(records_path.read_bytes())["records"]
    assert len(records) == 10
    assert sum(record["body"]["kind"] == "measurement" for record in records) == 5
    written: list[Any] = []
    monkeypatch.setattr(_NexusBundle, "record", lambda self: written.extend(self.records))

    def command(project: Path, arguments: list[str], stdin: str | None = None) -> str:
        assert project == tmp_path
        if arguments[0] == "download":
            Path(arguments[2]).write_bytes((output / "evidence.zip").read_bytes())
            return '{"ok":true}'
        assert arguments[0] == "get"
        record = json.loads(json.dumps(next(r for r in records if r["id"] == arguments[1])))
        record["occurred_at"] = record["occurred_at"].replace("+00:00", "Z")
        record["body"]["optional_extra"] = None
        return json.dumps({"ok": True, "record": record})

    monkeypatch.setattr(haiku_publish, "_command", command)
    verification = json.loads(publish(output, tmp_path).read_bytes())
    assert len(written) == 10
    assert verification["records_verified"] == 10 and verification["download_exact"]
    assert verification["model_program_calls"] == 0
