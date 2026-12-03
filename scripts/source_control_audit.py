# @feature history
# @spec docs/features/history.md
# @entrypoint audit
# @boundary Nexus readbacks, report inputs and ZIPs are decoded without execution or publication.
"""Independently verify registered source-control definitions and observation deltas."""

import argparse
import hashlib
import json
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from typing import Literal
from zipfile import BadZipFile, ZipFile

from pydantic import BaseModel, Field, TypeAdapter

from langbench.catalog.models import Record
from langbench.experiments.plan import harness_evidence_files
from langbench.experiments.runner import AttemptResult
from langbench.history.nexus import PlanRegistration
from scripts.domain_analysis import InputEvidence, require
from scripts.haiku_archive_audit import Reply, StoredRecord
from scripts.source_control_analysis import Observation, Report, summarize
from scripts.source_control_run import Closure, LoadedArm, load_release, sha

Mode = Literal["pilot", "final"]


class Backing(BaseModel):
    kind: str
    digest: str


class Artifact(BaseModel):
    kind: Literal["artifact"]
    digest: str = Field(pattern="^[0-9a-f]{64}$")
    byte_size: int = Field(ge=0)
    media_type: Literal["application/zip"]
    backings: tuple[Backing, ...]


class DefinitionLink(PlanRegistration):
    artifact_id: str


class RunMarker(Record):
    run_id: str


class DefinitionReceipt(Record):
    arm: str
    run_id: str
    artifact_id: str
    artifact_sha256: str
    plan_sha256: str
    catalog_digest: str
    harness_digest: str
    members: int
    download_exact: Literal[True] = True
    crc_passed: Literal[True] = True


class ObservationReceipt(Record):
    attempt_id: str
    arm: str
    run_id: str
    artifact_id: str
    artifact_digest: str
    definition_artifact_id: str
    result_sha256: str
    source_sha256: str | None
    graded: bool
    captured_files: int
    download_exact: Literal[True] = True
    crc_passed: Literal[True] = True


class Verification(Record):
    passed: Literal[True] = True
    mode: Mode
    finished_at: str
    logical_slots: Literal[6000] = 6000
    scheduled: Literal[6000] = 6000
    recorded: int
    graded: int
    pending: int
    ungraded_recorded: int
    selected_observations: int
    verified_source_results: int
    exact_archives_verified: int
    distinct_actual_attempt_ids: int
    shared_definitions_verified: Literal[8] = 8
    report_sha256: str
    attempts_sha256: str
    inputs_sha256: str
    controller_closure_sha256: str
    study_sha256: str
    release_sha256: str
    audit_source_sha256: str
    selection_sha256: str | None
    input_bindings: tuple[InputEvidence, ...]
    observations: tuple[ObservationReceipt, ...]
    definitions: tuple[DefinitionReceipt, ...]
    model_program_calls: Literal[0] = 0
    nexus_writes: Literal[0] = 0


def get_record(identifier: str, output: Path, project: Path) -> StoredRecord:
    completed = subprocess.run(
        ["nexus", "eval", "get", identifier],
        cwd=project,
        capture_output=True,
        check=True,
        timeout=60,
    )
    record = Reply.model_validate_json(completed.stdout).record
    require(record.id == identifier, "Nexus returned a different record identity")
    output.mkdir(parents=True, exist_ok=True)
    (output / (identifier + ".json")).write_bytes(completed.stdout)
    return record


