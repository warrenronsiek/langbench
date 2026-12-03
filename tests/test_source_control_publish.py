# @feature history
# @feature reporting
# @spec docs/features/history.md
# @spec docs/features/reporting.md
# @boundary Synthetic closed outcomes exercise publication gates without providers or Nexus.
import json
import subprocess
from pathlib import Path
from typing import Any
from zipfile import ZipFile

import pytest

from langbench.catalog.store import Catalog
from langbench.experiments.continuation import FileBinding
from langbench.experiments.plan import freeze
from langbench.history.nexus import _NexusBundle
from scripts import source_control_publish
from scripts.source_control_analysis import Group, Observation, Report, paired, summarize
from scripts.source_control_matrix import configurations
from scripts.source_control_prereg import Preparation
from scripts.source_control_publish import (
    Prepared,
    aggregate_values,
    prepare,
    publish,
    validate_report,
)
from scripts.source_control_run import Arm, ArmRelease, Closure, Progress, Release, Study, sha


def closed_rows() -> list[Observation]:
    catalog = Catalog(Path("catalogs/source-control-v1"))
    rows = []
    for arm in configurations(catalog):
        plan = freeze(arm.config, catalog, "sha256:synthetic")
        for attempt in plan.attempts:
            variant = catalog.variant(attempt.variant)
            task = catalog.task(variant.task)
            rows.append(
                Observation.model_validate(
                    dict(
                        id=attempt.id,
                        arm=arm.label,
                        population=arm.population,
                        transport=arm.transport,
                        feedback="raw" if plan.config.completion == "model-stop" else "checked",
                        model=attempt.model,
                        task=task.id,
                        domain=task.domain,
                        language=variant.language,
                        representation=variant.representation,
                        repetition=attempt.repetition,
                        recorded=True,
                        graded=True,
                        status="completed",
                        source_correct=attempt.repetition != 2,
                        program_outcome="exact_success"
                        if attempt.repetition != 2
                        else "wrong_answer",
                    )
                )
            )
    return rows


def closed_report(rows: list[Observation]) -> Report:
    groups: list[Group] = []
    for factors in (
        ("model",),
        ("population", "feedback"),
        ("model", "domain", "language", "representation", "feedback"),
        ("task", "model", "language", "representation", "feedback"),
    ):
        values: dict[tuple[str, ...], list[Observation]] = {}
        for row in rows:
            values.setdefault(tuple(str(getattr(row, f)) for f in factors), []).append(row)
        groups.extend(
            Group(dimensions=dict(zip(factors, key, strict=True)), statistics=summarize(value))
            for key, value in sorted(values.items())
        )
    return Report(
        snapshot_mode="final",
        totals=summarize(rows),
        arms={
            label: summarize([r for r in rows if r.arm == label])
            for label in sorted({r.arm for r in rows})
        },
        groups=tuple(groups),
        contrasts=(
            paired(rows, "feedback", "raw", "checked"),
            paired(rows, "source", "plain", "no-implementation"),
            paired(rows, "source", "golfed", "no-implementation"),
        ),
        interpretation="Synthetic fixture",
    )


def test_aggregate_denominators_preserve_fresh_cs_and_separate_billing() -> None:
    rows = closed_rows()
    report = closed_report(rows)
    validate_report(report, rows)
    values = aggregate_values(report, rows)
    assert len(values) == 28
    assert sum(v.metric == "outcomes" for v in values) == 8
    assert sum(v.metric == "feedback-contrast" for v in values) == 4
    assert sum(v.metric == "source-contrast" for v in values) == 8
    assert {v.value["scheduled_pairs"] for v in values if v.metric == "source-contrast"} == {
        150,
        600,
    }
    assert all("pairs" not in v.value for v in values)
    assert all(v.value["cli_billed_usd"] is None for v in values if v.metric == "resources")


