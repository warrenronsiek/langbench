# @feature history
# @spec docs/features/history.md
# @boundary Synthetic attempt bytes and mocked Nexus CLI record bundles.
import hashlib
import json
import subprocess
import zipfile
from pathlib import Path
from typing import cast

import pytest
from pydantic import JsonValue

from langbench.catalog.store import Catalog
from langbench.experiments.plan import ExperimentConfig, Plan, freeze, harness_evidence_files
from langbench.experiments.runner import AttemptResult
from langbench.history.nexus import publish_attempt, register_plan


def test_source_edit_archive_retains_exact_edits_and_all_existing_evidence(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "edit-archive",
            "interaction": "source-edits",
            "models": {"probe": {"provider": "responses", "model": "not-called"}},
            "variants": ["ledger/python/descriptive"],
            "repetitions": 1,
        }
    )
    plan = freeze(config, catalog, "sha256:synthetic-image")
    result = AttemptResult(
        attempt=plan.attempts[0],
        started_at="2026-10-31T00:00:00Z",
        image=plan.image,
        catalog_digest=plan.catalog_digest,
        harness_digest=plan.harness_digest,
        prompt_digest="synthetic-prompt",
        source_digest=None,
        status="submission_error",
        error="synthetic second revision rejected",
        turns=(),
        tool_calls=0,
        implementation_seconds=1,
        grade=None,
        total_tokens=None,
        cost_usd=None,
    )
    directory = tmp_path / "attempt"
    directory.mkdir()
    attempt_files = {
        "result.json": result.model_dump_json(indent=2).encode(),
        "submission.txt": b"exact final source\r\n",
        "provider.json": b'{"trace":"exact provider response"}\n',
        "tools.json": b"[]\n",
        "turns.json": b"[]\n",
        "prompt.txt": b"exact first public prompt\n",
        "revisions/1/edits.json": (
            '{\r\n "edits" : [{"old":"old", "new":"café"}]\r\n}\r\n'.encode()
        ),
        "revisions/1/prompt.txt": b"exact revision public prompt\n",
        "revisions/1/source.txt": "café\r\n".encode(),
        "revisions/1/source.sha256": hashlib.sha256("café\r\n".encode()).hexdigest().encode(),
        "revisions/1/public-grade.json": b'{"public":"exact feedback"}\n',
        "revisions/2/edits.json": b'{"edits":[{"old":"absent","new":"replacement"}]}\n',
        "revisions/2/prompt.txt": b"exact rejected revision prompt\n",
    }
    for name, content in attempt_files.items():
        path = directory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    for name in (
        "incidental-secret.txt",
        "revisions/1/incidental-secret.txt",
        "revisions/private/edits.json",
    ):
        path = directory / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"incidental secret must never be uploaded")
    expected = {
        "plan.json": plan.model_dump_json(indent=2).encode(),
        **harness_evidence_files(),
        **{"attempt/" + name: content for name, content in attempt_files.items()},
        **{
            "tasks/" + str(path.relative_to(catalog.root)): path.read_bytes()
            for path in catalog.root.rglob("*")
            if path.is_file() and "__pycache__" not in path.parts
        },
    }
    uploads: list[bytes] = []
    recorded: list[dict[str, JsonValue]] = []

    def invoke(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        assert args[0] == "nexus"
        assert kwargs["cwd"] == tmp_path
        if args[1:3] == ["eval", "upload"]:
            uploads.append(Path(args[3]).read_bytes())
            with zipfile.ZipFile(args[3]) as archive:
                assert set(archive.namelist()) == set(expected)
                for name, content in expected.items():
                    assert archive.read(name) == content, name
                    assert archive.getinfo(name).date_time == (1980, 1, 1, 0, 0, 0)
        else:
            assert args[1:4] == ["eval", "record", "-"]
            recorded.extend(json.loads(str(kwargs["input"]))["records"])
        return subprocess.CompletedProcess(args, 0, '{"ok":true}', "")

    monkeypatch.setattr(subprocess, "run", invoke)
    publish_attempt(plan, directory, catalog, tmp_path)
    assert len(uploads) == 1
    bodies = [cast(dict[str, JsonValue], record["body"]) for record in recorded]
    artifact = next(body for body in bodies if body["kind"] == "artifact")
    assert artifact["digest"] == hashlib.sha256(uploads[0]).hexdigest()
    assert artifact["byte_size"] == len(uploads[0])
    assert any(body["kind"] == "run" and body["state"] == "failed" for body in bodies)
    measurements = [body for body in bodies if body["kind"] == "measurement"]
    assert len(measurements) == 4
    assert (
        sum(
            cast(dict[str, JsonValue], body["value"])["storage"] == "unavailable"
            for body in measurements
        )
        == 3
    )


def test_source_edit_plan_registration_preserves_interaction_without_observations(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "edit-registration",
            "interaction": "source-edits",
            "models": {"probe": {"provider": "responses", "model": "not-called"}},
            "variants": ["ledger/python/descriptive"],
            "repetitions": 1,
        }
    )
    plan = freeze(config, catalog, "sha256:synthetic-image")
    assert Plan.model_validate_json(plan.model_dump_json()).config.interaction == "source-edits"
    other = ExperimentConfig.model_validate(
        {**config.model_dump(), "interaction": "source-revision"}
    )
    assert freeze(other, catalog, plan.image).attempts[0].id != plan.attempts[0].id
    recorded: list[dict[str, JsonValue]] = []
    uploads: list[bytes] = []

    def invoke(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        assert args[0] == "nexus"
        assert kwargs["cwd"] == tmp_path
        if args[1:3] == ["eval", "upload"]:
            uploads.append(Path(args[3]).read_bytes())
            with zipfile.ZipFile(args[3]) as archive:
                assert archive.read("plan.json") == plan.model_dump_json(indent=2).encode()
                frozen = Plan.model_validate_json(archive.read("plan.json"))
                assert frozen.config.interaction == "source-edits"
                assert not any(name.startswith("attempt/") for name in archive.namelist())
        else:
            assert args[1:4] == ["eval", "record", "-"]
            recorded.extend(json.loads(str(kwargs["input"]))["records"])
        return subprocess.CompletedProcess(args, 0, '{"ok":true}', "")

    monkeypatch.setattr(subprocess, "run", invoke)
    identifier = register_plan(
        plan, catalog, tmp_path, tmp_path / "registration", "2026-10-31T12:00:00Z"
    )
    assert len(uploads) == 1
    bodies = [cast(dict[str, JsonValue], record["body"]) for record in recorded]
    assert not {"measurement", "call", "grade", "attempt", "trial"} & {
        body["kind"] for body in bodies
    }
    assert "served_model" not in json.dumps(bodies)
    planned = next(record for record in recorded if record["id"] == identifier)
    run = cast(dict[str, JsonValue], planned["body"])
    assert run["kind"] == "run"
    assert run["state"] == "planned"
    capture = cast(list[dict[str, JsonValue]], run["capture"])
    assert next(row for row in capture if row["dimension"] == "execution")["state"] == "unavailable"
    assert len([body for body in bodies if body["kind"] == "metric"]) == 4