def download(identifier: str, local: Path, output: Path, project: Path) -> Path:
    """Read metadata and fetch a new blob even when this audit has a previous download."""
    record = get_record(identifier, output / "records", project)
    artifact = Artifact.model_validate(record.body)
    require(
        identifier == f"langbench-{artifact.digest[:24]}-evidence"
        and local.stat().st_size == artifact.byte_size
        and sha(local) == artifact.digest
        and any(b.kind == "stored_blob" and b.digest == artifact.digest for b in artifact.backings),
        "Artifact metadata, backing or local digest differs",
    )
    if shutil.disk_usage(output).free < 5 * 1024**3:
        raise RuntimeError("Archive audit has less than 5 GiB free disk space")
    with TemporaryDirectory(prefix="fresh-", dir=output) as temporary:
        fresh = Path(temporary) / "evidence.zip"
        subprocess.run(
            ["nexus", "eval", "download", artifact.digest, str(fresh)],
            cwd=project,
            capture_output=True,
            check=True,
            timeout=120,
        )
        require(
            fresh.stat().st_size == artifact.byte_size
            and sha(fresh) == artifact.digest
            and fresh.read_bytes() == local.read_bytes(),
            "Fresh downloaded blob differs from local artifact bytes",
        )
        saved = output / (artifact.digest + ".zip")
        fresh.replace(saved)
    return saved


def members(path: Path) -> dict[str, bytes]:
    try:
        with ZipFile(path) as archive:
            names = archive.namelist()
            require(len(names) == len(set(names)), "Duplicate ZIP members")
            require(
                not any(
                    not name
                    or PurePosixPath(name).is_absolute()
                    or ".." in PurePosixPath(name).parts
                    or "\\" in name
                    or name.endswith("/")
                    or name != PurePosixPath(name).as_posix()
                    or info.external_attr >> 16 & 0o170000 == 0o120000
                    for name, info in zip(names, archive.infolist(), strict=True)
                ),
                "ZIP contains an unsafe path or symlink",
            )
            require(archive.testzip() is None, "ZIP failed its CRC check")
            return {name: archive.read(name) for name in names}
    except BadZipFile:
        raise ValueError("ZIP failed its CRC check") from None


def captured_files(directory: Path) -> dict[str, bytes]:
    """Independent inventory of the publication contract, excluding later archive markers."""
    paths = [
        directory / name
        for name in (
            "result.json",
            "submission.txt",
            "provider.json",
            "tools.json",
            "turns.json",
            "prompt.txt",
            "compilation-checks.json",
            "restoration.json",
        )
    ]
    for parent, names in (
        ("compilation", ("source.txt", "build.json")),
        (
            "revisions",
            ("prompt.txt", "source.txt", "source.sha256", "public-grade.json", "edits.json"),
        ),
    ):
        for revision in (directory / parent).glob("*"):
            if revision.is_dir() and revision.name.isdecimal():
                paths.extend(revision / name for name in names)
    require(not any(p.is_symlink() for p in paths), "Captured evidence contains a symlink")
    return {
        "attempt/" + str(p.relative_to(directory)): p.read_bytes() for p in paths if p.is_file()
    }


def verify_delta_zip(
    path: Path,
    directory: Path,
    registration: PlanRegistration,
    result_sha256: str,
    source_sha256: str | None,
) -> int:
    archived = members(path)
    captured = captured_files(directory)
    require(
        archived.keys() == captured.keys() | {"definition.json"}, "Delta member inventory differs"
    )
    expected = DefinitionLink(
        **registration.model_dump(),
        artifact_id=f"langbench-{registration.digest[:24]}-evidence",
    )
    require(
        DefinitionLink.model_validate_json(archived["definition.json"]) == expected,
        "Delta definition link differs from its registered parent",
    )
    require(
        all(archived[name] == raw for name, raw in captured.items()),
        "Archived captured evidence differs from local bytes",
    )
    require(
        hashlib.sha256(archived["attempt/result.json"]).hexdigest() == result_sha256,
        "Archived result differs from its report binding",
    )
    require(
        source_sha256 is None
        or "attempt/submission.txt" in archived
        and hashlib.sha256(archived["attempt/submission.txt"]).hexdigest() == source_sha256,
        "Archived source differs from its report binding",
    )
    return len(captured)


