# @feature experiments
# @spec docs/features/experiments.md
# @boundary Local MockTransport responses exercise sealed file-editing checkpoint recovery.
import hashlib
import json
import time
from pathlib import Path

import httpx
import pytest
from pydantic import JsonValue
from source_control_restore_fixture import sealed_checkpoint

from langbench.execution.sandbox import CommandResult
from langbench.execution.workspace import WorkspaceEditor
from langbench.experiments import runner
from langbench.experiments.continuation import FileBinding
from langbench.experiments.plan import Plan
from langbench.experiments.restoration import RestorationFile
from langbench.providers.api import (
    ModelConfig,
    ProviderResumeState,
    Purpose,
)
from langbench.providers.recovery import ProviderBlocked, ProviderDeadline
from scripts.source_control_restore import (
    CheckpointManifest,
    WorkspaceResumeSession,
    load_workspace_restoration,
)


@pytest.mark.parametrize(
    "checked,empty", ((False, False), (True, False), (False, True), (True, True))
)
def test_native_resume_keeps_original_id_context_and_budgets(
    tmp_path: Path, checked: bool, empty: bool
) -> None:
    binding, catalog, manifest = sealed_checkpoint(tmp_path, checked, empty)
    before = {p: p.read_bytes() for p in binding.parent_directory.rglob("*") if p.is_file()}
    restored = load_workspace_restoration(binding, catalog, manifest)
    assert restored.parent_attempt == restored.child_attempt
    assert restored.implementation_seconds == 12 and restored.infrastructure_seconds == 30
    assert len(restored.turns) == (0 if empty else 2 if checked else 1)
    assert len(restored.tools) == (0 if empty else 1)
    plan = Plan.model_validate_json(binding.plan.read_bytes())
    seen = []

    def answer(request: httpx.Request) -> httpx.Response:
        seen.append(json.loads(request.content))
        return httpx.Response(
            200,
            json=dict(
                model="probe",
                status="completed",
                output=[],
                usage={"input_tokens": 1, "output_tokens": 1},
            ),
        )

    with httpx.Client(transport=httpx.MockTransport(answer)) as client:
        session = WorkspaceResumeSession(
            plan.config.models["probe"],
            "",
            client,
            restored.provider,
            max_reported_tokens=plan.config.budget.max_reported_tokens,
        )
        cap = restored.provider.request["max_output_tokens"]
        assert isinstance(cap, int)
        turn = session.turn("", (), cap, 100)
    assert seen == [restored.provider.request]
    assert session.trace[:-1] == list(restored.provider.trace)
    assert turn.usage is not None and turn.usage.total == 2
    assert all(path.read_bytes() == contents for path, contents in before.items())
    receipt = restored.receipt(plan, "2026-11-24T01:00:00Z")
    assert receipt["parent_checkpoint_path"] == str(binding.parent_directory)
    assert receipt["checkpoint_manifest_sha256"] == manifest.sha256


def test_changed_checkpoint_is_rejected(tmp_path: Path) -> None:
    binding, catalog, manifest = sealed_checkpoint(tmp_path, False, False)
    (binding.parent_directory / "turns.json").write_text("[]")
    with pytest.raises(ValueError, match="hash|bytes"):
        load_workspace_restoration(binding, catalog, manifest)


