# @feature experiments
# @spec docs/features/experiments.md
# @boundary Synthetic immutable epoch artifacts; no provider, Docker, grade or Nexus execution.
import hashlib
import json
import zipfile
from collections.abc import Callable, Mapping
from pathlib import Path
from types import SimpleNamespace
from typing import cast

import pytest

from langbench.catalog.store import Catalog
from langbench.experiments import continuation
from langbench.experiments.batch import BatchResult
from langbench.experiments.plan import Attempt, ExperimentConfig, Plan, freeze
from langbench.experiments.restoration import AttemptRestoration, RestorationFile, load_restoration
from langbench.experiments.runner import AttemptResult
from langbench.providers.access import AccessCheck
from langbench.providers.api import (
    OPENROUTER_SHELL_SCHEMA,
    SYSTEM_PROMPT,
    TOOL_DESCRIPTION,
    ToolCall,
    Turn,
    Usage,
)

Epochs = tuple[Path, Path, Plan, Plan, Catalog, Path]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def epochs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Epochs:
    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "parent-epoch",
            "variants": [catalog.variants()[0].id],
            "repetitions": 3,
            "completion": "compile-gated",
            "models": {
                "probe": {
                    "provider": "responses",
                    "model": "qwen/test",
                    "endpoint": "https://openrouter.ai/api/v1/responses",
                    "openrouter": {"only": ["test"]},
                    "recovery": {"strategy": "until-success"},
                }
            },
        }
    )
    old_source = {
        "harness/example.py": b"old source",
        "uv.lock": b"lock",
        "pyproject.toml": b"project",
        "containers/Dockerfile": b"runtime",
    }
    monkeypatch.setattr("langbench.experiments.plan.harness_evidence_files", lambda: old_source)
    parent = freeze(config, catalog, "sha256:test-runtime")
    root = tmp_path / "parent"
    (root / "definition").mkdir(parents=True)
    (root / "plan.json").write_text(parent.model_dump_json(indent=2))
    definition = root / "definition/nexus-evidence.zip"
    with zipfile.ZipFile(definition, "w") as archive:
        archive.writestr("plan.json", parent.model_dump_json(indent=2))
        for name, contents in old_source.items():
            archive.writestr(name, contents)
        for path in catalog.root.rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts:
                archive.writestr("tasks/" + str(path.relative_to(catalog.root)), path.read_bytes())
    attempt = parent.attempts[0]
    directory = root / "attempts" / attempt.id
    directory.mkdir(parents=True)
    result = AttemptResult(
        attempt=attempt,
        started_at="2026-11-08T00:00:00Z",
        image=parent.image,
        catalog_digest=parent.catalog_digest,
        harness_digest=parent.harness_digest,
        prompt_digest="synthetic",
        source_digest=None,
        status="budget_exhausted",
        error=None,
        turns=(),
        tool_calls=0,
        implementation_seconds=2,
        grade=None,
        total_tokens=None,
        cost_usd=None,
    )
    (directory / "result.json").write_text(result.model_dump_json())
    (directory / "provider.json").write_text("[]")
    archive_path = directory / "nexus-evidence.zip"
    with zipfile.ZipFile(archive_path, "w") as archive:
        for name in ("result.json", "provider.json"):
            archive.writestr("attempt/" + name, (directory / name).read_bytes())
    (root / "DRIVER-CLOSED.json").write_text(
        json.dumps(
            {
                "scheduled": 3,
                "recorded": 1,
                "pending": 2,
                "all_invocations_closed": True,
                "recorded_attempt_retries": 0,
                "partial_attempts": [],
                "plan_sha256": digest(root / "plan.json"),
            }
        )
    )
    audit = root / "audit.json"
    audit.write_text(
        json.dumps(
            {
                "canonical_run_id": "langbench-" + digest(definition)[:24] + "-run",
                "plan_sha256": digest(root / "plan.json"),
                "scheduled_denominator": 3,
                "recorded": 1,
                "audited": 1,
                "pending": 2,
                "writers_closed": True,
                "archive_verified_attempts": 1,
                "audit_issues": [],
                "definition_download": {
                    "artifact_id": "langbench-" + digest(definition)[:24] + "-evidence",
                    "sha256": digest(definition),
                    "bytes": definition.stat().st_size,
                    "download_exact": True,
                    "crc_passed": True,
                },
                "observations": [
                    {
                        "attempt_id": attempt.id,
                        "result_sha256": digest(directory / "result.json"),
                        "source_sha256": None,
                        "status": result.status,
                        "audit_issues": [],
                        "archive": {
                            "artifact_id": "langbench-" + digest(archive_path)[:24] + "-evidence",
                            "sha256": digest(archive_path),
                            "bytes": archive_path.stat().st_size,
                            "download_exact": True,
                            "crc_passed": True,
                        },
                    }
                ],
            }
        )
    )
    new_source = {**old_source, "harness/example.py": b"new recovery source"}
    monkeypatch.setattr("langbench.experiments.plan.harness_evidence_files", lambda: new_source)
    child = freeze(config.model_copy(update={"name": "child-epoch"}), catalog, parent.image)
    child_path = tmp_path / "child-plan.json"
    child_path.write_text(child.model_dump_json(indent=2))
    return root, child_path, child, parent, catalog, audit


