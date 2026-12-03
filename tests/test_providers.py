# @feature providers
# @spec docs/features/providers.md
# @boundary Mock HTTP envelopes exercise external provider formats.
import json

import httpx
import pytest


def test_responses_replays_reasoning_and_accounts_inclusive_usage() -> None:
    from langbench.providers.api import ModelConfig, ProviderSession, ToolResult

    requests: list[dict[str, object]] = []

    def respond(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        requests.append(body)
        if len(requests) == 1:
            return httpx.Response(
                200,
                json={
                    "id": "resp-1",
                    "model": "pinned-test",
                    "status": "completed",
                    "output": [
                        {
                            "type": "reasoning",
                            "id": "r-1",
                            "encrypted_content": "opaque",
                            "summary": [],
                        },
                        {
                            "type": "function_call",
                            "call_id": "call-1",
                            "name": "shell",
                            "arguments": '{"command":"ls","stdin":""}',
                        },
                    ],
                    "usage": {
                        "input_tokens": 100,
                        "output_tokens": 30,
                        "input_tokens_details": {"cached_tokens": 40},
                        "output_tokens_details": {"reasoning_tokens": 20},
                    },
                },
            )
        return httpx.Response(
            200,
            json={
                "id": "resp-2",
                "model": "pinned-test",
                "status": "completed",
                "output": [
                    {"type": "message", "content": [{"type": "output_text", "text": "Done"}]}
                ],
                "usage": {"input_tokens": 150, "output_tokens": 5},
            },
        )

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        session = ProviderSession(
            ModelConfig(provider="responses", model="pinned-test"), "key", client
        )
        turn = session.turn("implement", (), 1000, 30)
        assert turn.usage is not None
        assert turn.usage.total == 130
        assert turn.usage.cached_input == 40
        assert turn.calls[0].command == "ls"
        final = session.turn("", (ToolResult(id="call-1", output="solution.py"),), 1000, 30)
        assert final.text == "Done"
    assert requests[0]["store"] is False
    assert "opaque" in json.dumps(requests[1]["input"])
    assert "function_call_output" in json.dumps(requests[1]["input"])


def test_anthropic_cache_is_added_to_input_and_unknown_usage_stays_unknown() -> None:
    from langbench.providers.api import ModelConfig, ProviderSession

    def respond(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "model": "pinned-test",
                "stop_reason": "end_turn",
                "content": [{"type": "text", "text": "done"}],
                "usage": {
                    "input_tokens": 50,
                    "cache_read_input_tokens": 40,
                    "cache_creation_input_tokens": 10,
                    "output_tokens": 8,
                },
            },
        )

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        turn = ProviderSession(
            ModelConfig(provider="anthropic", model="pinned-test"),
            "key",
            client,
        ).turn("implement", (), 100, 30)
    assert turn.usage is not None
    assert turn.usage.total == 108
    assert turn.usage.cache_write_input == 10


def test_missing_usage_is_not_fabricated_and_errors_do_not_expose_credentials() -> None:
    from langbench.providers.api import ModelConfig, ProviderError, ProviderSession

    config = ModelConfig(provider="responses", model="pinned-test")
    with httpx.Client(
        transport=httpx.MockTransport(
            lambda _: httpx.Response(
                200,
                json={
                    "model": "test",
                    "status": "completed",
                    "output": [],
                },
            )
        )
    ) as client:
        assert ProviderSession(config, "secret-key", client).turn("x", (), 10, 10).usage is None
    with httpx.Client(
        transport=httpx.MockTransport(
            lambda _: httpx.Response(
                401,
                text="secret-key accidentally echoed by remote",
            )
        )
    ) as client:
        with pytest.raises(ProviderError, match="HTTP 401") as error:
            ProviderSession(config, "secret-key", client).turn("x", (), 10, 10)
        assert "secret-key" not in str(error.value)