def validate_population(
    report: Report,
    rows: tuple[Observation, ...],
    closure: Closure,
    mode: Mode,
    selection: tuple[str, ...],
) -> tuple[Observation, ...]:
    require(
        len(rows) == len({r.id for r in rows}) == closure.scheduled == 6000
        and summarize(list(rows)) == report.totals
        and report.totals.recorded == closure.recorded
        and report.totals.pending == closure.pending
        and closure.all_invocations_closed
        and not any(p.partial_attempts for p in closure.arms.values()),
        "Report, saved rows and closed population counts differ",
    )
    if mode == "final":
        require(
            not selection
            and report.snapshot_mode == "final"
            and closure.complete
            and closure.pending == 0
            and not closure.errors
            and closure.spend_stop is None
            and closure.recorded == closure.archived == 6000
            and all(r.recorded for r in rows),
            "A complete final 6000-observation report and closure are required",
        )
        return rows
    selected = tuple(row for row in rows if row.id in selection)
    require(
        report.snapshot_mode == "partial"
        and len(selection) == len(set(selection)) == 20
        and len(selected) == 20
        and all(r.recorded for r in selected)
        and closure.archived == closure.recorded,
        "Pilot selection requires twenty recorded archived original identities",
    )
    return selected


def verify_definition(
    arm: LoadedArm,
    output: Path,
    project: Path,
) -> tuple[DefinitionReceipt, PlanRegistration]:
    registration = PlanRegistration.model_validate_json(arm.spec.definition.read_bytes())
    prefix = f"langbench-{registration.digest[:24]}"
    require(registration.run_id == prefix + "-run", "Registered parent run identity differs")
    local = arm.spec.definition.parent / registration.evidence
    require(local.stat().st_size == registration.byte_size, "Registered parent size differs")
    downloaded = download(prefix + "-evidence", local, output / "definitions", project)
    archived = members(downloaded)
    expected = {
        "plan.json": arm.plan.model_dump_json(indent=2).encode(),
        "registration.json": json.dumps(
            {"occurred_at": registration.occurred_at}, sort_keys=True
        ).encode(),
        **harness_evidence_files(),
        **{
            "tasks/" + str(p.relative_to(arm.catalog.root)): p.read_bytes()
            for p in arm.catalog.root.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts
        },
    }
    require(
        archived == expected, "Shared definition plan/catalog/harness bytes or inventory differ"
    )
    run = get_record(registration.run_id, output / "records", project)
    require(
        run.body.get("kind") == "run" and run.body.get("state") == "planned",
        "Registered parent is not a planned Nexus run",
    )
    return DefinitionReceipt(
        arm=arm.spec.label,
        run_id=registration.run_id,
        artifact_id=prefix + "-evidence",
        artifact_sha256=registration.digest,
        plan_sha256=sha(arm.spec.plan),
        catalog_digest=arm.plan.catalog_digest,
        harness_digest=arm.plan.harness_digest,
        members=len(archived),
    ), registration


