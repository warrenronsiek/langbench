# @feature history
# @spec docs/features/history.md
# @boundary Synthetic Nexus replies and saved ZIPs exercise read-only evidence checks.
import hashlib
import json
import subprocess
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile

import pytest

from langbench.catalog.models import Language, ProblemDomain, Representation
from langbench.history.nexus import PlanRegistration
from scripts.haiku_archive_audit import StoredRecord


def delta(tmp_path: Path) -> tuple[Path, Path, PlanRegistration, dict[str, bytes]]:
    directory = tmp_path / "actual-attempt"
    directory.mkdir()
    files = {
        "result.json": b'{"source_digest":"fixed"}',
        "submission.txt": b"return exact_source\n",
        "tools.json": b'[{"output":"compiler unavailable"}]',
        "provider.json": b'[{"request":"saved"}]',
        "compilation/1/source.txt": b"return exact_source\n",
        "compilation/1/build.json": b'{"exit_code":0}',
    }
    for name, raw in files.items():
        path = directory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    registration = PlanRegistration(
        run_id="langbench-" + "a" * 24 + "-run",
        evidence="nexus-evidence.zip",
        digest="a" * 64,
        byte_size=10,
        occurred_at="2026-11-23T00:00:00Z",
    )
    members = {"attempt/" + name: raw for name, raw in files.items()}
    members["definition.json"] = json.dumps(
        {
            **registration.model_dump(),
            "artifact_id": "langbench-" + "a" * 24 + "-evidence",
        }
    ).encode()
    path = tmp_path / "delta.zip"
    write_zip(path, members)
    return path, directory, registration, members


def write_zip(path: Path, members: dict[str, bytes]) -> None:
    with ZipFile(path, "w", compression=ZIP_STORED) as archive:
        for name, raw in members.items():
            archive.writestr(name, raw)


def test_delta_requires_every_local_captured_file_and_exact_definition(tmp_path: Path) -> None:
    from scripts.source_control_audit import verify_delta_zip

    path, directory, registration, members = delta(tmp_path)
    result_hash = hashlib.sha256((directory / "result.json").read_bytes()).hexdigest()
    source_hash = hashlib.sha256((directory / "submission.txt").read_bytes()).hexdigest()
    assert verify_delta_zip(path, directory, registration, result_hash, source_hash) == 6
    del members["attempt/tools.json"]
    write_zip(path, members)
    with pytest.raises(ValueError, match="member inventory"):
        verify_delta_zip(path, directory, registration, result_hash, source_hash)
    members["attempt/tools.json"] = (directory / "tools.json").read_bytes()
    link = json.loads(members["definition.json"])
    link["digest"] = "b" * 64
    members["definition.json"] = json.dumps(link).encode()
    write_zip(path, members)
    with pytest.raises(ValueError, match="definition link"):
        verify_delta_zip(path, directory, registration, result_hash, source_hash)


@pytest.mark.parametrize("bad_name", ["../escape", "/absolute", "attempt/../escape", "a\\b"])
def test_delta_rejects_unsafe_paths_before_reading(tmp_path: Path, bad_name: str) -> None:
    from scripts.source_control_audit import verify_delta_zip

    path, directory, registration, members = delta(tmp_path)
    members[bad_name] = b"outside"
    write_zip(path, members)
    with pytest.raises(ValueError, match="unsafe path"):
        verify_delta_zip(path, directory, registration, "unused", None)


