# @feature history
# @spec docs/features/history.md
# @boundary Mocked Nexus CLI acknowledges immutable evidence without real writes.
import hashlib
import json
import subprocess
import zipfile
from pathlib import Path
from shutil import copytree
from typing import cast

import pytest
from pydantic import JsonValue

from langbench.catalog.store import Catalog
from langbench.experiments.plan import ExperimentConfig, Plan, freeze
from langbench.experiments.runner import AttemptResult
from langbench.history.nexus import register_plan


def saved_observation(tmp_path: Path) -> tuple[Plan, Catalog, Path]:
    root = tmp_path / "catalog"
    copytree(Path("tasks/ledger"), root / "ledger")
    catalog = Catalog(root)
    plan = freeze(
        ExperimentConfig.model_validate(
            {
                "name": "shared-evidence",
                "models": {"probe": {"provider": "responses", "model": "requested"}},
                "variants": ["ledger/python/descriptive"],
                "repetitions": 1,
            }
        ),
        catalog,
        "sha256:test",
    )
    directory = tmp_path / "attempts" / plan.attempts[0].id
    directory.mkdir(parents=True)
    result = AttemptResult(
        attempt=plan.attempts[0],
        started_at="2026-11-22T12:00:00Z",
        image=plan.image,
        catalog_digest=plan.catalog_digest,
        harness_digest=plan.harness_digest,
        prompt_digest=hashlib.sha256(b"prompt").hexdigest(),
        source_digest=None,
        status="provider_error",
        error="No usable response",
        turns=(),
        tool_calls=0,
        implementation_seconds=1,
        grade=None,
        total_tokens=None,
        cost_usd=None,
    )
    (directory / "result.json").write_text(result.model_dump_json(indent=2))
    (directory / "provider.json").write_text("[]")
    (directory / "incidental-private.txt").write_text("do not upload")
    return plan, catalog, directory


def test_registered_attempt_uploads_only_compressed_delta_and_links_shared_definition(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.history.registered import publish_registered_attempt

    records: list[dict[str, JsonValue]] = []

    def invoke(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        if args[2] == "record":
            records.extend(json.loads(str(kwargs["input"]))["records"])
        return subprocess.CompletedProcess(args, 0, '{"ok":true}', "")

    monkeypatch.setattr(subprocess, "run", invoke)
    plan, catalog, directory = saved_observation(tmp_path)
    definition = directory.parent / "_definition"
    register_plan(plan, catalog, tmp_path, definition, "2026-11-22T11:00:00Z")
    receipt = json.loads((definition / "nexus-plan.json").read_text())
    artifact_id = "langbench-" + receipt["digest"][:24] + "-evidence"
    planned_bodies = [cast(dict[str, JsonValue], record["body"]) for record in records]
    assert all(
        body.get("agent") == "LangBench" for body in planned_bodies if body["kind"] == "target"
    )
    records.clear()
    first = publish_registered_attempt(plan, directory, catalog, tmp_path)
    archive = directory / "nexus-evidence.zip"
    first_bytes = archive.read_bytes()
    with zipfile.ZipFile(archive) as packed:
        assert set(packed.namelist()) == {
            "attempt/result.json",
            "attempt/provider.json",
            "definition.json",
        }
        assert packed.read("attempt/result.json") == (directory / "result.json").read_bytes()
        link = json.loads(packed.read("definition.json"))
        assert link["artifact_id"] == artifact_id
        assert link["digest"] == receipt["digest"]
        assert link["run_id"] == receipt["run_id"]
        assert all(member.compress_type == zipfile.ZIP_DEFLATED for member in packed.infolist())
    bodies = [cast(dict[str, JsonValue], record["body"]) for record in records]
    case = next(body for body in bodies if body["kind"] == "case")
    assert artifact_id in cast(list[str], case["inputs"])
    assert all(body.get("agent") == "LangBench" for body in bodies if body["kind"] == "target")
    assert publish_registered_attempt(plan, directory, catalog, tmp_path) == first
    assert archive.read_bytes() == first_bytes


def test_registered_attempt_rejects_wrong_definition_before_any_upload(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.history.registered import publish_registered_attempt

    calls: list[list[str]] = []

    def invoke(args: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
        calls.append(args)
        return subprocess.CompletedProcess(args, 0, '{"ok":true}', "")

    monkeypatch.setattr(subprocess, "run", invoke)
    plan, catalog, directory = saved_observation(tmp_path)
    definition = directory.parent / "_definition"
    register_plan(plan, catalog, tmp_path, definition, "2026-11-22T11:00:00Z")
    receipt_path = definition / "nexus-plan.json"
    receipt = json.loads(receipt_path.read_text())
    receipt["digest"] = "0" * 64
    receipt_path.write_text(json.dumps(receipt))
    calls.clear()
    with pytest.raises(ValueError, match="definition"):
        publish_registered_attempt(plan, directory, catalog, tmp_path)
    assert calls == []
    assert not (directory / "nexus-evidence.zip").exists()