@pytest.mark.parametrize("failure", ["http", "transport", "invalid_json"])
def test_failed_provider_calls_retain_safe_request_evidence(failure: str) -> None:
    from langbench.providers.api import ModelConfig, ProviderError, ProviderSession

    def respond(request: httpx.Request) -> httpx.Response:
        if failure == "transport":
            raise httpx.ReadTimeout("secret-key echoed in transport message", request=request)
        if failure == "http":
            return httpx.Response(429, text="secret-key echoed in remote error")
        return httpx.Response(200, text="invalid JSON")

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        session = ProviderSession(
            ModelConfig(provider="responses", model="pinned-test"), "secret-key", client
        )
        with pytest.raises(ProviderError):
            session.turn("implement", (), 100, 30)
    assert len(session.trace) == 1
    trace = session.trace[0]
    assert isinstance(trace, dict)
    assert isinstance(trace["request"], dict)
    assert trace["request"]["model"] == "pinned-test"
    assert trace.get("status_code") == (
        None if failure == "transport" else 429 if failure == "http" else 200
    )
    assert "secret-key" not in json.dumps(trace)


@pytest.mark.parametrize(
    ("provider", "envelope", "termination", "detail"),
    [
        (
            "responses",
            {"status": "incomplete", "incomplete_details": {"reason": "max_output_tokens"}},
            "truncated",
            "max_output_tokens",
        ),
        (
            "responses",
            {"status": "incomplete", "incomplete_details": {"reason": "content_filter"}},
            "refused",
            "content_filter",
        ),
        (
            "responses",
            {
                "status": "completed",
                "output": [
                    {
                        "type": "message",
                        "content": [{"type": "refusal", "refusal": "I cannot do that."}],
                    }
                ],
            },
            "refused",
            None,
        ),
        (
            "responses",
            {"status": "failed", "error": {"code": "server_error", "message": "unavailable"}},
            "provider_error",
            None,
        ),
        ("anthropic", {"stop_reason": "max_tokens"}, "truncated", None),
        ("anthropic", {"stop_reason": "model_context_window_exceeded"}, "truncated", None),
        ("anthropic", {"stop_reason": "refusal"}, "refused", None),
        ("anthropic", {"stop_reason": "end_turn"}, "complete", None),
    ],
)
def test_terminal_envelopes_preserve_raw_stop_and_distinguish_outcomes(
    provider: str, envelope: dict[str, object], termination: str, detail: str | None
) -> None:
    from langbench.providers.api import ModelConfig, ProviderSession

    config = ModelConfig.model_validate({"provider": provider, "model": "pinned-test"})
    with httpx.Client(
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json=envelope))
    ) as client:
        turn = ProviderSession(config, "fake-key", client).turn("implement", (), 100, 30)
    assert turn.termination == termination
    assert turn.stop_detail == detail
    assert turn.stop == envelope.get("status", envelope.get("stop_reason"))


def test_responses_cache_writes_are_counted_once_and_priced_separately() -> None:
    from decimal import Decimal

    from langbench.providers.api import ModelConfig, Pricing, ProviderSession

    envelope = {
        "model": "pinned-test",
        "status": "completed",
        "output": [],
        "usage": {
            "input_tokens": 100,
            "output_tokens": 30,
            "input_tokens_details": {"cached_tokens": 40, "cache_write_tokens": 25},
        },
    }
    pricing = Pricing(
        input_per_million=Decimal("2"),
        cached_input_per_million=Decimal("0.2"),
        cache_write_per_million=Decimal("2.5"),
        output_per_million=Decimal("8"),
        as_of="2026-10-31",
    )
    with httpx.Client(
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json=envelope))
    ) as client:
        turn = ProviderSession(
            ModelConfig(provider="responses", model="pinned-test"), "fake-key", client
        ).turn("implement", (), 100, 30)
    assert turn.usage is not None
    assert turn.usage.total == 130
    assert turn.usage.cache_write_input == 25
    assert turn.usage.cost(pricing) == Decimal("0.0003805")


