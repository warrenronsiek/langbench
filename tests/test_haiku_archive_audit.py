# @feature reporting
# @spec docs/features/reporting.md
"""Stored observation archives must preserve exact evidence and safe ZIP structure."""

import hashlib
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile

import pytest

from scripts.haiku_archive_audit import audit_zip, verify_blob


def archive(tmp_path: Path) -> tuple[Path, Path, str, str]:
    attempt = tmp_path / "attempt"
    (attempt / "compilation/1").mkdir(parents=True, exist_ok=True)
    for name, value in {
        "result.json": '{"status":"completed"}',
        "provider.json": '[{"exact":"trace"}]',
        "submission.txt": "exact source\n",
        "compilation/1/build.json": '{"exit_code":0}',
        "nexus-record.json": '{"run_id":"written after archive"}',
    }.items():
        (attempt / name).write_text(value)
    path = tmp_path / "downloaded.zip"
    with ZipFile(path, "w", compression=ZIP_STORED) as z:
        for f in attempt.rglob("*"):
            if f.is_file() and f.name != "nexus-record.json":
                z.write(f, "attempt/" + str(f.relative_to(attempt)))
    result = hashlib.sha256((attempt / "result.json").read_bytes()).hexdigest()
    source = hashlib.sha256((attempt / "submission.txt").read_bytes()).hexdigest()
    return path, attempt, result, source


def test_captured_evidence_matches_and_later_marker_is_not_required(tmp_path: Path) -> None:
    path, attempt, result, source = archive(tmp_path)
    check = audit_zip(path, attempt, result, source)
    assert check["crc_passed"] and check["captured_files"] == 4
    (attempt / "provider.json").write_text('[{"changed":"trace"}]')
    with pytest.raises(ValueError, match="captured evidence differs"):
        audit_zip(path, attempt, result, source)


def test_declared_blob_digest_is_required(tmp_path: Path) -> None:
    path, _, _, _ = archive(tmp_path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    verify_blob(path, digest, path.stat().st_size)
    with pytest.raises(ValueError, match="digest or size"):
        verify_blob(path, "0" * 64, path.stat().st_size)


def test_zip_member_safety_and_crc_are_enforced(tmp_path: Path) -> None:
    path, attempt, result, source = archive(tmp_path)
    with ZipFile(path, "a") as z:
        z.writestr("../escape", "bad")
    with pytest.raises(ValueError, match="unsafe"):
        audit_zip(path, attempt, result, source)
    path.unlink()
    path, attempt, result, source = archive(tmp_path)
    with ZipFile(path) as z:
        info = z.getinfo("attempt/provider.json")
        offset = info.header_offset + 30 + len(info.filename.encode()) + len(info.extra)
    raw = bytearray(path.read_bytes())
    raw[offset] ^= 1
    path.write_bytes(raw)
    with pytest.raises(ValueError, match="CRC"):
        audit_zip(path, attempt, result, source)


def test_missing_original_submission_is_allowed_only_when_no_source_binding_is_requested(
    tmp_path: Path,
) -> None:
    path, attempt, result, source = archive(tmp_path)
    path.unlink()
    with ZipFile(path, "w") as z:
        z.write(attempt / "result.json", "attempt/result.json")
        z.write(attempt / "provider.json", "attempt/provider.json")
    assert audit_zip(path, attempt, result, None)["source_sha256"] is None
    with pytest.raises(ValueError, match="source"):
        audit_zip(path, attempt, result, source)


def test_supplemental_readback_accepts_service_defaults_but_rejects_changed_submitted_values(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import json

    from langbench.catalog.models import Language, ProblemDomain, Representation
    from scripts import haiku_archive_audit as module
    from scripts.haiku_analysis import Observation

    correction = tmp_path / "correction"
    correction.mkdir()
    for name, value in {
        "grade.json": '{"passed":false}',
        "source.txt": "saved source",
        "receipt.json": '{"model_calls":0}',
    }.items():
        (correction / name).write_text(value)
    blob = tmp_path / "correction.zip"
    with ZipFile(blob, "w") as z:
        for p in correction.iterdir():
            z.write(p, p.name)
    expected = [
        {"id": "artifact", "body": {"kind": "artifact"}},
        {
            "id": "grade",
            "body": {
                "kind": "grade",
                "aspects": [
                    {"name": "build", "passed": True, "explanation": "Build passed."},
                ],
            },
        },
    ]
    (correction / "records.json").write_text(json.dumps({"records": expected}))
    changed: list[bool] = []

    def get(record_id: str) -> module.StoredRecord:
        row = next(row for row in expected if row["id"] == record_id)
        body = json.loads(json.dumps(row["body"]))
        if body["kind"] == "grade":
            body["aspects"][0]["score"] = None
            if changed:
                body["aspects"][0]["passed"] = False
        return module.StoredRecord(id=record_id, body=body)

    monkeypatch.setattr(module, "_get", get)
    monkeypatch.setattr(module, "_download", lambda *args: (blob, get("artifact")))
    observed = Observation(
        arm="raw",
        id="original",
        task="task",
        language=Language.PYTHON,
        domain=ProblemDomain.BUSINESS,
        representation=Representation.PLAIN,
        repetition=0,
        status="provider_error",
        recorded=True,
        graded=True,
        source_correct=False,
        program_outcome="wrong_answer",
        supplemental_grade_sha256=hashlib.sha256(
            (correction / "grade.json").read_bytes()
        ).hexdigest(),
        source_sha256=hashlib.sha256((correction / "source.txt").read_bytes()).hexdigest(),
    )
    output = tmp_path / "audit"
    output.mkdir()
    assert module._supplemental(correction, output, observed)["records_verified"] == 2
    changed.append(True)
    with pytest.raises(ValueError, match="record body differs"):
        module._supplemental(correction, output, observed)