def test_retired_wire_usage_consumes_future_budget_without_changing_old_turns(
    tmp_path: Path,
) -> None:
    binding, catalog, manifest = sealed_checkpoint(tmp_path, False, False)
    restored = load_workspace_restoration(binding, catalog, manifest)
    plan = Plan.model_validate_json(binding.plan.read_bytes())
    retired: dict[str, JsonValue] = {
        "request": restored.provider.request,
        "status_code": 200,
        "response": {
            "model": "probe",
            "status": "completed",
            "output": [],
            "usage": {"input_tokens": 8500, "output_tokens": 350},
        },
    }
    state = ProviderResumeState(
        request=restored.provider.request, trace=(*restored.provider.trace, retired)
    )
    seen = []

    def answer(request: httpx.Request) -> httpx.Response:
        seen.append(json.loads(request.content))
        usage = (
            {"input_tokens": 1, "output_tokens": 2}
            if len(seen) == 1
            else {"input_tokens": 80, "output_tokens": 52}
        )
        return httpx.Response(
            200, json={"model": "probe", "status": "completed", "output": [], "usage": usage}
        )

    with httpx.Client(transport=httpx.MockTransport(answer)) as client:
        session = WorkspaceResumeSession(
            plan.config.models["probe"], "", client, state, max_reported_tokens=9000
        )
        first = session.turn("", (), 35, 100)
        second = session.turn("", (), 2000, 100)
        assert first.cumulative_tokens == 8868 and second.cumulative_tokens == 9000
        assert seen[0] == restored.provider.request and seen[1]["max_output_tokens"] == 132
        with pytest.raises(ProviderDeadline, match="token budget"):
            session.turn("", (), 100, 100)
    assert len(seen) == 2 and state.trace == (*restored.provider.trace, retired)
    assert sum(turn.usage.total for turn in restored.turns if turn.usage is not None) == 15


@pytest.mark.parametrize("checked", (False, True))
def test_frozen_runner_resumes_with_remaining_budgets_and_no_live_old_tool_calls(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, checked: bool
) -> None:
    binding, catalog, manifest = sealed_checkpoint(tmp_path, checked, False)
    restored = load_workspace_restoration(binding, catalog, manifest)
    plan = Plan.model_validate_json(binding.plan.read_bytes())
    seen = []

    def answer(request: httpx.Request) -> httpx.Response:
        seen.append((json.loads(request.content), request.extensions["timeout"]["read"]))
        return httpx.Response(
            200,
            json=dict(
                model="probe",
                status="completed",
                output=[],
                usage={"input_tokens": 1, "output_tokens": 1},
            ),
        )

    def factory(
        config: ModelConfig,
        api_key: str,
        client: httpx.Client,
        purpose: Purpose,
        trace_path: Path,
        resume: object,
    ) -> WorkspaceResumeSession:
        assert purpose == Purpose.EDIT_WORKSPACE and resume == restored.provider
        return WorkspaceResumeSession(
            config,
            api_key,
            client,
            restored.provider,
            trace_path,
            restored.rejected_call_ids,
            max_reported_tokens=plan.config.budget.max_reported_tokens,
        )

    monkeypatch.setattr(runner, "create_session", factory)
    monkeypatch.setattr(runner, "DockerSandbox", lambda *args, **kwargs: object())
    monkeypatch.setattr(
        runner,
        "compile_submission",
        lambda *args: CommandResult(status="exited", exit_code=0, stdout="", stderr="", seconds=0),
    )
    graded = []
    monkeypatch.setattr(runner, "grade", lambda _c, _v, source, *args: graded.append(source))
    monkeypatch.setattr(time, "monotonic", lambda: 1000.0)

    def old_tool(*args: object) -> str:
        raise AssertionError("Old model tool call was replayed during live continuation")

    monkeypatch.setattr(WorkspaceEditor, "perform", old_tool)
    destination = tmp_path / "continued"
    with httpx.Client(transport=httpx.MockTransport(answer)) as client:
        result = runner.run_attempt(
            plan, restored.child_attempt, catalog, destination, "", client, restoration=restored
        )
    assert seen == [(restored.provider.request, 8)]
    assert seen[0][0]["max_output_tokens"] == (20 if checked else 35)
    assert result.turns[:-1] == restored.turns and result.tool_calls == len(restored.tools)
    assert result.known_tokens == (32 if checked else 17)
    assert result.implementation_seconds == pytest.approx(12, abs=0.01)
    assert result.infrastructure_seconds >= 30 and graded == ["captured source"]
    assert json.loads((destination / "provider.json").read_bytes())[:-1] == list(
        restored.provider.trace
    )