def test_rederivation_rejects_changed_counts_and_missing_cells() -> None:
    rows = closed_rows()
    report = closed_report(rows)
    changed = report.model_copy(
        update={"totals": report.totals.model_copy(update={"source_correct": 0})}
    )
    with pytest.raises(ValueError, match="observation table"):
        validate_report(changed, rows)
    with pytest.raises(ValueError, match="observation table"):
        validate_report(report.model_copy(update={"groups": ()}), rows)


@pytest.mark.parametrize("alter_body", (False, True))
def test_empty_stdout_download_and_all_readbacks_precede_completed_lifecycles(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, alter_body: bool
) -> None:
    output = tmp_path / "publication"
    output.mkdir()
    evidence = output / "evidence.zip"
    evidence.write_bytes(b"exact synthetic archive bytes")
    bundle = _NexusBundle(evidence, "Final source-control study", "2026-11-22T00:00:00Z", tmp_path)
    artifact = bundle.add("evidence", {"kind": "artifact", "digest": bundle.digest})
    for index in range(33):
        bundle.add(f"metric-{index}", {"kind": "metric", "identity": str(index)})
    records_path = output / "records.json"
    records_path.write_text(json.dumps({"records": bundle.records}))
    run_ids = {f"arm-{index}": f"run-{index}" for index in range(8)}
    (output / "prepared.json").write_text(
        Prepared(
            evidence_sha256=sha(evidence),
            records_sha256=sha(records_path),
            closure_time="2026-11-22T00:00:00Z",
            run_ids=run_ids,
            artifact_id=artifact,
            source_inputs=(),
        ).model_dump_json()
    )
    stored: dict[str, Any] = {}
    reads: list[str] = []
    writes: list[int] = []

    def record(self: _NexusBundle) -> None:
        if writes:
            assert len(reads) == 34 and (output / "aggregate-verification.json").exists()
            assert all(
                isinstance(body := value["body"], dict) and body.get("kind") == "lifecycle"
                for value in self.records
            )
        writes.append(len(self.records))
        stored.update({str(value["id"]): value for value in self.records})

    monkeypatch.setattr(_NexusBundle, "record", record)

    def download(command: list[str], **_: object) -> subprocess.CompletedProcess[str]:
        assert command[:3] == ["nexus", "eval", "download"]
        Path(command[4]).write_bytes(evidence.read_bytes())
        return subprocess.CompletedProcess(command, 0, stdout="", stderr="")

    monkeypatch.setattr(subprocess, "run", download)

    def get(project: Path, arguments: list[str], stdin: str | None = None) -> str:
        assert project == tmp_path and arguments[0] == "get"
        identifier = arguments[1]
        if identifier in stored:
            reads.append(identifier)
            actual = json.loads(json.dumps(stored[identifier]))
            actual["body"]["service_added_null"] = None
            if alter_body and actual["body"]["kind"] == "artifact":
                actual["body"]["digest"] = "incorrect digest"
        else:
            completed = next(
                value
                for value in stored.values()
                if value["body"].get("subject", {}).get("id") == identifier
            )
            actual = {
                "id": identifier,
                "title": "Original planned run",
                "occurred_at": "2026-11-22T00:00:00Z",
                "body": {"kind": "run", "state": "planned"},
                "lifecycle": {
                    "initial_state": "planned",
                    "truncated": False,
                    "frontiers": [{"id": completed["id"], "state": "completed"}],
                },
            }
        return json.dumps({"ok": True, "record": actual})

    monkeypatch.setattr(source_control_publish, "_command", get)
    if alter_body:
        with pytest.raises(ValueError, match="readback differs"):
            publish(output, tmp_path)
        assert writes == [34]
        assert not (output / "lifecycle-records.json").exists()
        return
    verification = json.loads(publish(output, tmp_path).read_bytes())
    assert writes == [34, 8]
    assert len(reads) == 42
    assert verification["download_exact"] and verification["aggregate_records_verified"] == 34
    assert verification["lifecycle_records_verified"] == len(verification["run_lifecycles"]) == 8


