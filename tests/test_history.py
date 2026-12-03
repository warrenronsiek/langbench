# @feature history
# @spec docs/features/history.md
# @boundary Mock Nexus CLI responses and versioned record bundles.
import hashlib
import json
import subprocess
import zipfile
from pathlib import Path
from shutil import copytree
from typing import cast

import pytest
from pydantic import JsonValue


@pytest.mark.parametrize("byte_size", [16384, 16386])
def test_contract_registration_respects_utf8_limit_and_preserves_exact_archive(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, byte_size: int
) -> None:
    from langbench.catalog.store import Catalog
    from langbench.experiments.plan import ExperimentConfig, freeze
    from langbench.history.nexus import register_plan

    root = tmp_path / "catalog"
    copytree(Path("tasks/ledger"), root / "ledger")
    contract = "é" * (byte_size // 2)
    contract_path = root / "ledger/contract.md"
    contract_path.write_bytes(contract.encode())
    catalog = Catalog(root)
    plan = freeze(
        ExperimentConfig.model_validate(
            {
                "name": "large-contract",
                "models": {"probe": {"provider": "responses", "model": "fake"}},
                "variants": ["ledger/python/descriptive"],
                "repetitions": 1,
            }
        ),
        catalog,
        "sha256:test",
    )
    case_bodies: list[dict[str, object]] = []

    def invoke(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        if args[1:3] == ["eval", "upload"]:
            with zipfile.ZipFile(args[3]) as archive:
                assert archive.read("tasks/ledger/contract.md") == contract.encode()
        else:
            records = json.loads(str(kwargs["input"]))["records"]
            for record in records:
                body = record["body"]
                if body["kind"] == "case":
                    assert len(body["expected_behavior"].encode()) <= 16384
                    case_bodies.append(body)
        return subprocess.CompletedProcess(args, 0, '{"ok":true}', "")

    monkeypatch.setattr(subprocess, "run", invoke)
    register_plan(plan, catalog, tmp_path, tmp_path / "evidence", "2026-11-01T10:00:00Z")
    assert len(case_bodies) == 1
    behavior = str(case_bodies[0]["expected_behavior"])
    if byte_size <= 16384:
        assert behavior == contract
    else:
        assert "tasks/ledger/contract.md" in behavior
        assert hashlib.sha256(contract.encode()).hexdigest() in behavior
        assert str(byte_size) in behavior


def test_large_case_definitions_reference_exact_archived_bytes_with_bounded_records(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.catalog.store import Catalog
    from langbench.experiments.plan import ExperimentConfig, freeze
    from langbench.history.nexus import register_plan

    root = tmp_path / "catalog"
    copytree(Path("tasks/ledger"), root / "ledger")
    task_path = root / "ledger/task.json"
    task = json.loads(task_path.read_text())
    task["cases"] = [
        {
            "id": f"large-{index}",
            "kind": "feature",
            "requirement": "complete-state",
            "stdin": "1 " * 500,
            "stdout": "complete-witness " * 100,
        }
        for index in range(100)
    ]
    task_path.write_text(json.dumps(task))
    catalog = Catalog(root)
    plan = freeze(
        ExperimentConfig.model_validate(
            {
                "name": "large-definition",
                "repetitions": 1,
                "models": {"probe": {"provider": "responses", "model": "fake"}},
            }
        ),
        catalog,
        "sha256:test",
    )
    case_bodies: list[dict[str, object]] = []

    def invoke(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        if args[1:3] == ["eval", "upload"]:
            with zipfile.ZipFile(args[3]) as archive:
                assert archive.read("tasks/ledger/task.json") == task_path.read_bytes()
        else:
            records = json.loads(str(kwargs["input"]))["records"]
            assert all(len(json.dumps(record).encode()) <= 65536 for record in records)
            case_bodies.extend(
                record["body"] for record in records if record["body"]["kind"] == "case"
            )
        return subprocess.CompletedProcess(args, 0, '{"ok":true}', "")

    monkeypatch.setattr(subprocess, "run", invoke)
    register_plan(plan, catalog, tmp_path, tmp_path / "evidence", "2026-10-31T22:00:00Z")
    assert len(case_bodies) == 1
    definition = json.dumps(case_bodies[0])
    assert "tasks/ledger/task.json" in definition
    assert hashlib.sha256(task_path.read_bytes()).hexdigest() in definition


def test_plan_registration_preserves_definitions_without_observations_and_bounds_bundles(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from langbench.catalog.store import Catalog
    from langbench.experiments.plan import ExperimentConfig, freeze
    from langbench.history.nexus import register_plan

    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "registered",
            "models": {
                f"probe-{index}": {"provider": "responses", "model": f"requested-{index}"}
                for index in range(65)
            },
            "variants": ["ledger/python/descriptive"],
            "repetitions": 1,
        }
    )
    plan = freeze(config, catalog, "sha256:test")
    occurred_at = "2026-10-31T12:00:00Z"
    bundles: list[dict[str, JsonValue]] = []
    archives: list[bytes] = []

    def invoke(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        assert kwargs["cwd"] == tmp_path
        if args[1:3] == ["eval", "upload"]:
            archives.append(Path(args[3]).read_bytes())
            with zipfile.ZipFile(args[3]) as archive:
                assert archive.read("plan.json") == plan.model_dump_json(indent=2).encode()
                assert (
                    archive.read("tasks/ledger/task.json")
                    == (catalog.root / "ledger/task.json").read_bytes()
                )
                assert "harness/execution/grading.py" in archive.namelist()
                for definition in ("uv.lock", "pyproject.toml", "containers/Dockerfile"):
                    assert archive.read(definition) == Path(definition).read_bytes()
                assert not any(name.startswith("attempt/") for name in archive.namelist())
        else:
            assert args[1:4] == ["eval", "record", "-"]
            bundles.append(json.loads(str(kwargs["input"])))
        return subprocess.CompletedProcess(args, 0, '{"ok":true}', "")

    monkeypatch.setattr(subprocess, "run", invoke)
    directory = tmp_path / "registration"
    first = register_plan(plan, catalog, tmp_path, directory, occurred_at)
    first_bundles = list(bundles)
    bundles.clear()
    second = register_plan(plan, catalog, tmp_path, directory, occurred_at)
    assert first == second
    assert first_bundles == bundles
    assert archives[0] == archives[1]
    assert len(bundles) >= 2
    records: dict[str, dict[str, JsonValue]] = {}
    for bundle in bundles:
        chunk = cast(list[dict[str, JsonValue]], bundle["records"])
        assert 1 <= len(chunk) <= 64
        current_ids = {str(record["id"]) for record in chunk}
        known_ids = set(records) | current_ids
        for record in chunk:
            assert record["occurred_at"] == occurred_at
            body = cast(dict[str, JsonValue], record["body"])
            assert len(json.dumps(record).encode()) <= 65536
            if "change_id" in body:
                assert body["change_id"] in known_ids
            if body["kind"] == "suite":
                for member in cast(list[dict[str, JsonValue]], body["cases"]):
                    assert member["case_id"] in known_ids
                    assert set(cast(list[str], member["grader_ids"])) <= known_ids
            if body["kind"] == "target":
                for component in cast(list[dict[str, JsonValue]], body["components"]):
                    model = cast(dict[str, JsonValue], component["model"])
                    assert model["model_id"] in known_ids
            records[str(record["id"])] = record
    bodies = [cast(dict[str, JsonValue], record["body"]) for record in records.values()]
    assert not {"measurement", "call", "grade", "attempt", "trial"} & {
        body["kind"] for body in bodies
    }
    assert "served_model" not in json.dumps(bodies)
    planned = cast(dict[str, JsonValue], records[first]["body"])
    assert planned["kind"] == "run"
    assert planned["state"] == "planned"
    assert len([body for body in bodies if body["kind"] == "model"]) == 65
    case = next(body for body in bodies if body["kind"] == "case")
    assert case["expected_behavior"] == (catalog.root / "ledger/contract.md").read_text()
    assertions = cast(list[dict[str, JsonValue]], case["assertions"])
    assert len(assertions) == len(catalog.task("ledger").cases)
    first_case = catalog.task("ledger").cases[0]
    assert json.loads(str(assertions[0]["expected_behavior"])) == first_case.model_dump()
    assert len([body for body in bodies if body["kind"] == "grader"]) == 1
    assert len([body for body in bodies if body["kind"] == "metric"]) == 4
    receipt = json.loads((directory / "nexus-plan.json").read_text())
    assert receipt["run_id"] == first
    assert receipt["occurred_at"] == occurred_at
    assert receipt["digest"] == hashlib.sha256(archives[0]).hexdigest()
    assert receipt["byte_size"] == len(archives[0])


def test_plan_registration_failure_retains_archive_without_a_success_receipt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.catalog.store import Catalog
    from langbench.experiments.plan import ExperimentConfig, freeze
    from langbench.history.nexus import register_plan

    catalog = Catalog(Path("tasks"))
    plan = freeze(
        ExperimentConfig.model_validate(
            {
                "name": "registered",
                "models": {"probe": {"provider": "responses", "model": "requested"}},
                "variants": ["ledger/python/descriptive"],
                "repetitions": 1,
            }
        ),
        catalog,
        "sha256:test",
    )

    def unavailable(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        raise FileNotFoundError("nexus")

    monkeypatch.setattr(subprocess, "run", unavailable)
    directory = tmp_path / "registration"
    with pytest.raises(RuntimeError, match="Nexus unavailable"):
        register_plan(plan, catalog, tmp_path, directory, "2026-10-31T12:00:00Z")
    assert (directory / "nexus-evidence.zip").is_file()
    assert not (directory / "nexus-plan.json").exists()


@pytest.mark.parametrize("runtime", [{}, {"runtime_output_bytes": 1048576, "program_seconds": 30}])
def test_fixture_publication_is_idempotent_links_real_bytes_and_claims_no_model(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    runtime: dict[str, int],
) -> None:
    from langbench.history.nexus import publish_verification

    evidence = tmp_path / "verification.json"
    command = {"status": "exited", "exit_code": 0, "stdout": "", "stderr": "", "seconds": 1}
    feature_case: dict[str, object] = {
        "id": "new",
        "kind": "feature",
        "requirement": "feature",
        "expected": "1",
        "actual": "1",
        "passed": True,
    }
    gold = {"build": command, "execution": command, "protocol_error": None, "cases": [feature_case]}
    starter = dict(gold, cases=[dict(feature_case, actual="0", passed=False)])
    evidence.write_text(
        json.dumps(
            {
                "image": "sha256:test",
                **runtime,
                "fixtures": [
                    {"variant": "ledger/python/descriptive", "reference": gold, "starter": starter}
                ],
            }
        )
    )
    bundles: list[dict[str, object]] = []

    def invoke(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        if args[1:3] == ["eval", "upload"]:
            content = Path(args[3]).read_bytes()
            assert content == evidence.read_bytes()
            return subprocess.CompletedProcess(
                args,
                0,
                json.dumps(
                    {
                        "ok": True,
                        "blob": {
                            "digest": hashlib.sha256(content).hexdigest(),
                            "byte_size": len(content),
                            "verified": True,
                        },
                    }
                ),
                "",
            )
        assert args[1:4] == ["eval", "record", "-"]
        bundles.append(json.loads(str(kwargs["input"])))
        return subprocess.CompletedProcess(args, 0, '{"ok":true}', "")

    monkeypatch.setattr(subprocess, "run", invoke)
    first = publish_verification(evidence, tmp_path)
    second = publish_verification(evidence, tmp_path)
    assert first == second
    assert bundles[0] == bundles[1]
    serialized = json.dumps(bundles[0])
    assert "stored_blob" in serialized
    assert "fixture-verification" in serialized
    assert "No implementing model" in serialized
    assert "measurement" in serialized


def test_nexus_failure_preserves_local_evidence(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.history.nexus import publish_verification

    evidence = tmp_path / "verification.json"
    evidence.write_text('{"image":"sha256:test","fixtures":[]}')

    def unavailable(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        raise FileNotFoundError("nexus")

    monkeypatch.setattr(subprocess, "run", unavailable)
    with pytest.raises(RuntimeError, match="Nexus"):
        publish_verification(evidence, tmp_path)
    assert evidence.exists()


def test_failed_model_attempt_remains_failed_with_unknown_measurements(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from langbench.catalog.store import Catalog
    from langbench.experiments.plan import ExperimentConfig, freeze
    from langbench.experiments.runner import AttemptResult
    from langbench.history.nexus import publish_attempt

    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "test",
            "models": {"probe": {"provider": "responses", "model": "test"}},
            "variants": ["ledger/python/descriptive"],
            "repetitions": 1,
        }
    )
    plan = freeze(config, catalog, "sha256:test")
    result = AttemptResult(
        attempt=plan.attempts[0],
        started_at="2026-10-31T00:00:00Z",
        image=plan.image,
        catalog_digest=plan.catalog_digest,
        harness_digest=plan.harness_digest,
        prompt_digest="test",
        source_digest=None,
        status="provider_error",
        error="HTTP 429",
        turns=(),
        tool_calls=0,
        implementation_seconds=1,
        grade=None,
        total_tokens=None,
        cost_usd=None,
    )
    directory = tmp_path / "attempt"
    directory.mkdir()
    (directory / "result.json").write_text(result.model_dump_json())
    (directory / "unrelated-private.txt").write_text("must not be archived")
    revision = directory / "revisions" / "1"
    revision.mkdir(parents=True)
    for name, contents in {
        "source.txt": "exact submitted source",
        "source.sha256": "exact digest",
        "prompt.txt": "exact public prompt",
        "public-grade.json": '{"public":"feedback"}',
    }.items():
        (revision / name).write_text(contents)
    (revision / "unrelated-private.txt").write_text("must not be archived")
    (directory / "compilation-checks.json").write_text('[{"source_sha256":"sample"}]')
    (directory / "restoration.json").write_text(
        '{"parent_attempt_id":"original","accepted_turns_carried":4}'
    )
    compilation = directory / "compilation" / "1"
    compilation.mkdir(parents=True)
    (compilation / "source.txt").write_text("exact source used by compiler")
    (compilation / "build.json").write_text('{"exit_code":1,"stderr":"compiler diagnostics"}')
    (compilation / "unrelated-private.txt").write_text("must not be archived")
    recorded: list[dict[str, object]] = []

    def invoke(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        if args[1:3] == ["eval", "upload"]:
            with zipfile.ZipFile(args[3]) as archive:
                assert "attempt/result.json" in archive.namelist()
                assert "unrelated-private.txt" not in str(archive.namelist())
                assert (
                    archive.read("attempt/result.json") == (directory / "result.json").read_bytes()
                )
                for name in ("source.txt", "source.sha256", "prompt.txt", "public-grade.json"):
                    assert (
                        archive.read("attempt/revisions/1/" + name)
                        == (revision / name).read_bytes()
                    )
                assert (
                    archive.read("attempt/compilation-checks.json")
                    == (directory / "compilation-checks.json").read_bytes()
                )
                assert (
                    archive.read("attempt/restoration.json")
                    == (directory / "restoration.json").read_bytes()
                )
                for name in ("source.txt", "build.json"):
                    assert (
                        archive.read("attempt/compilation/1/" + name)
                        == (compilation / name).read_bytes()
                    )
        else:
            recorded.extend(json.loads(str(kwargs["input"]))["records"])
        return subprocess.CompletedProcess(args, 0, '{"ok":true}', "")

    monkeypatch.setattr(subprocess, "run", invoke)
    publish_attempt(plan, directory, catalog, tmp_path)
    bodies = [record["body"] for record in recorded]
    assert any(
        isinstance(body, dict) and body.get("kind") == "run" and body.get("state") == "failed"
        for body in bodies
    )
    assert (
        sum(
            isinstance(body, dict)
            and body.get("kind") == "measurement"
            and isinstance(body.get("value"), dict)
            and body["value"].get("storage") == "unavailable"
            for body in bodies
        )
        == 3
    )