def test_retains_every_terminal_observation_without_relabeling_or_resubmission(
    epochs: Epochs, tmp_path: Path
) -> None:
    root, child_path, child, parent, catalog, audit = epochs
    manifest = continuation.build_continuation(root, child_path, catalog, audit, {})
    path = tmp_path / "continuation.json"
    path.write_text(manifest.model_dump_json(indent=2))
    loaded = continuation.load_continuation(path, child, catalog)
    old_results = continuation.retained_results(loaded)
    assert len(old_results) == 1 and old_results[0].attempt.id == parent.attempts[0].id
    assert old_results[0].status == "budget_exhausted" and old_results[0].grade is None
    retained_child = loaded.retained[0].child_attempt_id
    selected = continuation.pending_continuation(loaded, child, tmp_path / "new", "reject")
    assert len(selected) == 2 and retained_child not in {a.id for a in selected}
    assert len(loaded.slots) == 3 and all(
        s.child_attempt_id != s.parent_attempt_id for s in loaded.slots
    )
    counts = continuation.logical_counts(loaded, child, tmp_path / "new")
    assert counts.recorded == 1 and counts.pending == 2 and counts.retained == 1


@pytest.mark.parametrize("change", ["budget", "factors", "order"])
def test_rejects_budget_reset_or_non_bijective_factors(epochs: Epochs, change: str) -> None:
    root, child_path, child, _, catalog, audit = epochs
    if change == "budget":
        config = child.config.model_copy(
            update={"budget": child.config.budget.model_copy(update={"max_seconds": 480})}
        )
        changed = freeze(config, catalog, child.image)
    elif change == "factors":
        changed = child.model_copy(update={"attempts": child.attempts[:-1]})
    else:
        changed = child.model_copy(update={"attempts": tuple(reversed(child.attempts))})
    child_path.write_text(changed.model_dump_json())
    with pytest.raises(ValueError, match="configuration|factor|budget"):
        continuation.build_continuation(root, child_path, catalog, audit, {})


def test_manifest_rejects_duplicate_or_filtered_imports_and_tampered_result(
    epochs: Epochs, tmp_path: Path
) -> None:
    root, child_path, child, _, catalog, audit = epochs
    manifest = continuation.build_continuation(root, child_path, catalog, audit, {})
    path = tmp_path / "continuation.json"
    duplicate = manifest.model_copy(update={"slots": (*manifest.slots, manifest.slots[0])})
    path.write_text(duplicate.model_dump_json())
    with pytest.raises(ValueError, match="duplicate|factor|coverage"):
        continuation.load_continuation(path, child, catalog)
    original = manifest.retained[0]
    filtered = continuation.FreshSlot(
        child_attempt_id=original.child_attempt_id, parent_attempt_id=original.parent_attempt_id
    )
    omitted = manifest.model_copy(
        update={"slots": tuple(filtered if s == original else s for s in manifest.slots)}
    )
    path.write_text(omitted.model_dump_json())
    with pytest.raises(ValueError, match="every|retained|terminal"):
        continuation.load_continuation(path, child, catalog)
    path.write_text(manifest.model_dump_json())
    result = original.result.path
    result.write_text(result.read_text() + " ")
    with pytest.raises(ValueError, match="hash|bytes|binding"):
        continuation.load_continuation(path, child, catalog)


def test_no_retained_execution_or_partial_child_retry_can_be_admitted(
    epochs: Epochs, tmp_path: Path
) -> None:
    root, child_path, child, _, catalog, audit = epochs
    manifest = continuation.build_continuation(root, child_path, catalog, audit, {})
    retained_id = manifest.retained[0].child_attempt_id
    retained = next(a for a in child.attempts if a.id == retained_id)
    with pytest.raises(ValueError, match="retained"):
        continuation.restoration_starts(manifest, (retained,))
    destination = tmp_path / "new"
    selected = continuation.pending_continuation(manifest, child, destination, "resume")
    (destination / selected[0].id).mkdir(parents=True)
    with pytest.raises(ValueError, match="incomplete|inspection"):
        continuation.pending_continuation(manifest, child, destination, "resume")


