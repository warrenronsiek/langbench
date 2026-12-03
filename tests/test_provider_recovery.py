# @feature providers
# @spec docs/features/providers.md
# @boundary Mock HTTP exchanges and fake clocks expose provider recovery behavior.
import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from email.utils import format_datetime
from pathlib import Path
from typing import Any

import httpx
import pytest


@dataclass
class Clock:
    seconds: float = 0
    sleeps: list[float] = field(default_factory=list)

    def monotonic(self) -> float:
        return self.seconds

    def wall(self) -> float:
        return 1_700_000_000 + self.seconds

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.seconds += seconds


def fake_clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    from langbench.providers import recovery

    clock = Clock()
    monkeypatch.setattr(recovery, "monotonic", clock.monotonic)
    monkeypatch.setattr(recovery, "wall_time", clock.wall)
    monkeypatch.setattr(recovery, "sleep", clock.sleep)
    monkeypatch.setattr(recovery, "uniform", lambda low, high: high)
    monkeypatch.setattr(recovery, "_ROUTES", {})
    return clock


def success() -> dict[str, Any]:
    return {
        "model": "pinned-test",
        "status": "completed",
        "output": [{"type": "message", "content": [{"type": "output_text", "text": "DONE"}]}],
        "usage": {
            "input_tokens": 7,
            "output_tokens": 3,
            "input_tokens_details": {"cached_tokens": 0},
            "cost": "0.001",
        },
    }


