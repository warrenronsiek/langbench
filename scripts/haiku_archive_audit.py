# @feature reporting
# @spec docs/features/reporting.md
# @entrypoint audit
# @boundary Nexus CLI replies and saved report JSON are decoded for read-only evidence verification.
"""Verify every completed Haiku observation against a downloaded Nexus evidence archive."""

import argparse
import hashlib
import json
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from typing import Literal
from zipfile import BadZipFile, ZipFile

from pydantic import BaseModel, Field, JsonValue, TypeAdapter

from langbench.experiments.runner import AttemptResult
from scripts.domain_analysis import InputEvidence
from scripts.haiku_analysis import Observation, Report


class StoredRecord(BaseModel):
    id: str
    body: dict[str, JsonValue]


class Reply(BaseModel):
    ok: Literal[True]
    record: StoredRecord


class StoredArtifact(BaseModel):
    kind: Literal["artifact"]
    digest: str = Field(pattern="^[0-9a-f]{64}$")
    byte_size: int = Field(ge=0)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_blob(path: Path, digest: str, byte_size: int) -> None:
    if path.stat().st_size != byte_size or sha(path) != digest:
        raise ValueError("Stored blob digest or size differs from its declared artifact")


def audit_zip(
    downloaded: Path, directory: Path, result_sha256: str, source_sha256: str | None
) -> dict[str, JsonValue]:
    with ZipFile(downloaded) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError("Duplicate ZIP members")
        if any(
            PurePosixPath(name).is_absolute() or ".." in PurePosixPath(name).parts or "\\" in name
            for name in names
        ):
            raise ValueError("Archive contains an unsafe path")
        try:
            if archive.testzip() is not None:
                raise ValueError("Archive failed its CRC check")
        except BadZipFile:
            raise ValueError("Archive failed its CRC check") from None
        if "attempt/result.json" not in names:
            raise ValueError("Archive lacks the original result")
        if hashlib.sha256(archive.read("attempt/result.json")).hexdigest() != result_sha256:
            raise ValueError("Archived result differs from the final report")
        captured = [
            name for name in names if name.startswith("attempt/") and not name.endswith("/")
        ]
        for name in captured:
            local = directory / name.removeprefix("attempt/")
            if (
                not local.is_file()
                or local.is_symlink()
                or local.read_bytes() != archive.read(name)
            ):
                raise ValueError("Archived captured evidence differs from its local file: " + name)
        if source_sha256 is not None:
            if (
                "attempt/submission.txt" not in names
                or hashlib.sha256(archive.read("attempt/submission.txt")).hexdigest()
                != source_sha256
            ):
                raise ValueError("Archived source differs from the final report")
    return {
        "crc_passed": True,
        "captured_files": len(captured),
        "result_sha256": result_sha256,
        "source_sha256": source_sha256,
    }


def _get(record_id: str) -> StoredRecord:
    result = subprocess.run(
        ["nexus", "eval", "get", record_id], capture_output=True, check=True, timeout=60
    )
    record = Reply.model_validate_json(result.stdout).record
    if record.id != record_id:
        raise ValueError("Nexus record ID differs from the requested record")
    return record


def _download(artifact_id: str, local: Path, output: Path) -> tuple[Path, StoredRecord]:
    record = _get(artifact_id)
    artifact = StoredArtifact.model_validate(record.body)
    verify_blob(local, artifact.digest, artifact.byte_size)
    output.mkdir(parents=True, exist_ok=True)
    downloaded = output / (artifact.digest + ".zip")
    if not downloaded.exists():
        if shutil.disk_usage(output).free < 5 * 1024**3:
            raise RuntimeError("Archive audit has less than 5 GiB free disk space")
        subprocess.run(
            ["nexus", "eval", "download", artifact.digest, str(downloaded)],
            capture_output=True,
            check=True,
            timeout=120,
        )
    verify_blob(downloaded, artifact.digest, artifact.byte_size)
    if downloaded.read_bytes() != local.read_bytes():
        raise ValueError("Downloaded and local archive bytes differ")
    (output / (artifact.digest + "-record.json")).write_text(
        record.model_dump_json(indent=2) + "\n"
    )
    return downloaded, record


