# @feature experiments
# @spec docs/features/experiments.md
# @boundary Saved sanitized native events and fake CLI dispatches exercise one recovery only.
import json
from pathlib import Path

import pytest

from langbench.providers.api import (
    ModelConfig,
    ProviderError,
    ProviderResumeState,
    Purpose,
    ToolResult,
    Turn,
)
from langbench.providers.claude_cli import ClaudeCliSession
from langbench.providers.recovery import ProviderDeadline
from scripts import source_control_native_restore as native

FIXTURE = Path("tests/fixtures/native-sleep")


def session(tmp_path: Path) -> native.NativeContinuation:
    trace = json.loads((FIXTURE / "provider.json").read_bytes())
    config = ModelConfig.model_validate_json((FIXTURE / "config.json").read_bytes())
    state = ProviderResumeState(request=json.loads(trace[-1]["request"]), trace=tuple(trace))
    return native.NativeContinuation(
        config, Purpose.EDIT_WORKSPACE, state, tmp_path / "provider.json"
    )


def test_recovery_retries_exact_payload_with_shared_time_and_cumulative_wire_budget(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    restored = session(tmp_path)
    prefix = json.loads(json.dumps(restored.trace))
    calls = []
    clock = [0.0]
    monkeypatch.setattr(native, "monotonic", lambda: clock[0])
    monkeypatch.setattr(
        restored._cli._cancelled,
        "wait",
        lambda delay: clock.__setitem__(0, clock[0] + delay) or False,
    )

    def dispatch(
        cli: ClaudeCliSession,
        prompt: str,
        results: tuple[ToolResult, ...],
        cap: int | None,
        timeout: float,
    ) -> Turn:
        calls.append((prompt, results, cap, timeout))
        wire = json.loads(json.dumps(prefix[1] if len(calls) == 1 else prefix[0]))
        wire["request"] = json.dumps({"messages": cli._messages}, ensure_ascii=False)
        cli.trace.append(wire)
        clock[0] += 3.0 if len(calls) == 1 else 2.0
        if len(calls) == 1:
            raise ProviderError("Claude Code could not verify the served model")
        return ClaudeCliSession.decode_turn(wire["events"], "claude-haiku-5-5", wire["exit_code"])

    monkeypatch.setattr(ClaudeCliSession, "turn", dispatch)
    turn = restored.turn("", (), 8192, 10)
    assert len(calls) == 2 and calls[0][3] == 10 and calls[1][3] == 6
    observed = json.loads((tmp_path / "provider.json").read_bytes())
    assert json.loads(observed[-1]["request"]) == json.loads(prefix[-1]["request"])
    assert restored.trace[:2] == prefix
    assert turn.cumulative_tokens == 4275 + 2164 + 2111
    assert json.loads((FIXTURE / "turns.json").read_bytes())[0]["cumulative_tokens"] is None
    assert len(json.loads((tmp_path / "provider.json").read_bytes())) == 4


def test_no_dispatch_when_all_wire_usage_exhausts_budget(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    restored = session(tmp_path)
    wire = json.loads(json.dumps(restored.trace[0]))
    result = next(e for e in wire["events"] if e["type"] == "result")
    result["usage"].update(
        input_tokens=19725,
        output_tokens=0,
        cache_read_input_tokens=0,
        cache_creation_input_tokens=0,
    )
    restored.trace.append(wire)
    monkeypatch.setattr(ClaudeCliSession, "turn", lambda *_: pytest.fail("No request is permitted"))
    with pytest.raises(ProviderDeadline, match="wire token budget"):
        restored.turn("", (), 8192, 10)


@pytest.mark.parametrize(
    "defect", ["wrong-model", "wrong-auth", "unexpected-tools", "unknown-error"]
)
def test_other_failures_are_not_retryable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, defect: str
) -> None:
    restored = session(tmp_path)
    wire = json.loads(json.dumps(restored.trace[-1]))
    init = next(e for e in wire["events"] if e["type"] == "system" and e.get("subtype") == "init")
    if defect == "wrong-model":
        next(e for e in wire["events"] if e["type"] == "assistant")["message"]["model"] = (
            "other-model"
        )
    elif defect == "wrong-auth":
        init["apiKeySource"] = "api-key"
    elif defect == "unexpected-tools":
        init["tools"] = ["ReadFile"]
    else:
        next(e for e in wire["events"] if e.get("error") == "server_error")["message"]["content"][
            0
        ]["text"] = "Unknown failure"
    calls = []

    def dispatch(cli: ClaudeCliSession, *_: object) -> Turn:
        calls.append(True)
        cli.trace.append(wire)
        raise ProviderError("not retryable")

    monkeypatch.setattr(ClaudeCliSession, "turn", dispatch)
    with pytest.raises(ProviderError):
        restored.turn("", (), 8192, 10)
    assert len(calls) == 1


def test_modified_prefix_or_native_source_cannot_be_admitted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(native, "BASE_CLI_SHA256", "0" * 64)
    with pytest.raises(ProviderError, match="source changed"):
        session(tmp_path)


def test_pending_payload_cannot_receive_new_instructions(tmp_path: Path) -> None:
    restored = session(tmp_path)
    with pytest.raises(ProviderError, match="ready request changed"):
        restored.turn("new instructions", (), 8192, 10)


def test_output_cap_uses_all_wire_usage_not_only_accepted_turns(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    restored = session(tmp_path)
    wire = json.loads(json.dumps(restored.trace[0]))
    reply = next(e for e in wire["events"] if e["type"] == "result")
    reply["usage"].update(
        input_tokens=18000,
        output_tokens=0,
        cache_read_input_tokens=0,
        cache_creation_input_tokens=0,
    )
    restored.trace.append(wire)
    caps = []

    def dispatch(
        cli: ClaudeCliSession,
        prompt: str,
        results: tuple[ToolResult, ...],
        cap: int | None,
        timeout: float,
    ) -> Turn:
        caps.append(cap)
        successful = json.loads((FIXTURE / "provider.json").read_bytes())[0]
        cli.trace.append(successful)
        return ClaudeCliSession.decode_turn(successful["events"], "claude-haiku-5-5", 0)

    monkeypatch.setattr(ClaudeCliSession, "turn", dispatch)
    restored.turn("", (), 8192, 10)
    assert caps == [1725]


def test_failed_sleep_cannot_reset_remaining_timeout(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    restored = session(tmp_path)
    clock = [0.0]
    calls = []
    monkeypatch.setattr(native, "monotonic", lambda: clock[0])

    def dispatch(cli: ClaudeCliSession, *_: object) -> Turn:
        calls.append(True)
        cli.trace.append(json.loads((FIXTURE / "provider.json").read_bytes())[-1])
        clock[0] = 10.0
        raise ProviderError("interrupted")

    monkeypatch.setattr(ClaudeCliSession, "turn", dispatch)
    with pytest.raises(ProviderDeadline, match="remaining budget"):
        restored.turn("", (), 8192, 10)
    assert len(calls) == 1