def test_recovery_survives_more_than_three_failures_and_durably_preserves_each_call(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    from langbench.providers.api import (
        ModelConfig,
        OpenRouterRouting,
        ProviderSession,
        RecoveryPolicy,
    )

    clock = fake_clock(monkeypatch)
    packets: list[dict[str, Any]] = []
    trace_path = tmp_path / "provider.json"

    def respond(request: httpx.Request) -> httpx.Response:
        packets.append(json.loads(request.content))
        durable = json.loads(trace_path.read_text())
        assert len(durable) == len(packets)
        if len(packets) <= 5:
            clock.seconds += 0.5
            return httpx.Response(
                503,
                text="remote body with secret-key must not be retained",
                headers={"Retry-After": "3", "X-Secret": "secret-key"} if len(packets) == 1 else {},
            )
        assert all(event["status_code"] == 503 for event in durable[:5])
        clock.seconds += 1
        return httpx.Response(200, json=success())

    config = ModelConfig(
        provider="responses",
        model="pinned-test",
        endpoint="https://openrouter.ai/api/v1/responses",
        openrouter=OpenRouterRouting(only=("deepinfra/fp8",)),
        recovery=RecoveryPolicy(),
    )
    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        session = ProviderSession(config, "secret-key", client, trace_path=trace_path)
        turn = session.turn("implement", (), 100, 30)
    assert turn.text == "DONE"
    assert turn.usage is not None and turn.usage.total == 10
    assert turn.infrastructure_seconds == pytest.approx(65.5)
    assert len(packets) == 6 and all(packet == packets[0] for packet in packets)
    trace = json.loads(json.dumps(session.trace))
    assert [event["recovery"]["delay_seconds"] for event in trace[:5]] == [3, 4, 8, 16, 32]
    assert all("response" not in event for event in trace[:5])
    retained = trace_path.read_text()
    assert "secret-key" not in retained and "X-Secret" not in retained
    assert json.loads(retained) == session.trace


def test_recovery_honors_http_date_retry_after_beyond_backoff_cap(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from langbench.providers.api import ModelConfig, ProviderSession, RecoveryPolicy

    clock = fake_clock(monkeypatch)
    calls = 0

    def respond(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            date = datetime.fromtimestamp(clock.wall() + 17, UTC)
            return httpx.Response(429, headers={"Retry-After": format_datetime(date, usegmt=True)})
        return httpx.Response(200, json=success())

    config = ModelConfig(
        provider="responses",
        model="pinned-test",
        recovery=RecoveryPolicy(initial_backoff_seconds=2, max_backoff_seconds=4),
    )
    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        session = ProviderSession(config, "key", client)
        turn = session.turn("implement", (), 100, 30)
    assert calls == 2 and turn.infrastructure_seconds == 17
    trace = json.loads(json.dumps(session.trace))
    assert trace[0]["retry_after_seconds"] == 17
    assert trace[0]["recovery"]["delay_seconds"] == 17


@pytest.mark.parametrize("code", ["server_error", "rate_limit_exceeded"])
def test_recovery_retries_failed_envelopes_without_committing_them(
    monkeypatch: pytest.MonkeyPatch, code: str
) -> None:
    from langbench.providers.api import ModelConfig, ProviderSession, RecoveryPolicy

    fake_clock(monkeypatch)
    packets: list[dict[str, Any]] = []

    def respond(request: httpx.Request) -> httpx.Response:
        packets.append(json.loads(request.content))
        return httpx.Response(
            200,
            json=success()
            if len(packets) > 1
            else {
                "model": "unknown",
                "status": "failed",
                "output": [],
                "usage": None,
                "error": {"code": code, "message": "unavailable"},
            },
        )

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        session = ProviderSession(
            ModelConfig(provider="responses", model="pinned-test", recovery=RecoveryPolicy()),
            "key",
            client,
        )
        turn = session.turn("implement", (), 100, 30)
    assert turn.text == "DONE" and len(packets) == 2
    assert packets[0] == packets[1]
    trace = json.loads(json.dumps(session.trace))
    items = json.loads(json.dumps(session._items))
    assert trace[0]["response"]["model"] == "unknown"
    assert not any(item.get("model") == "unknown" for item in items)


@pytest.mark.parametrize("kind", ["http400", "invalid_prompt", "partial_unknown", "invalid_json"])
def test_nonretryable_responses_pause_infrastructure_without_retrying_or_exposing_secrets(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, kind: str
) -> None:
    from langbench.providers.api import (
        ModelConfig,
        ProviderBlocked,
        ProviderSession,
        RecoveryPolicy,
    )

    clock = fake_clock(monkeypatch)
    calls = 0

    def respond(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        clock.seconds += 0.25
        if kind == "http400":
            return httpx.Response(400, text="secret-key")
        if kind == "invalid_json":
            return httpx.Response(200, text="secret-key")
        return httpx.Response(
            200,
            json={
                "status": "failed",
                "output": []
                if kind != "partial_unknown"
                else [
                    {
                        "type": "function_call",
                        "name": "shell",
                        "call_id": "partial",
                        "arguments": '{"command":"touch /work/side-effect"}',
                    }
                ],
                "usage": None,
                "error": {
                    "code": "invalid_prompt" if kind == "invalid_prompt" else "unknown_failure"
                },
            },
        )

    trace_path = tmp_path / "provider.json"
    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        session = ProviderSession(
            ModelConfig(provider="responses", model="pinned-test", recovery=RecoveryPolicy()),
            "secret-key",
            client,
            trace_path=trace_path,
        )
        with pytest.raises(ProviderBlocked) as error:
            session.turn("implement", (), 100, 30)
    assert calls == 1 and not clock.sleeps
    assert error.value.infrastructure_seconds == 0.25
    assert "secret-key" not in str(error.value)
    assert "secret-key" not in trace_path.read_text()
    assert session._items == [{"role": "user", "content": "implement"}]


def test_transport_retry_and_cooperative_close_do_not_send_a_second_request(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from langbench.providers import recovery
    from langbench.providers.api import (
        ModelConfig,
        ProviderBlocked,
        ProviderSession,
        RecoveryPolicy,
    )

    clock = fake_clock(monkeypatch)
    calls = 0

    def respond(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        raise httpx.ReadTimeout("secret-key", request=request)

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        session = ProviderSession(
            ModelConfig(provider="responses", model="pinned-test", recovery=RecoveryPolicy()),
            "key",
            client,
        )

        def stop(seconds: float) -> None:
            clock.sleep(seconds)
            session.close()

        monkeypatch.setattr(recovery, "sleep", stop)
        with pytest.raises(ProviderBlocked, match="cancelled"):
            session.turn("implement", (), 100, 30)
    trace = json.loads(json.dumps(session.trace))
    assert calls == 1 and trace[0]["transport_error"] == "ReadTimeout"


def test_rejected_native_arguments_are_text_feedback_not_poisoned_replay(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from langbench.providers.api import (
        ModelConfig,
        OpenRouterRouting,
        ProviderSession,
        RecoveryPolicy,
        ToolResult,
    )

    fake_clock(monkeypatch)
    packets: list[dict[str, Any]] = []
    invalid = '{"command":"cat /work/TASK.md"}```markdown\\nINVENTED FILE CONTENT'

    def respond(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        packets.append(body)
        if len(packets) == 1:
            return httpx.Response(
                200,
                json={
                    "model": "pinned-test",
                    "status": "completed",
                    "usage": None,
                    "output": [
                        {
                            "type": "function_call",
                            "call_id": "bad-call",
                            "name": "shell",
                            "arguments": invalid,
                        }
                    ],
                },
            )
        for item in body["input"]:
            if item.get("type") == "function_call":
                try:
                    json.loads(item["arguments"])
                except ValueError:
                    return httpx.Response(400)
            if item.get("type") == "function_call_output" and item["call_id"] == "bad-call":
                return httpx.Response(400)
        return httpx.Response(200, json=success())

    config = ModelConfig(
        provider="responses",
        model="pinned-test",
        endpoint="https://openrouter.ai/api/v1/responses",
        openrouter=OpenRouterRouting(only=("venice/fp8",)),
        recovery=RecoveryPolicy(),
    )
    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        session = ProviderSession(config, "key", client)
        first = session.turn("implement", (), 100, 30)
        assert first.calls[0].error is not None and not first.calls[0].command
        done = session.turn(
            "", (ToolResult(id="bad-call", output="call rejected; not executed"),), 100, 30
        )
    assert done.text == "DONE" and len(packets) == 2
    trace = json.loads(json.dumps(session.trace))
    assert trace[0]["response"]["output"][0]["arguments"] == invalid
    replay = packets[1]["input"]
    assert not any(item.get("type") in ("function_call", "function_call_output") for item in replay)
    assert any(
        item.get("role") == "assistant" and invalid in item.get("content", "") for item in replay
    )
    assert any(
        item.get("role") == "user" and "not executed" in item.get("content", "") for item in replay
    )


def test_cancellation_during_http_response_never_accepts_new_calls(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from langbench.providers.api import (
        ModelConfig,
        ProviderBlocked,
        ProviderSession,
        RecoveryPolicy,
    )

    fake_clock(monkeypatch)

    def respond(request: httpx.Request) -> httpx.Response:
        session.close()
        result = success()
        result["output"] = [
            {
                "type": "function_call",
                "call_id": "late",
                "name": "shell",
                "arguments": '{"command":"touch /work/late"}',
            }
        ]
        return httpx.Response(200, json=result)

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        session = ProviderSession(
            ModelConfig(provider="responses", model="pinned-test", recovery=RecoveryPolicy()),
            "key",
            client,
        )
        with pytest.raises(ProviderBlocked, match="cancelled"):
            session.turn("implement", (), 100, 30)
    assert session._items == [{"role": "user", "content": "implement"}]


def test_pinned_provider_route_limit_is_shared_across_models(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event, Lock
    from time import sleep

    from langbench.providers import recovery
    from langbench.providers.api import (
        ModelConfig,
        OpenRouterRouting,
        ProviderSession,
        RecoveryPolicy,
    )

    monkeypatch.setattr(recovery, "_ROUTES", {})
    entered, release, lock = Event(), Event(), Lock()
    active = peak = 0

    def respond(request: httpx.Request) -> httpx.Response:
        nonlocal active, peak
        with lock:
            active += 1
            peak = max(peak, active)
        entered.set()
        assert release.wait(2)
        result = success()
        result["model"] = json.loads(request.content)["model"]
        with lock:
            active -= 1
        return httpx.Response(200, json=result)

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        sessions = [
            ProviderSession(
                ModelConfig(
                    provider="responses",
                    model=model,
                    endpoint="https://openrouter.ai/api/v1/responses",
                    openrouter=OpenRouterRouting(only=("deepinfra/fp8",)),
                    recovery=RecoveryPolicy(route_parallelism=1),
                ),
                "key",
                client,
            )
            for model in ["model-a", "model-b"]
        ]
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = [executor.submit(s.turn, "implement", (), 100, 30) for s in sessions]
            try:
                assert entered.wait(2)
                sleep(0.03)
                with lock:
                    assert peak == 1
            finally:
                release.set()
            assert [f.result().text for f in futures] == ["DONE", "DONE"]
    assert peak == 1


@pytest.mark.parametrize(
    "partial",
    [
        [{"type": "message", "content": [{"type": "output_text", "text": "The"}]}],
        [
            {
                "type": "function_call",
                "name": "shell",
                "call_id": "never-execute",
                "arguments": '{"command":"touch /work/never"}INVALID PARTIAL PREFIX',
            }
        ],
        {"unknown_vendor_partial": "not a decoded output list"},
    ],
)
def test_retryable_failed_output_is_entirely_quarantined_before_acceptance(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, partial: Any
) -> None:
    from langbench.providers.api import ModelConfig, ProviderSession, RecoveryPolicy

    clock = fake_clock(monkeypatch)
    packets: list[dict[str, Any]] = []
    failed = dict(
        model="pinned-test",
        status="failed",
        error=dict(code="server_error", message="Network connection lost."),
        output=partial,
        usage=dict(input_tokens=1519, output_tokens=1, cost=0),
    )
    path = tmp_path / "trace.json"

    def respond(request: httpx.Request) -> httpx.Response:
        packets.append(json.loads(request.content))
        clock.seconds += 0.25
        return httpx.Response(200, json=failed if len(packets) == 1 else success())

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        session = ProviderSession(
            ModelConfig(provider="responses", model="pinned-test", recovery=RecoveryPolicy()),
            "key",
            client,
            trace_path=path,
        )
        turn = session.turn("implement", (), 100, 30)
        assert turn.text == "DONE" and turn.calls == ()
        assert turn.usage is not None and turn.usage.total == 10
        assert turn.infrastructure_seconds == pytest.approx(2.25)
        session.turn("next", (), 100, 30)
    trace = json.loads(path.read_text())
    assert len(packets) == 3 and packets[0] == packets[1]
    assert trace[0]["response"] == failed
    assert trace[0]["response"]["usage"] == dict(input_tokens=1519, output_tokens=1, cost=0)
    assert trace[0]["recovery"]["reason"] == "failed_envelope:server_error"
    assert packets[2]["input"] == [
        *packets[0]["input"],
        *success()["output"],
        {"role": "user", "content": "next"},
    ]


def test_successful_output_budget_truncation_is_not_an_infrastructure_retry(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from langbench.providers.api import ModelConfig, ProviderSession, RecoveryPolicy

    clock = fake_clock(monkeypatch)
    calls = 0

    def respond(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(
            200,
            json={
                **success(),
                "status": "incomplete",
                "incomplete_details": {"reason": "max_output_tokens"},
            },
        )

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        turn = ProviderSession(
            ModelConfig(provider="responses", model="pinned-test", recovery=RecoveryPolicy()),
            "key",
            client,
        ).turn("implement", (), 100, 30)
    assert turn.termination == "truncated" and calls == 1 and not clock.sleeps