def final_files(tmp_path: Path) -> tuple[Path, Path, Path]:
    root, report_dir = tmp_path / "run", tmp_path / "report"
    root.mkdir()
    report_dir.mkdir()
    catalog = Catalog(Path("catalogs/source-control-v1"))
    rows = [
        r.model_copy(update={"result_sha256": "a" * 64, "source_sha256": "b" * 64})
        for r in closed_rows()
    ]
    arms = []
    definitions = []
    for configured in configurations(catalog):
        label = configured.label
        output = root / label
        definition_path = output / "attempts/_definition/nexus-plan.json"
        definition_path.parent.mkdir(parents=True)
        plan = freeze(configured.config, catalog, "sha256:synthetic")
        plan_path = output / "plan.json"
        plan_path.write_text(plan.model_dump_json())
        definition_path.write_text(
            json.dumps(
                dict(
                    run_id=label + "-run",
                    evidence="definition.zip",
                    digest="d" * 64,
                    byte_size=0,
                    occurred_at="2026-11-22T00:00:00Z",
                )
            )
        )
        arms.append(
            Arm(
                label=label,
                population=configured.population,
                transport=configured.transport,
                plan=plan_path,
                output=output,
                definition=definition_path,
            )
        )
        definitions.append(
            dict(
                arm=label,
                run_id=label + "-run",
                artifact_id=label + "-artifact",
                artifact_sha256="d" * 64,
                plan_sha256=sha(plan_path),
                catalog_digest=plan.catalog_digest,
                harness_digest=plan.harness_digest,
                members=0,
            )
        )
    study_path, release_path, closure_path = (
        root / name for name in ("study.json", "release.json", "DRIVER-CLOSED.json")
    )
    study = Study(
        catalog=catalog.root,
        arms=tuple(arms),
        baseline=root / "baseline.json",
        runtime=root / "runtime.json",
    )
    study_path.write_text(study.model_dump_json())
    release = Release(
        passed=True,
        study_sha256=sha(study_path),
        controller_sha256="c" * 64,
        matrix_sha256="c" * 64,
        analysis_sha256="c" * 64,
        monitor_sha256="c" * 64,
        guard_sha256="c" * 64,
        baseline_sha256="c" * 64,
        runtime_sha256="c" * 64,
        spend_prefix_bytes=0,
        spend_prefix_sha256="c" * 64,
        arms={
            arm.label: ArmRelease(plan_sha256=sha(arm.plan), definition_sha256=sha(arm.definition))
            for arm in arms
        },
    )
    release_path.write_text(release.model_dump_json())
    progress = {
        arm.label: Progress(
            scheduled=len([r for r in rows if r.arm == arm.label]),
            recorded=len([r for r in rows if r.arm == arm.label]),
            pending=0,
            archived=len([r for r in rows if r.arm == arm.label]),
            partial_attempts=(),
            statuses={"completed": len([r for r in rows if r.arm == arm.label])},
        )
        for arm in arms
    }
    closure_path.write_text(
        Closure(
            study_sha256=sha(study_path),
            release_sha256=sha(release_path),
            controller_sha256="c" * 64,
            finished_at="2026-11-22T00:00:00Z",
            scheduled=6000,
            recorded=6000,
            pending=0,
            archived=6000,
            drained=False,
            errors=(),
            spend_stop=None,
            key_usage_delta_usd=None,
            arms=progress,
            complete=True,
        ).model_dump_json()
    )
    (root / "pilot-selection.json").write_text("[]")
    (root / "preparation.json").write_text(
        Preparation(
            occurred_at="2026-11-22T00:00:00Z",
            study=FileBinding.capture(study_path),
            inputs=(),
            parent_records=("parent-artifact", "parent-change"),
            parent_artifact_sha256="e" * 64,
        ).model_dump_json()
    )
    prereg = root / "preregistration"
    prereg.mkdir()
    (prereg / "evidence.zip").write_bytes(b"synthetic preregistration archive")
    (prereg / "records.json").write_text(
        json.dumps(
            {
                "records": [
                    dict(
                        id="prereg-" + kind,
                        title="Preregistration " + kind,
                        occurred_at="2026-11-22T00:00:00Z",
                        body={"kind": kind},
                    )
                    for kind in ("artifact", "change")
                ]
            }
        )
    )
    (prereg / "verification.json").write_text(
        json.dumps(
            dict(
                passed=True,
                download_exact=True,
                release_sha256=sha(release_path),
                records_sha256=sha(prereg / "records.json"),
                artifact_sha256=sha(prereg / "evidence.zip"),
            )
        )
    )
    (report_dir / "report.json").write_text(closed_report(rows).model_dump_json())
    (report_dir / "attempts.json").write_text(json.dumps([r.model_dump(mode="json") for r in rows]))
    (report_dir / "inputs.json").write_text("[]")
    audit_path = tmp_path / "audit.json"
    audit_path.write_text(
        json.dumps(
            dict(
                passed=True,
                mode="final",
                finished_at="2026-11-22T00:00:00Z",
                recorded=6000,
                graded=6000,
                pending=0,
                ungraded_recorded=0,
                selected_observations=6000,
                verified_source_results=6000,
                exact_archives_verified=6000,
                distinct_actual_attempt_ids=6000,
                report_sha256=sha(report_dir / "report.json"),
                attempts_sha256=sha(report_dir / "attempts.json"),
                inputs_sha256=sha(report_dir / "inputs.json"),
                controller_closure_sha256=sha(closure_path),
                study_sha256=sha(study_path),
                release_sha256=sha(release_path),
                audit_source_sha256=sha(
                    source_control_publish.PROJECT / "scripts/source_control_audit.py"
                ),
                selection_sha256=None,
                input_bindings=[
                    dict(path=str(path.resolve()), sha256=sha(path), bytes=path.stat().st_size)
                    for path in (
                        study_path,
                        release_path,
                        closure_path,
                        report_dir / "report.json",
                        report_dir / "attempts.json",
                        report_dir / "inputs.json",
                        source_control_publish.PROJECT / "scripts/source_control_audit.py",
                    )
                ],
                definitions=definitions,
                observations=[
                    dict(
                        attempt_id=r.id,
                        arm=r.arm,
                        run_id="observation-" + r.id,
                        artifact_id="artifact-" + r.id,
                        artifact_digest="f" * 64,
                        definition_artifact_id="definition-" + r.arm,
                        result_sha256=r.result_sha256,
                        source_sha256=r.source_sha256,
                        graded=True,
                        captured_files=0,
                    )
                    for r in rows
                ],
            )
        )
    )
    return root, report_dir, audit_path