def verify_observation(
    row: Observation,
    arm: LoadedArm,
    registration: PlanRegistration,
    index: dict[str, InputEvidence],
    output: Path,
    project: Path,
) -> ObservationReceipt:
    directory = arm.spec.output / "attempts" / row.id
    path = directory / "result.json"
    if row.result_sha256 is None:
        raise ValueError("Recorded row lacks its result digest")
    require(
        row.result_sha256 is not None
        and sha(path) == row.result_sha256
        and index[str(path.resolve())].sha256 == row.result_sha256,
        "Actual result differs from report input binding",
    )
    result = AttemptResult.model_validate_json(path.read_bytes())
    attempt = next(a for a in arm.plan.attempts if a.id == row.id)
    require(
        (result.attempt, result.image, result.catalog_digest, result.harness_digest)
        == (attempt, arm.plan.image, arm.plan.catalog_digest, arm.plan.harness_digest)
        and result.status == row.status
        and row.graded == (result.grade is not None)
        and row.source_correct == (result.grade.success if result.grade is not None else None)
        and result.source_digest == row.source_sha256,
        "Actual result, source, grade availability or report outcome differs",
    )
    if row.source_sha256 is not None:
        source = directory / "submission.txt"
        require(
            sha(source) == row.source_sha256
            and index[str(source.resolve())].sha256 == row.source_sha256,
            "Actual source differs from report input binding",
        )
    require(result.grade is None or row.source_sha256 is not None, "Grade lacks its saved source")
    marker = RunMarker.model_validate_json((directory / "nexus-record.json").read_bytes())
    local = directory / "nexus-evidence.zip"
    prefix = f"langbench-{sha(local)[:24]}"
    require(marker.run_id == prefix + "-run", "Local Nexus run marker differs from exact delta")
    run = get_record(marker.run_id, output / "records", project)
    state = (
        "completed"
        if result.status == "completed"
        else "interrupted"
        if result.status == "budget_exhausted"
        else "failed"
    )
    require(
        run.body.get("kind") == "run"
        and run.body.get("state") == state
        and run.body.get("target_id") == prefix + "-target"
        and run.body.get("suite_id") == prefix + "-suite",
        "Nexus observation run does not match this exact delta",
    )
    downloaded = download(prefix + "-evidence", local, output / "downloads", project)
    captured = verify_delta_zip(
        downloaded, directory, registration, row.result_sha256, row.source_sha256
    )
    receipt = ObservationReceipt(
        attempt_id=row.id,
        arm=row.arm,
        run_id=marker.run_id,
        artifact_id=prefix + "-evidence",
        artifact_digest=sha(local),
        definition_artifact_id=f"langbench-{registration.digest[:24]}-evidence",
        result_sha256=row.result_sha256,
        source_sha256=row.source_sha256,
        graded=row.graded,
        captured_files=captured,
    )
    folder = output / "observations"
    folder.mkdir(exist_ok=True)
    (folder / (row.id + ".json")).write_text(receipt.model_dump_json(indent=2) + "\n")
    return receipt