def _submitted_fields_match(expected: JsonValue, stored: JsonValue) -> bool:
    """Check submitted values recursively while retaining Nexus defaults in the readback."""
    if isinstance(expected, dict):
        return isinstance(stored, dict) and all(
            key in stored and _submitted_fields_match(value, stored[key])
            for key, value in expected.items()
        )
    if isinstance(expected, list):
        return (
            isinstance(stored, list)
            and len(expected) == len(stored)
            and all(
                _submitted_fields_match(left, right)
                for left, right in zip(expected, stored, strict=True)
            )
        )
    if isinstance(expected, bool) or isinstance(stored, bool):
        return type(expected) is type(stored) and expected == stored
    return expected == stored


def _supplemental(directory: Path, output: Path, observation: Observation) -> dict[str, JsonValue]:
    records = json.loads((directory / "records.json").read_bytes())["records"]
    artifacts = [record for record in records if record["body"]["kind"] == "artifact"]
    if len(artifacts) != 1:
        raise ValueError("Supplemental grade must bind exactly one evidence artifact")
    downloaded, artifact = _download(artifacts[0]["id"], directory / "evidence.zip", output)
    with ZipFile(downloaded) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or archive.testzip() is not None:
            raise ValueError("Supplemental archive has duplicate members or bad CRC")
        for name, expected in (
            ("grade.json", observation.supplemental_grade_sha256),
            ("source.txt", observation.source_sha256),
        ):
            raw = archive.read(name)
            if (
                hashlib.sha256(raw).hexdigest() != expected
                or raw != (directory / name).read_bytes()
            ):
                raise ValueError("Supplemental source or grade differs from the final report")
        if archive.read("receipt.json") != (directory / "receipt.json").read_bytes():
            raise ValueError("Supplemental correction receipt differs")
    for expected_record in records:
        saved = _get(expected_record["id"])
        if not _submitted_fields_match(expected_record["body"], saved.body):
            raise ValueError("Supplemental Nexus record body differs from its saved definition")
        (output / (saved.id + ".json")).write_text(saved.model_dump_json(indent=2) + "\n")
    return {
        "attempt_id": observation.id,
        "artifact_id": artifact.id,
        "records_verified": len(records),
        "record_comparison": "Submitted fields match recursively; stored defaults are preserved.",
        "download_exact": True,
        "crc_passed": True,
        "grade_sha256": observation.supplemental_grade_sha256,
        "source_sha256": observation.source_sha256,
    }