@pytest.mark.parametrize("provider", ["responses", "anthropic"])
@pytest.mark.parametrize(
    ("purpose_name", "field"),
    [
        ("SUBMIT_SOURCE", "source"),
        ("SUBMIT_EDITS", "edits"),
    ],
)
def test_source_submission_sessions_expose_no_tools_and_request_structured_source(
    provider: str,
    purpose_name: str,
    field: str,
) -> None:
    from langbench.providers.api import ModelConfig, ProviderSession, Purpose

    requests: list[dict[str, object]] = []

    def respond(request: httpx.Request) -> httpx.Response:
        requests.append(json.loads(request.content))
        source = json.dumps({field: "def solve():\n    return 42\n" if field == "source" else []})
        envelope: dict[str, object] = (
            {
                "status": "completed",
                "output": [
                    {"type": "message", "content": [{"type": "output_text", "text": source}]}
                ],
            }
            if provider == "responses"
            else {"stop_reason": "end_turn", "content": [{"type": "text", "text": source}]}
        )
        return httpx.Response(200, json=envelope)

    config = ModelConfig.model_validate(
        {"provider": provider, "model": "fake-model", "reasoning_effort": "medium"}
    )
    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        session = ProviderSession(config, "fake-key", client, Purpose[purpose_name])
        turn = session.turn("Complete public code and contract", (), 1000, 3)
    assert field in json.loads(turn.text)
    assert not requests[0].get("tools")
    request = requests[0]
    if provider == "responses":
        text = request["text"]
        assert isinstance(text, dict)
        format = text["format"]
    else:
        output = request["output_config"]
        assert isinstance(output, dict) and output["effort"] == "medium"
        format = output["format"]
    assert isinstance(format, dict) and format["type"] == "json_schema"
    schema = format["schema"]
    assert isinstance(schema, dict)
    assert schema["required"] == [field]
    assert schema["additionalProperties"] is False


def test_openrouter_pins_one_host_on_every_turn_without_fallback() -> None:
    from langbench.providers.api import ModelConfig, ProviderSession

    config = ModelConfig.model_validate(
        {
            "provider": "responses",
            "model": "meta-llama/llama-3.1-8b-instruct",
            "endpoint": "https://openrouter.ai/api/v1/responses",
            "openrouter": {"only": ["coreweave/bf16"], "quantizations": ["bf16"]},
        }
    )
    assert config.key_env == "OPENROUTER_API_KEY"
    bodies = []

    def respond(request: httpx.Request) -> httpx.Response:
        bodies.append(json.loads(request.content))
        return httpx.Response(
            200,
            json={
                "model": config.model,
                "status": "completed",
                "output": [],
            },
        )

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        session = ProviderSession(config, "private-test-key", client)
        session.turn("hello", (), 128, 10)
        session.turn("again", (), 128, 10)
    assert len(bodies) == 2
    assert "include" not in bodies[0]
    assert "parallel_tool_calls" not in bodies[0]
    for body in bodies:
        assert body["provider"] == {
            "only": ["coreweave/bf16"],
            "quantizations": ["bf16"],
            "allow_fallbacks": False,
            "require_parameters": True,
        }
        assert "private-test-key" not in json.dumps(body)


@pytest.mark.parametrize(
    "overrides",
    [
        {"endpoint": "https://example.com/responses"},
        {"provider": "anthropic"},
        {"openrouter": {"only": []}},
        {"openrouter": {"only": ["groq", "coreweave"]}},
        {"openrouter": {"only": ["groq"], "allow_fallbacks": True}},
    ],
)
def test_openrouter_rejects_unpinned_or_wrong_transport(overrides: dict[str, object]) -> None:
    from pydantic import ValidationError

    from langbench.providers.api import ModelConfig

    with pytest.raises(ValidationError):
        ModelConfig.model_validate(
            {
                "provider": "responses",
                "model": "example/model",
                "endpoint": "https://openrouter.ai/api/v1/responses",
                "openrouter": {"only": ["groq"]},
                **overrides,
            }
        )


def test_openrouter_shell_uses_one_complete_command_and_empty_standard_input() -> None:
    from langbench.providers.api import ModelConfig, ProviderSession

    def respond(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        schema = body["tools"][0]["parameters"]
        assert set(schema["properties"]) == {"command"}
        assert schema["required"] == ["command"]
        assert "arguments" in schema["properties"]["command"]["description"]
        return httpx.Response(
            200,
            json={
                "model": "test",
                "status": "completed",
                "output": [
                    {
                        "type": "function_call",
                        "name": "shell",
                        "call_id": "read",
                        "arguments": '{"command":"cat /work/TASK.md"}',
                    }
                ],
            },
        )

    config = ModelConfig.model_validate(
        {
            "provider": "responses",
            "model": "test",
            "endpoint": "https://openrouter.ai/api/v1/responses",
            "openrouter": {"only": ["test-host"]},
        }
    )
    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        turn = ProviderSession(config, "fake", client).turn("read", (), 100, 10)
    assert turn.calls[0].command == "cat /work/TASK.md"
    assert turn.calls[0].stdin == ""
    assert turn.calls[0].error is None