@pytest.mark.parametrize("kind", ("tool", "truncated", "refused", "invalid", "mismatch"))
def test_saved_response_is_consumed_once_without_a_new_request_or_charge(
    tmp_path: Path, kind: str
) -> None:
    binding, catalog, manifest = sealed_checkpoint(tmp_path, False, False)
    saved = load_workspace_restoration(binding, catalog, manifest)
    plan = Plan.model_validate_json(binding.plan.read_bytes())
    raw: dict[str, JsonValue]
    if kind == "truncated":
        raw = {
            "model": "probe",
            "status": "incomplete",
            "incomplete_details": {"reason": "max_output_tokens"},
            "output": [],
        }
    elif kind == "refused":
        raw = {
            "model": "probe",
            "status": "completed",
            "output": [{"type": "message", "content": [{"type": "refusal", "refusal": "no"}]}],
        }
    elif kind == "invalid":
        raw = {
            "model": "probe",
            "status": "completed",
            "output": [
                {
                    "type": "function_call",
                    "call_id": "late-valid",
                    "name": "read_file",
                    "arguments": '{"path":"solution.py","offset":0}',
                },
                {
                    "type": "function_call",
                    "call_id": "late-invalid",
                    "name": "",
                    "arguments": "broken",
                },
            ],
        }
    else:
        raw = {
            "model": "probe",
            "status": "completed",
            "output": [
                {
                    "type": "function_call",
                    "call_id": "late-write",
                    "name": "write_solution",
                    "arguments": '{"source":"later source"}',
                }
            ],
        }
    raw["usage"] = {"input_tokens": 140, "output_tokens": 10}
    event: dict[str, JsonValue] = {
        "request": saved.provider.request,
        "status_code": 200,
        "response": raw,
    }
    if kind == "mismatch":
        event["request"] = {**saved.provider.request, "instructions": "changed"}
    state = ProviderResumeState(
        request=saved.provider.request, trace=(*saved.provider.trace, event)
    )
    seen = []

    def network(request: httpx.Request) -> httpx.Response:
        seen.append(json.loads(request.content))
        return httpx.Response(
            200,
            json={
                "model": "probe",
                "status": "completed",
                "output": [],
                "usage": {"input_tokens": 1, "output_tokens": 1},
            },
        )

    with httpx.Client(transport=httpx.MockTransport(network)) as client:
        session = WorkspaceResumeSession(
            plan.config.models["probe"],
            "",
            client,
            state,
            max_reported_tokens=100,
            buffered_response_index=len(state.trace) - 1,
        )
        if kind == "mismatch":
            with pytest.raises(ProviderBlocked, match="exact pending request"):
                session.turn("", (), 35, 100)
            assert not seen and session.trace == list(state.trace)
            return
        turn = session.turn("", (), 35, 100)
        assert not seen and session.trace == list(state.trace)
        assert turn.cumulative_tokens == 165 and turn.usage is not None and turn.usage.total == 150
        expected = {
            "tool": "tool_use",
            "truncated": "truncated",
            "refused": "refused",
            "invalid": "tool_use",
        }[kind]
        assert turn.termination == expected
        if kind == "invalid":
            assert turn.calls[0].name == "read_file" and turn.calls[0].error is None
            assert (
                turn.calls[1].name == ""
                and turn.calls[1].error == "expected an advertised file operation and its arguments"
            )
        with pytest.raises(ProviderDeadline, match="token budget"):
            session.turn("", (), 35, 100)
    assert saved.turns == load_workspace_restoration(binding, catalog, manifest).turns