def audit(root: Path, report_path: Path, output: Path, workers: int = 4) -> dict[str, JsonValue]:
    report = Report.model_validate_json((report_path / "report.json").read_bytes())
    rows = TypeAdapter(tuple[Observation, ...]).validate_json(
        (report_path / "attempts.json").read_bytes()
    )
    inputs = TypeAdapter(tuple[InputEvidence, ...]).validate_json(
        (report_path / "inputs.json").read_bytes()
    )
    closed = json.loads((root / "DRIVER-CLOSED.json").read_bytes())
    if (
        report.snapshot_mode != "final"
        or report.totals.recorded != 1200
        or len(rows) != len({row.id for row in rows})
        or len(rows) != 1200
        or not closed["complete"]
        or not closed["all_invocations_closed"]
        or closed["pending"] != 0
        or closed["raw_plan_sha256"] != report.raw_plan_sha256
        or closed["checked_plan_sha256"] != report.checked_plan_sha256
        or closed["lineage_sha256"] != report.lineage_sha256
        or sha(root / "lineage.json") != report.lineage_sha256
    ):
        raise ValueError("A complete, closed 1,200-observation final report is required")
    if not 1 <= workers <= 8:
        raise ValueError("Archive download concurrency must be between one and eight")
    output.mkdir(parents=True, exist_ok=True)
    bindings = {name: root / name for name in ("DRIVER-CLOSED.json", "lineage.json")}
    bindings.update(
        {name: report_path / name for name in ("report.json", "attempts.json", "inputs.json")}
    )
    snapshot = {name: sha(path) for name, path in bindings.items()}
    source = Path(__file__)
    input_bindings: list[JsonValue] = [
        {"path": str(path.resolve()), "sha256": sha(path), "bytes": path.stat().st_size}
        for path in (*bindings.values(), source)
    ]
    start = output / "audit-start.json"
    if start.exists():
        if json.loads(start.read_bytes())["input_bindings"] != input_bindings:
            raise ValueError("Audit resume differs from its frozen report or calculator")
    else:
        start.write_text(
            json.dumps(
                {"started_at": datetime.now(UTC).isoformat(), "input_bindings": input_bindings},
                indent=2,
            )
            + "\n"
        )
    indexed = {Path(item.path): item for item in inputs}
    actual = {row.id for row in rows}
    result_paths = {
        path.parent.name: path
        for path in indexed
        if path.name == "result.json" and path.parent.name in actual
    }
    if result_paths.keys() != actual:
        raise ValueError("Final report lacks exact actual result paths")

    def observation(row: Observation) -> dict[str, JsonValue]:
        result_path = result_paths[row.id]
        binding = indexed[result_path]
        if sha(result_path) != row.result_sha256 or binding.sha256 != row.result_sha256:
            raise ValueError("Original result differs from its final report binding")
        result = AttemptResult.model_validate_json(result_path.read_bytes())
        if result.attempt.id != row.id:
            raise ValueError("Original result has a different actual attempt ID")
        directory = result_path.parent
        marker = json.loads((directory / "nexus-record.json").read_bytes())
        run_id = marker["run_id"]
        run = _get(run_id)
        if run.body.get("kind") != "run" or not run_id.endswith("-run"):
            raise ValueError("Original observation has no matching Nexus run")
        artifact_id = run_id.removesuffix("-run") + "-evidence"
        downloaded, record = _download(
            artifact_id, directory / "nexus-evidence.zip", output / "downloads"
        )
        check = audit_zip(
            downloaded,
            directory,
            binding.sha256,
            None if row.supplemental_grade_sha256 is not None else row.source_sha256,
        )
        receipt: dict[str, JsonValue] = {
            "attempt_id": row.id,
            "plan_slot_id": row.plan_slot_id,
            "run_id": run.id,
            "artifact_id": record.id,
            "artifact_digest": record.body["digest"],
            "download_exact": True,
            **check,
        }
        path = output / "observations" / (row.id + ".json")
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(receipt, indent=2) + "\n")
        return receipt

    with ThreadPoolExecutor(max_workers=workers) as pool:
        receipts = list(pool.map(observation, rows))
    supplementals = []
    for row in rows:
        if row.supplemental_grade_sha256 is not None:
            matches = [
                path
                for path, item in indexed.items()
                if path.name == "grade.json" and item.sha256 == row.supplemental_grade_sha256
            ]
            if len(matches) != 1:
                raise ValueError("Supplemental grade lacks its exact report input binding")
            supplementals.append(_supplemental(matches[0].parent, output / "supplementals", row))
    if snapshot != {name: sha(path) for name, path in bindings.items()}:
        raise ValueError("Final report or closure changed during archival audit")
    summary: dict[str, JsonValue] = {
        "passed": True,
        "finished_at": datetime.now(UTC).isoformat(),
        "logical_slots": 1200,
        "verified_source_results": len(receipts),
        "exact_archives_verified": len(receipts),
        "distinct_actual_attempt_ids": len(actual),
        "scheduled": 1200,
        "verified_archives": len(receipts),
        "supplemental_artifacts_verified": len(supplementals),
        "report_sha256": snapshot["report.json"],
        "attempts_sha256": snapshot["attempts.json"],
        "inputs_sha256": snapshot["inputs.json"],
        "controller_closure_sha256": snapshot["DRIVER-CLOSED.json"],
        "lineage_sha256": snapshot["lineage.json"],
        "audit_source_sha256": sha(source),
        "input_bindings": input_bindings,
        "observations": [item for item in receipts],
        "supplementals": [item for item in supplementals],
        "model_program_calls": 0,
    }
    (output / "verification.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    result = audit(args.root, args.report, args.output, args.workers)
    print(
        json.dumps(
            {
                k: result[k]
                for k in ("passed", "exact_archives_verified", "supplemental_artifacts_verified")
            }
        )
    )


if __name__ == "__main__":
    main()
