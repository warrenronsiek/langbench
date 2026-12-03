# @feature providers
# @spec docs/features/providers.md
# @boundary Synthetic complete provider requests and raw trace prefixes; no model execution.
import copy
import json
from pathlib import Path
from typing import Any

import httpx
import pytest

from langbench.providers.api import (
    OPENROUTER_SHELL_SCHEMA,
    SYSTEM_PROMPT,
    TOOL_DESCRIPTION,
    ModelConfig,
    OpenRouterRouting,
    ProviderResumeState,
    Purpose,
    RecoveryPolicy,
    ToolResult,
)


def config() -> ModelConfig:
    return ModelConfig(
        provider="responses",
        model="pinned-test",
        endpoint="https://openrouter.ai/api/v1/responses",
        reasoning_effort="none",
        openrouter=OpenRouterRouting(only=("deepinfra/fp8",), quantizations=("fp8",)),
        recovery=RecoveryPolicy(),
    )


def ready_request() -> dict[str, Any]:
    routing = config().openrouter
    assert routing is not None
    return dict(
        model="pinned-test",
        instructions=SYSTEM_PROMPT,
        store=False,
        max_output_tokens=100,
        input=[
            {"role": "user", "content": "implement the original task"},
            {
                "type": "function_call",
                "call_id": "old-call",
                "name": "shell",
                "arguments": '{"command":"cat /work/TASK.md"}',
            },
            {
                "type": "function_call_output",
                "call_id": "old-call",
                "output": "old feedback already delivered",
            },
        ],
        tools=[
            dict(
                type="function",
                name="shell",
                strict=True,
                description=TOOL_DESCRIPTION,
                parameters=copy.deepcopy(OPENROUTER_SHELL_SCHEMA),
            )
        ],
        provider=routing.model_dump(mode="json"),
        reasoning=dict(effort="none"),
    )


def completion() -> dict[str, Any]:
    return dict(
        model="pinned-test",
        status="completed",
        output=[dict(type="message", content=[dict(type="output_text", text="DONE")])],
        usage=None,
    )


def checkpoint() -> ProviderResumeState:
    request = ready_request()
    failed: dict[str, Any] = dict(
        status="failed",
        error=dict(code="server_error"),
        output=[dict(type="text", text="The")],
        usage=dict(input_tokens=5, output_tokens=1, cost="0.02"),
    )
    late = {
        **completion(),
        "output": [
            dict(
                type="function_call",
                name="shell",
                call_id="retired-late-call",
                arguments='{"command":"never replay this old call"}',
            )
        ],
    }
    return ProviderResumeState(
        request=request,
        trace=(
            {
                "request": copy.deepcopy(request),
                "route_wait_seconds": 500,
                "status_code": 200,
                "response": failed,
            },
            {
                "request": copy.deepcopy(request),
                "route_wait_seconds": 1000,
                "status_code": 200,
                "response": late,
            },
        ),
    )