def test_buffered_reply_then_normal_network_recovery_is_single_use(tmp_path: Path) -> None:
    binding, catalog, manifest = sealed_checkpoint(tmp_path, False, False)
    saved = load_workspace_restoration(binding, catalog, manifest)
    plan = Plan.model_validate_json(binding.plan.read_bytes())
    raw: dict[str, JsonValue] = {
        "model": "probe",
        "status": "completed",
        "output": [],
        "usage": {"input_tokens": 10, "output_tokens": 5},
    }
    state = ProviderResumeState(
        request=saved.provider.request,
        trace=(
            *saved.provider.trace,
            {"request": saved.provider.request, "status_code": 200, "response": raw},
        ),
    )
    seen = []

    def network(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json=raw)

    with httpx.Client(transport=httpx.MockTransport(network)) as client:
        session = WorkspaceResumeSession(
            plan.config.models["probe"],
            "",
            client,
            state,
            max_reported_tokens=1000,
            buffered_response_index=len(state.trace) - 1,
        )
        first = session.turn("", (), 35, 100)
        assert not seen and len(session.trace) == 2 and first.cumulative_tokens == 30
        second = session.turn("", (), 35, 100)
        assert len(seen) == 1 and len(session.trace) == 3 and second.cumulative_tokens == 45


def test_buffered_write_runs_once_in_frozen_loop_without_new_dispatch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    binding, catalog, manifest = sealed_checkpoint(tmp_path, False, False)
    old = load_workspace_restoration(binding, catalog, manifest)
    plan = Plan.model_validate_json(binding.plan.read_bytes())
    raw: dict[str, JsonValue] = {
        "model": "probe",
        "status": "completed",
        "output": [
            {
                "type": "function_call",
                "call_id": "late-write",
                "name": "write_solution",
                "arguments": '{"source":"late source"}',
            }
        ],
        "usage": {"input_tokens": 140, "output_tokens": 10},
    }
    trace: list[JsonValue] = [
        *old.provider.trace,
        {"request": old.provider.request, "status_code": 200, "response": raw},
    ]
    (binding.parent_directory / "provider.json").write_text(json.dumps(trace))
    changed = binding.model_copy(
        update={
            "files": tuple(
                RestorationFile(
                    path=str(p.relative_to(binding.parent_directory)),
                    sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
                    bytes=p.stat().st_size,
                )
                for p in sorted(binding.parent_directory.rglob("*"))
                if p.is_file()
            )
        }
    )
    approval = CheckpointManifest.model_validate_json(manifest.read())
    manifest.path.write_text(
        approval.model_copy(
            update={
                "checkpoints": tuple(
                    changed if b.attempt_id == changed.attempt_id else b
                    for b in approval.checkpoints
                )
            }
        ).model_dump_json()
    )
    saved = load_workspace_restoration(changed, catalog, FileBinding.capture(manifest.path))
    assert saved.buffered_response_index == 1 and not saved.retired_response_indices

    def factory(
        config: ModelConfig,
        key: str,
        client: httpx.Client,
        purpose: Purpose,
        trace_path: Path,
        resume: ProviderResumeState,
    ) -> WorkspaceResumeSession:
        return WorkspaceResumeSession(
            config,
            key,
            client,
            resume,
            trace_path,
            max_reported_tokens=plan.config.budget.max_reported_tokens,
            buffered_response_index=saved.buffered_response_index,
        )

    monkeypatch.setattr(runner, "create_session", factory)
    monkeypatch.setattr(runner, "DockerSandbox", lambda *args, **kwargs: object())
    graded = []
    monkeypatch.setattr(runner, "grade", lambda _c, _v, source, *args: graded.append(source))
    monkeypatch.setattr(time, "monotonic", lambda: 1000.0)
    original = WorkspaceEditor.perform
    calls = []

    def perform(editor: WorkspaceEditor, name: str, arguments: str) -> str:
        calls.append(name)
        return original(editor, name, arguments)

    monkeypatch.setattr(WorkspaceEditor, "perform", perform)

    def network(request: httpx.Request) -> httpx.Response:
        raise AssertionError("Already-paid response must not be requested again")

    destination = tmp_path / "continued"
    with httpx.Client(transport=httpx.MockTransport(network)) as client:
        result = runner.run_attempt(
            plan, saved.child_attempt, catalog, destination, "", client, restoration=saved
        )
    assert calls == ["write_solution"] and graded == ["late source"]
    assert result.turns[:-1] == saved.turns and len(result.turns) == 2
    assert result.known_tokens == 165 and result.status == "budget_exhausted"
    assert json.loads((destination / "provider.json").read_bytes()) == list(saved.provider.trace)