def audit(
    study_path: Path,
    release_path: Path,
    root: Path,
    report_path: Path,
    output: Path,
    mode: Mode,
    selection_path: Path | None = None,
    workers: int = 4,
    project: Path | None = None,
) -> Verification:
    """Verify exact local inputs and fresh stored blobs; never invoke an evaluator or model."""
    require(1 <= workers <= 8, "Audit workers must be between one and eight")
    root, output = root.resolve(), output.resolve()
    project = project or Path.cwd()
    study, arms = load_release(study_path, release_path, root)
    paths = {
        "study": study_path,
        "release": release_path,
        "closure": root / "DRIVER-CLOSED.json",
        "report": report_path / "report.json",
        "attempts": report_path / "attempts.json",
        "inputs": report_path / "inputs.json",
        "audit": Path(__file__),
    }
    if selection_path is not None:
        paths["selection"] = selection_path
    bindings = tuple(
        InputEvidence(path=str(p.resolve()), sha256=sha(p), bytes=p.stat().st_size)
        for p in paths.values()
    )
    report = Report.model_validate_json(paths["report"].read_bytes())
    rows = TypeAdapter(tuple[Observation, ...]).validate_json(paths["attempts"].read_bytes())
    inputs = TypeAdapter(tuple[InputEvidence, ...]).validate_json(paths["inputs"].read_bytes())
    index = {entry.path: entry for entry in inputs}
    require(len(index) == len(inputs), "Report has duplicate input paths")
    require(
        all(
            Path(p).is_file()
            and sha(Path(p)) == entry.sha256
            and Path(p).stat().st_size == entry.bytes
            for p, entry in index.items()
        ),
        "Saved report input bytes or digest differ",
    )
    closed = Closure.model_validate_json(paths["closure"].read_bytes())
    require(
        closed.study_sha256 == sha(study_path)
        and closed.release_sha256 == sha(release_path)
        and closed.controller_sha256 == sha(Path(__file__).with_name("source_control_run.py")),
        "Controller closure study/release/source binding differs",
    )
    selection = (
        TypeAdapter(tuple[str, ...]).validate_json(selection_path.read_bytes())
        if selection_path is not None
        else ()
    )
    selected = validate_population(report, rows, closed, mode, selection)
    expected = {a.id: (arm, a) for arm in arms.values() for a in arm.plan.attempts}
    require({r.id for r in rows} == expected.keys(), "Report identities differ from frozen plans")
    for row in rows:
        arm, attempt = expected[row.id]
        variant = arm.catalog.variant(attempt.variant)
        require(
            (
                row.arm,
                row.population,
                row.transport,
                row.model,
                row.repetition,
                row.task,
                row.language,
                row.representation,
                row.domain,
                row.feedback,
            )
            == (
                arm.spec.label,
                arm.spec.population,
                arm.spec.transport,
                attempt.model,
                attempt.repetition,
                variant.task,
                variant.language,
                variant.representation,
                attempt.domain,
                "checked" if arm.plan.config.completion == "compile-gated" else "raw",
            ),
            "Report factor coordinates differ from frozen plans",
        )
    require(
        report.arms
        == {label: summarize([row for row in rows if row.arm == label]) for label in arms},
        "Report arm denominators differ from saved observations",
    )
    require(set(closed.arms) == set(arms), "Closure lacks the eight arm populations")
    for label in arms:
        progress = closed.arms[label]
        observed = report.arms[label]
        require(
            (progress.scheduled, progress.recorded, progress.pending, progress.archived)
            == (observed.scheduled, observed.recorded, observed.pending, observed.recorded)
            and not progress.partial_attempts,
            "Controller arm counts, archival or partial state differ",
        )
    output.mkdir(parents=True, exist_ok=True)
    start = output / "audit-start.json"
    payload = TypeAdapter(tuple[InputEvidence, ...]).dump_json(bindings, indent=2)
    if start.exists():
        require(start.read_bytes() == payload, "Audit output belongs to different input bindings")
    else:
        start.write_bytes(payload)
    definitions = tuple(verify_definition(arm, output, project) for arm in arms.values())
    parents = {receipt.arm: registration for receipt, registration in definitions}

    def observation(row: Observation) -> ObservationReceipt:
        return verify_observation(
            row, expected[row.id][0], parents[row.arm], index, output, project
        )

    with ThreadPoolExecutor(max_workers=workers) as pool:
        receipts = tuple(pool.map(observation, selected))
    require(
        all(sha(Path(item.path)) == item.sha256 for item in (*bindings, *inputs)),
        "Saved inputs changed during archive audit",
    )
    snapshot = {key: sha(path) for key, path in paths.items()}
    verification = Verification(
        mode=mode,
        finished_at=datetime.now(UTC).isoformat(),
        recorded=report.totals.recorded,
        graded=report.totals.graded,
        pending=report.totals.pending,
        ungraded_recorded=report.totals.recorded - report.totals.graded,
        selected_observations=len(selected),
        verified_source_results=len(receipts),
        exact_archives_verified=len(receipts),
        distinct_actual_attempt_ids=len({r.attempt_id for r in receipts}),
        report_sha256=snapshot["report"],
        attempts_sha256=snapshot["attempts"],
        inputs_sha256=snapshot["inputs"],
        controller_closure_sha256=snapshot["closure"],
        study_sha256=snapshot["study"],
        release_sha256=snapshot["release"],
        audit_source_sha256=snapshot["audit"],
        selection_sha256=snapshot.get("selection"),
        input_bindings=bindings,
        observations=receipts,
        definitions=tuple(receipt for receipt, _ in definitions),
    )
    (output / "verification.json").write_text(verification.model_dump_json(indent=2) + "\n")
    return verification


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("study", "release", "root", "report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--mode", choices=("pilot", "final"), required=True)
    parser.add_argument("--selection", type=Path)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--project", type=Path)
    args = parser.parse_args()
    result = audit(
        args.study,
        args.release,
        args.root,
        args.report,
        args.output,
        args.mode,
        args.selection,
        args.workers,
        args.project,
    )
    print(result.model_dump_json(include={"passed", "mode", "exact_archives_verified", "graded"}))


if __name__ == "__main__":
    main()