def test_public_restore_preserves_raw_prefix_and_dispatches_ready_context_once(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from langbench.providers import recovery
    from langbench.providers.session import SessionGroup, resume_session

    monkeypatch.setattr(recovery, "_ROUTES", {})
    state = checkpoint()
    original = copy.deepcopy(state.model_dump(mode="json"))
    packets: list[dict[str, Any]] = []
    path = tmp_path / "provider.json"

    def respond(request: httpx.Request) -> httpx.Response:
        packets.append(json.loads(request.content))
        durable = json.loads(path.read_text())
        assert durable[:2] == original["trace"]
        if len(packets) == 1:
            return httpx.Response(
                200,
                json={
                    **completion(),
                    "output": [
                        dict(
                            type="function_call",
                            name="shell",
                            call_id="new-call",
                            arguments='{"command":"printf NEW"}',
                        )
                    ],
                },
            )
        return httpx.Response(200, json=completion())

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        session = resume_session(config(), "key", client, Purpose.IMPLEMENT, state, trace_path=path)
        group = SessionGroup()
        group.add(session)
        first = session.turn("", (), 100, 30)
        assert [call.id for call in first.calls] == ["new-call"]
        assert first.infrastructure_seconds < 0.1
        assert packets[0] == original["request"]
        done = session.turn("", (ToolResult(id="new-call", output="new feedback"),), 100, 30)
        group.remove(session)
        session.close()
    assert done.text == "DONE" and len(packets) == 2
    assert state.model_dump(mode="json") == original
    assert json.loads(json.dumps(session.trace))[:2] == original["trace"]
    assert len(session.trace) == 4
    assert "retired-late-call" not in json.dumps(packets)
    assert "The" not in json.dumps([packet["input"] for packet in packets])
    assert json.dumps(packets[1]).count("old feedback already delivered") == 1
    assert json.dumps(packets[1]).count('"call_id": "new-call"') == 2


@pytest.mark.parametrize("mismatch", ["model", "route", "max_output", "prompt", "feedback"])
def test_first_resumed_request_must_match_before_network_or_prefix_mutation(mismatch: str) -> None:
    from langbench.providers.api import ProviderBlocked
    from langbench.providers.session import create_session

    state = checkpoint()
    original = state.model_dump(mode="json")
    cfg = config()
    if mismatch == "model":
        cfg = cfg.model_copy(update=dict(model="different-model"))
    if mismatch == "route":
        cfg = cfg.model_copy(
            update=dict(openrouter=OpenRouterRouting(only=("other/fp8",), quantizations=("fp8",)))
        )
    requests = 0

    def forbidden(request: httpx.Request) -> httpx.Response:
        nonlocal requests
        requests += 1
        raise AssertionError("Mismatched restore reached paid boundary")

    with httpx.Client(transport=httpx.MockTransport(forbidden)) as client:
        session = create_session(cfg, "key", client, resume=state)
        with pytest.raises(ProviderBlocked, match="restor|request|feedback"):
            session.turn(
                "duplicate prompt" if mismatch == "prompt" else "",
                (ToolResult(id="old-call", output="duplicate feedback"),)
                if mismatch == "feedback"
                else (),
                99 if mismatch == "max_output" else 100,
                30,
            )
    assert requests == 0 and state.model_dump(mode="json") == original
    assert json.loads(json.dumps(session.trace)) == original["trace"]


def test_cancelled_session_group_stops_restored_request_before_dispatch() -> None:
    from langbench.providers.api import ProviderBlocked
    from langbench.providers.session import SessionGroup, create_session

    def forbidden(request: httpx.Request) -> httpx.Response:
        raise AssertionError("Cancelled restore reached paid boundary")

    with httpx.Client(transport=httpx.MockTransport(forbidden)) as client:
        session = create_session(config(), "key", client, resume=checkpoint())
        group = SessionGroup()
        group.cancel()
        group.add(session)
        with pytest.raises(ProviderBlocked, match="cancelled"):
            session.turn("", (), 100, 30)


@pytest.mark.parametrize("unsupported", ["anthropic", "no-recovery", "assessment", "missing-input"])
def test_restore_rejects_unsupported_transport_purpose_or_missing_native_context(
    unsupported: str,
) -> None:
    from langbench.providers.api import ProviderResumeState
    from langbench.providers.session import resume_session

    cfg, purpose, state = config(), Purpose.IMPLEMENT, checkpoint()
    if unsupported == "anthropic":
        cfg = ModelConfig(provider="anthropic", model="pinned-test", recovery=RecoveryPolicy())
    if unsupported == "no-recovery":
        cfg = cfg.model_copy(update=dict(recovery=None))
    if unsupported == "assessment":
        purpose = Purpose.ASSESS
    if unsupported == "missing-input":
        state = ProviderResumeState(request={"model": "pinned-test"}, trace=())
    with httpx.Client(transport=httpx.MockTransport(lambda request: httpx.Response(500))) as client:
        with pytest.raises(ValueError, match="restor|Responses|input|implement"):
            resume_session(cfg, "key", client, purpose, state)