@pytest.mark.parametrize("bad", ["writer", "audit", "archive"])
def test_rejects_unclosed_or_unaudited_or_changed_parent_artifacts(
    epochs: Epochs, bad: str
) -> None:
    root, child_path, _, parent, catalog, audit = epochs
    if bad == "writer":
        path = root / "DRIVER-CLOSED.json"
        contents = json.loads(path.read_text())
        contents["all_invocations_closed"] = False
        path.write_text(json.dumps(contents))
    elif bad == "audit":
        contents = json.loads(audit.read_text())
        contents["audit_issues"] = ["not independently verified"]
        audit.write_text(json.dumps(contents))
    else:
        path = root / "attempts" / parent.attempts[0].id / "nexus-evidence.zip"
        path.write_bytes(path.read_bytes() + b"changed archive")
    with pytest.raises(ValueError, match="all_invocations_closed|audit|archive"):
        continuation.build_continuation(root, child_path, catalog, audit, {})


def test_restoration_approval_binds_context_and_maps_only_selected_child(
    epochs: Epochs, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root, child_path, child, parent, catalog, audit = epochs
    parent_attempt = parent.attempts[1]
    directory = root / "attempts" / parent_attempt.id
    directory.mkdir()
    checkpoint = directory / "pending-state.json"
    checkpoint.write_text('{"synthetic":true}')
    closed_path = root / "DRIVER-CLOSED.json"
    closed = json.loads(closed_path.read_text())
    closed["partial_attempts"] = [parent_attempt.id]
    closed_path.write_text(json.dumps(closed))
    approval = tmp_path / "restore.json"
    approved = {
        "approved": True,
        "parent_attempt_id": parent_attempt.id,
        "request_sha256": "1" * 64,
        "trace_prefix_sha256": "2" * 64,
        "files": [
            {
                "path": "pending-state.json",
                "sha256": digest(checkpoint),
                "bytes": checkpoint.stat().st_size,
            }
        ],
    }
    approval.write_text(json.dumps(approved))
    restored = cast(
        AttemptRestoration,
        SimpleNamespace(request_sha256="1" * 64, trace_prefix_sha256="2" * 64),
    )
    monkeypatch.setattr(continuation, "load_restoration", lambda *args: restored)
    manifest = continuation.build_continuation(
        root, child_path, catalog, audit, {parent_attempt.id: approval}
    )
    selected = continuation.pending_continuation(manifest, child, tmp_path / "new", "resume")
    starts = continuation.restoration_starts(manifest, selected)
    assert len(starts) == 1 and next(iter(starts.values())) is restored
    assert continuation.restoration_starts(manifest, ()) == {}
    approved["request_sha256"] = "3" * 64
    approval.write_text(json.dumps(approved))
    with pytest.raises(ValueError, match="request|prefix|context"):
        continuation.build_continuation(
            root, child_path, catalog, audit, {parent_attempt.id: approval}
        )


def test_cli_continuation_dispatches_only_unresolved_child_slots(
    epochs: Epochs, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench import cli

    root, child_path, child, parent, catalog, audit = epochs
    manifest = continuation.build_continuation(root, child_path, catalog, audit, {})
    path = tmp_path / "continuation.json"
    path.write_text(manifest.model_dump_json())
    checks = (
        AccessCheck(
            label="probe",
            provider="responses",
            requested_model="qwen/test",
            checked_at="2026-11-08T00:00:00Z",
            state="ready",
        ),
    )
    monkeypatch.setattr("langbench.cli._access", lambda _: checks)
    monkeypatch.setattr("langbench.cli.register_plan", lambda *args: "synthetic-child-run")
    monkeypatch.setenv("OPENROUTER_API_KEY", "SYNTHETIC-LOCAL-ONLY")
    selected: list[tuple[Attempt, ...]] = []
    starts: list[Mapping[str, AttemptRestoration] | None] = []

    def batch(
        plan: Plan,
        attempts: tuple[Attempt, ...],
        catalog: Catalog,
        destination: Path,
        credentials: Mapping[str, str],
        on_result: Callable[[AttemptResult], None],
        *,
        restorations: Mapping[str, AttemptRestoration] | None = None,
    ) -> BatchResult:
        selected.append(attempts)
        starts.append(restorations)
        return BatchResult(results=(), stopped_reason=None, pending=0)

    monkeypatch.setattr("langbench.cli.run_batch", batch)
    assert (
        cli.main(
            [
                "--tasks",
                str(catalog.root),
                "run",
                str(child_path),
                "--output",
                str(tmp_path / "child"),
                "--continuation",
                str(path),
            ]
        )
        == 0
    )
    retained = manifest.retained[0]
    expected = tuple(a for a in child.attempts if a.id != retained.child_attempt_id)
    assert selected == [expected] and starts == [{}]
    assert len(expected) == 2
    assert parent.attempts[0].id not in {a.id for a in expected}


def test_manifest_uses_real_checkpoint_directory_for_restoration_loader(
    epochs: Epochs, tmp_path: Path
) -> None:
    root, child_path, child, parent, catalog, audit = epochs
    before = parent.attempts[1]
    after = next(
        a
        for a in child.attempts
        if (a.variant, a.model, a.repetition) == (before.variant, before.model, before.repetition)
    )
    directory = root / "attempts" / before.id
    workspace = directory / "pending-workspace"
    catalog.materialize(catalog.variant(before.variant), workspace)
    prompt = "Implement the change in TASK.md. The complete public module is in /work."
    call = ToolCall(id="old-call", name="shell", command="cat /work/TASK.md")
    turn = Turn(
        text="",
        calls=(call,),
        usage=Usage(input=10, output=2),
        model="qwen/test",
        stop="completed",
        termination="tool_use",
    )
    response_item = {
        "type": "function_call",
        "call_id": call.id,
        "name": "shell",
        "arguments": json.dumps({"command": call.command}),
    }
    initial = [{"role": "user", "content": prompt}]
    feedback = {"type": "function_call_output", "call_id": call.id, "output": "synthetic read"}
    config = parent.config.models["probe"]
    assert config.openrouter is not None
    base = {
        "model": config.model,
        "instructions": SYSTEM_PROMPT,
        "store": False,
        "max_output_tokens": parent.config.budget.max_output_tokens,
        "provider": config.openrouter.model_dump(mode="json"),
        "tools": [
            {
                "type": "function",
                "name": "shell",
                "strict": True,
                "description": TOOL_DESCRIPTION,
                "parameters": OPENROUTER_SHELL_SCHEMA,
            }
        ],
    }
    trace = [
        {
            "request": {**base, "input": initial},
            "status_code": 200,
            "response": {
                "model": "qwen/test",
                "status": "completed",
                "output": [response_item],
                "usage": {"input_tokens": 10, "output_tokens": 2},
            },
        },
        {
            "request": {**base, "input": [*initial, response_item, feedback]},
            "status_code": 200,
            "response": {
                "model": "qwen/test",
                "status": "failed",
                "error": {"code": "server_error"},
                "output": [
                    {"type": "message", "content": [{"type": "output_text", "text": "The"}]}
                ],
            },
        },
    ]
    (directory / "prompt.txt").write_text(prompt)
    (directory / "turns.json").write_text(json.dumps([turn.model_dump(mode="json")]))
    (directory / "tools.json").write_text(
        json.dumps([{"id": call.id, "command": call.command, "output": "synthetic read"}])
    )
    (directory / "provider.json").write_text(json.dumps(trace))
    public = {
        str(p.relative_to(workspace)): {"state": "saved", "detail": digest(p)}
        for p in workspace.rglob("*")
        if p.is_file()
    }
    (directory / "pending-state.json").write_text(
        json.dumps(
            {
                "attempt": before.model_dump(mode="json"),
                "started_at": "2026-11-08T00:00:00Z",
                "image": parent.image,
                "catalog_digest": parent.catalog_digest,
                "harness_digest": parent.harness_digest,
                "reason": "provider-blocked",
                "next_prompt": "",
                "tool_results": [{"id": call.id, "output": "synthetic read"}],
                "implementation_seconds": 2,
                "infrastructure_seconds": 3,
                "compilation_checks": [],
                "public_files": public,
            }
        )
    )
    files = tuple(
        RestorationFile(
            path=str(p.relative_to(directory)), sha256=digest(p), bytes=p.stat().st_size
        )
        for p in sorted(directory.rglob("*"))
        if p.is_file()
    )
    restored = load_restoration(
        root / "plan.json", directory, child, after, digest(root / "plan.json"), files
    )
    approval = tmp_path / "approved-real-restore.json"
    approval.write_text(
        json.dumps(
            {
                "approved": True,
                "parent_attempt_id": before.id,
                "files": [f.model_dump(mode="json") for f in files],
                "request_sha256": restored.request_sha256,
                "trace_prefix_sha256": restored.trace_prefix_sha256,
            }
        )
    )
    closure_path = root / "DRIVER-CLOSED.json"
    closure = json.loads(closure_path.read_text())
    closure["partial_attempts"] = [before.id]
    closure_path.write_text(json.dumps(closure))
    manifest = continuation.build_continuation(
        root, child_path, catalog, audit, {before.id: approval}
    )
    starts = continuation.restoration_starts(manifest, (after,))
    assert starts[after.id].parent_attempt.id == before.id
    assert len(starts[after.id].turns) == 1 and starts[after.id].implementation_seconds == 2