def test_full_preparation_is_local_bounded_and_audit_gated(tmp_path: Path) -> None:
    root, report_dir, audit = final_files(tmp_path)
    data = json.loads(audit.read_bytes())
    data["report_sha256"] = "f" * 64
    audit.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="archive audit"):
        prepare(root, report_dir, audit, tmp_path / "rejected", tmp_path)
    assert not (tmp_path / "rejected").exists()
    data["report_sha256"] = sha(report_dir / "report.json")
    audit.write_text(json.dumps(data))
    (root / "pilot-publication").mkdir()
    pilot_records = root / "pilot-publication/records.json"
    pilot_archive = root / "pilot-publication/evidence.zip"
    pilot_records.write_text(
        json.dumps(
            {
                "records": [
                    dict(
                        id="pilot-" + kind,
                        title="Pilot " + kind,
                        occurred_at="2026-11-22T00:00:00Z",
                        body={"kind": kind},
                    )
                    for kind in ("artifact", "change")
                ]
            }
        )
    )
    pilot_archive.write_bytes(b"exact published pilot evidence")
    (root / "pilot-publication/verification.json").write_text(
        json.dumps(
            dict(
                passed=True,
                download_exact=True,
                records_sha256=sha(pilot_records),
                artifact_sha256=sha(pilot_archive),
                record_ids=["pilot-artifact", "pilot-change"],
            )
        )
    )
    (root / "pilot-admission.json").write_text('{"retained_terminal_pilot":20}')
    (root / "pilot-audit").mkdir()
    (root / "pilot-audit/pilot-context-verification.json").write_text('{"passed":true}')
    (root / "pilot-archive-audit").mkdir()
    (root / "pilot-archive-audit/verification.json").write_text('{"passed":true}')
    auxiliary = root / "auxiliary-dependencies-001"
    auxiliary.mkdir()
    (auxiliary / "evidence.zip").write_bytes(b"postlaunch source snapshot")
    (auxiliary / "records.json").write_text(pilot_records.read_text().replace("pilot-", "aux-"))
    (auxiliary / "snapshot.json").write_text('{"phase":"postlaunch"}')
    (auxiliary / "verification.json").write_text(
        json.dumps(
            dict(
                passed=True,
                download_exact=True,
                records_sha256=sha(auxiliary / "records.json"),
                artifact_sha256=sha(auxiliary / "evidence.zip"),
                record_ids=["aux-artifact", "aux-change"],
            )
        )
    )
    for name, content in {
        "report.md": "Human report",
        "business-secondary.json": "[]",
        "narrative-inputs.json": '{"inputs":[]}',
    }.items():
        (report_dir / name).write_text(content)
    recovery = root / "recovery-001" / "checkpoints" / "interrupted"
    recovery.mkdir(parents=True)
    (recovery / "provider.json").write_text('[{"request":"saved pending request"}]')
    (recovery.parent.parent / "amendment.json").write_text(
        '{"reason":"provider interruption","original_budget_preserved":true}'
    )
    records_path = prepare(root, report_dir, audit, tmp_path / "prepared", tmp_path)
    records = json.loads(records_path.read_bytes())["records"]
    assert len(records) == 34
    assert all(len(json.dumps(record).encode()) < 65536 for record in records)
    assert sum(record["body"]["kind"] == "measurement" for record in records) == 28
    assert not any(record["body"]["kind"] in ("run", "attempt", "lifecycle") for record in records)
    change = next(record["body"] for record in records if record["body"]["kind"] == "change")
    assert {"kind": "record", "id": "pilot-change"} in change["evidence"]
    assert {"kind": "record", "id": "aux-change"} in change["evidence"]
    with ZipFile(tmp_path / "prepared/evidence.zip") as archive:
        for path in recovery.parent.parent.rglob("*"):
            if path.is_file():
                assert (
                    archive.read("operations/" + str(path.relative_to(root))) == path.read_bytes()
                )
        for name in ("report.md", "business-secondary.json", "narrative-inputs.json"):
            assert archive.read("report/" + name) == (report_dir / name).read_bytes()
        for name in (
            "pilot-admission.json",
            "pilot-audit/pilot-context-verification.json",
            "pilot-archive-audit/verification.json",
            "pilot-publication/verification.json",
        ):
            assert archive.read("operations/" + name) == (root / name).read_bytes()
        assert (
            archive.read("operations/auxiliary-dependencies-001/snapshot.json")
            == (auxiliary / "snapshot.json").read_bytes()
        )
        for name in (
            "__init__.py",
            "source_control_report.py",
            "domain_analysis.py",
            "continuation_analysis.py",
            "haiku_analysis.py",
            "haiku_archive_audit.py",
            "haiku_feedback_matrix.py",
            "feedback_analysis.py",
        ):
            assert (
                archive.read("scripts/" + name)
                == (source_control_publish.PROJECT / "scripts" / name).read_bytes()
            )