def test_download_requires_fresh_blob_and_accepts_empty_stdout(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from scripts import source_control_audit as audit

    local = tmp_path / "local.zip"
    local.write_bytes(b"exact stored archive")
    digest = hashlib.sha256(local.read_bytes()).hexdigest()
    identifier = "langbench-" + digest[:24] + "-evidence"
    calls = []

    def command(args: list[str], **_: object) -> subprocess.CompletedProcess[bytes]:
        calls.append(args)
        if args[2] == "get":
            raw = json.dumps(
                {
                    "ok": True,
                    "record": {
                        "id": identifier,
                        "body": {
                            "kind": "artifact",
                            "digest": digest,
                            "byte_size": local.stat().st_size,
                            "media_type": "application/zip",
                            "backings": [{"kind": "stored_blob", "digest": digest}],
                        },
                    },
                }
            ).encode()
            return subprocess.CompletedProcess(args, 0, raw, b"")
        assert args[2] == "download" and not Path(args[-1]).exists()
        Path(args[-1]).write_bytes(local.read_bytes())
        return subprocess.CompletedProcess(args, 0, b"", b"")

    monkeypatch.setattr(subprocess, "run", command)
    for _ in range(2):
        saved = audit.download(identifier, local, tmp_path / "downloads", tmp_path)
        assert saved.read_bytes() == local.read_bytes()
    assert len([call for call in calls if call[2] == "download"]) == 2


def test_pilot_preserves_pending_population_and_final_rejects_it() -> None:
    from scripts.source_control_analysis import Observation, Report, summarize
    from scripts.source_control_audit import validate_population
    from scripts.source_control_run import Closure

    rows = tuple(
        Observation(
            id=f"actual-{i}",
            arm="arm",
            population="no-implementation",
            transport="haiku",
            feedback="raw",
            model="haiku",
            task="cs-ledger",
            domain=ProblemDomain.CS,
            language=Language.PYTHON,
            representation=Representation.NO_IMPLEMENTATION,
            repetition=0,
            recorded=i < 20,
            graded=False,
            status="provider_error" if i < 20 else "pending",
            source_correct=None,
            program_outcome="ungraded",
        )
        for i in range(6000)
    )
    report = Report(
        snapshot_mode="partial",
        totals=summarize(list(rows)),
        arms={},
        groups=(),
        contrasts=(),
        interpretation="Synthetic archive population",
    )
    closed = Closure(
        study_sha256="a" * 64,
        release_sha256="b" * 64,
        controller_sha256="c" * 64,
        finished_at="2026-11-23T00:00:00Z",
        scheduled=6000,
        recorded=20,
        pending=5980,
        archived=20,
        drained=False,
        errors=(),
        spend_stop=None,
        key_usage_delta_usd=None,
        arms={},
        complete=False,
    )
    selected = tuple(row.id for row in rows[:20])
    assert len(validate_population(report, rows, closed, "pilot", selected)) == 20
    with pytest.raises(ValueError, match="complete final"):
        validate_population(report, rows, closed, "final", ())
    with pytest.raises(ValueError, match="twenty recorded"):
        validate_population(report, rows, closed, "pilot", (*selected[:-1], "actual-20"))


def test_shared_definition_rejects_rehashed_private_reference_change(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from shutil import copytree

    from langbench.catalog.store import Catalog
    from langbench.experiments.plan import ExperimentConfig, freeze
    from langbench.history.nexus import _archive_evidence
    from scripts import source_control_audit as audit
    from scripts.source_control_run import Arm, LoadedArm

    copytree(Path("tasks/ledger"), tmp_path / "catalog/ledger")
    catalog = Catalog(tmp_path / "catalog")
    plan = freeze(
        ExperimentConfig.model_validate(
            {
                "name": "definition-proof",
                "models": {"probe": {"provider": "responses", "model": "probe"}},
                "variants": ["ledger/python/descriptive"],
                "repetitions": 1,
            }
        ),
        catalog,
        "sha256:fixture",
    )
    definition = tmp_path / "arm/attempts/_definition"
    occurred_at = "2026-11-23T00:00:00Z"
    archive = _archive_evidence(
        plan,
        catalog,
        definition,
        {
            "registration.json": json.dumps({"occurred_at": occurred_at}, sort_keys=True).encode(),
        },
    )
    spec = Arm(
        label="test",
        population="cs-existing",
        transport="openrouter",
        plan=tmp_path / "plan.json",
        output=tmp_path / "arm",
        definition=definition / "nexus-plan.json",
    )
    spec.plan.write_text(plan.model_dump_json())
    arm = LoadedArm(spec, plan, catalog)

    def bind() -> None:
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        spec.definition.write_text(
            PlanRegistration(
                run_id=f"langbench-{digest[:24]}-run",
                evidence=archive.name,
                digest=digest,
                byte_size=archive.stat().st_size,
                occurred_at=occurred_at,
            ).model_dump_json()
        )

    def read(identifier: str, *_: object) -> StoredRecord:
        return StoredRecord(id=identifier, body={"kind": "run", "state": "planned"})

    monkeypatch.setattr(audit, "download", lambda _id, local, *_: local)
    monkeypatch.setattr(audit, "get_record", read)
    bind()
    receipt, _ = audit.verify_definition(arm, tmp_path / "output", tmp_path)
    assert receipt.catalog_digest == plan.catalog_digest
    with ZipFile(archive) as packed:
        files = {name: packed.read(name) for name in packed.namelist()}
    hidden = next(name for name in files if "/reference/" in name)
    files[hidden] += b"changed private gold\n"
    write_zip(archive, files)
    bind()
    with pytest.raises(ValueError, match="plan/catalog/harness"):
        audit.verify_definition(arm, tmp_path / "output", tmp_path)


def test_delta_rejects_real_crc_corruption_and_duplicate_members(tmp_path: Path) -> None:
    from scripts.source_control_audit import members

    path, _, _, files = delta(tmp_path)
    corrupted = bytearray(path.read_bytes())
    offset = corrupted.index(b"return exact_source")
    corrupted[offset] ^= 1
    path.write_bytes(corrupted)
    with pytest.raises(ValueError, match="CRC"):
        members(path)
    write_zip(path, files)
    with pytest.warns(UserWarning, match="Duplicate name"):
        with ZipFile(path, "a") as archive:
            archive.writestr("attempt/result.json", b"second result")
    with pytest.raises(ValueError, match="Duplicate ZIP"):
        members(path)


def test_download_rejects_corrupted_fresh_blob(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from scripts import source_control_audit as audit

    local = tmp_path / "local.zip"
    local.write_bytes(b"exact archive")
    digest = hashlib.sha256(local.read_bytes()).hexdigest()
    identifier = f"langbench-{digest[:24]}-evidence"

    def command(args: list[str], **_: object) -> subprocess.CompletedProcess[bytes]:
        if args[2] == "get":
            raw = json.dumps(
                {
                    "ok": True,
                    "record": {
                        "id": identifier,
                        "body": {
                            "kind": "artifact",
                            "digest": digest,
                            "byte_size": local.stat().st_size,
                            "media_type": "application/zip",
                            "backings": [{"kind": "stored_blob", "digest": digest}],
                        },
                    },
                }
            ).encode()
            return subprocess.CompletedProcess(args, 0, raw, b"")
        Path(args[-1]).write_bytes(b"wrong archive")
        return subprocess.CompletedProcess(args, 0, b"", b"")

    monkeypatch.setattr(subprocess, "run", command)
    with pytest.raises(ValueError, match="Fresh downloaded blob"):
        audit.download(identifier, local, tmp_path / "downloads", tmp_path)
