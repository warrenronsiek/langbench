# @feature providers
# @spec docs/features/providers.md
# @boundary Claude Code stream fixtures stand in for a subscription model response.
import json
import subprocess
from copy import deepcopy
from itertools import count
from pathlib import Path
from typing import Any, cast

import pytest
from pydantic import JsonValue

from langbench.providers import claude_cli
from langbench.providers.api import ModelConfig, ProviderBlocked, ProviderError, ToolResult
from langbench.providers.claude_cli import ClaudeCliSession


def test_haiku_decodes_only_public_file_actions() -> None:
    action: dict[str, JsonValue] = {
        "operation": "read_file",
        "arguments": {"path": "TASK.md", "offset": 0},
    }
    messages: list[dict[str, JsonValue]] = [
        {
            "type": "system",
            "subtype": "init",
            "model": "claude-haiku-5-5",
            "apiKeySource": "none",
            "tools": ["StructuredOutput"],
            "skills": [],
            "mcp_servers": [],
            "plugins": [],
        },
        {
            "type": "assistant",
            "message": {"model": "claude-haiku-5-5", "stop_reason": "tool_use"},
        },
        {
            "type": "result",
            "subtype": "success",
            "is_error": False,
            "num_turns": 2,
            "structured_output": {"actions": [action], "text": ""},
            "modelUsage": {"claude-haiku-5-5": {}},
            "usage": {
                "input_tokens": 9,
                "output_tokens": 3,
                "cache_read_input_tokens": 4,
                "cache_creation_input_tokens": 2,
            },
        },
    ]
    turn = ClaudeCliSession.decode_turn(messages, "claude-haiku-5-5", 0)
    assert turn.calls[0].name == "read_file"
    assert turn.usage is not None
    assert turn.usage.total == 18
    assert turn.termination == "tool_use"

    messages[0]["tools"] = ["StructuredOutput", "Bash"]
    with pytest.raises(ProviderError, match="tool inventory"):
        ClaudeCliSession.decode_turn(messages, "claude-haiku-5-5", 0)


def test_haiku_quota_pauses_with_reset() -> None:
    events: list[dict[str, JsonValue]] = [
        {
            "type": "rate_limit_event",
            "rate_limit_info": {"status": "rejected", "resetsAt": 1794311400},
        },
    ]
    with pytest.raises(ProviderBlocked, match="2026-11-10T11:50:00"):
        ClaudeCliSession.decode_turn(events, "claude-haiku-5-5", 1)


def test_subscription_environment_omits_ambient_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "mock")
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "mock")
    monkeypatch.setenv("HOME", str(Path.home()))
    env = ClaudeCliSession.environment()
    assert env["HOME"] == str(Path.home())
    assert "ANTHROPIC_API_KEY" not in env
    assert "AWS_ACCESS_KEY_ID" not in env


# Captured from the two November 22 native-tool failures, retaining decode fields.
_RECORDED_NATIVE_RESPONSES: list[dict[str, Any]] = [
    {
        "exit_code": 1,
        "events": [
            {
                "type": "system",
                "subtype": "init",
                "model": "claude-haiku-5-5",
                "apiKeySource": "none",
                "tools": ["StructuredOutput"],
                "skills": [],
                "mcp_servers": [],
                "plugins": [
                    {
                        "name": "cc-plugin-agents-md",
                        "path": "builtin",
                        "source": "cc-plugin-agents-md@builtin",
                    },
                    {
                        "name": "cc-plugin-privacy",
                        "path": "builtin",
                        "source": "cc-plugin-privacy@builtin",
                    },
                    {
                        "name": "cc-plugin-plugin-authoring",
                        "path": "builtin",
                        "source": "cc-plugin-plugin-authoring@builtin",
                    },
                ],
            },
            {
                "type": "assistant",
                "message": {
                    "model": "claude-haiku-5-5",
                    "stop_reason": None,
                    "content": [
                        {
                            "type": "tool_use",
                            "id": "toolu_01GoKfqXE2iiWxGE17HptJN8",
                            "name": "ReadFile",
                            "input": {"path": "TASK.md", "offset": "0"},
                            "caller": {"type": "direct"},
                        }
                    ],
                },
            },
            {
                "type": "assistant",
                "message": {
                    "model": "claude-haiku-5-5",
                    "stop_reason": None,
                    "content": [
                        {
                            "type": "tool_use",
                            "id": "toolu_0113wTJuzodQp7MyshecSP6J",
                            "name": "ReadFile",
                            "input": {"path": "solution.mjs", "offset": "0"},
                            "caller": {"type": "direct"},
                        }
                    ],
                },
            },
            {
                "type": "assistant",
                "message": {
                    "model": "claude-haiku-5-5",
                    "stop_reason": None,
                    "content": [
                        {
                            "type": "tool_use",
                            "id": "toolu_01PHi38HkCt5FswT2ExVpoUc",
                            "name": "ReadFile",
                            "input": {"path": "runner.mjs", "offset": "0"},
                            "caller": {"type": "direct"},
                        }
                    ],
                },
            },
            {
                "type": "result",
                "subtype": "error_max_turns",
                "is_error": True,
                "num_turns": 2,
                "modelUsage": {
                    "claude-haiku-5-5": {
                        "inputTokens": 2,
                        "outputTokens": 221,
                        "cacheReadInputTokens": 1300,
                        "cacheCreationInputTokens": 838,
                        "webSearchRequests": 0,
                        "costUSD": 0.0002913,
                        "contextWindow": 1000000,
                        "maxOutputTokens": 128000,
                        "thinkingTokens": 0,
                        "cacheCreationEphemeral5mInputTokens": 0,
                        "cacheCreationEphemeral1hInputTokens": 838,
                        "canonicalModel": "claude-haiku-5-5",
                        "provider": "firstParty",
                        "costBasis": "list",
                    }
                },
                "usage": {
                    "input_tokens": 2,
                    "cache_creation_input_tokens": 838,
                    "cache_read_input_tokens": 1300,
                    "output_tokens": 221,
                    "output_tokens_details": {"thinking_tokens": 0},
                    "server_tool_use": {"web_search_requests": 0, "web_fetch_requests": 0},
                    "service_tier": "standard",
                    "cache_creation": {
                        "ephemeral_1h_input_tokens": 838,
                        "ephemeral_5m_input_tokens": 0,
                    },
                    "inference_geo": "global",
                    "iterations": [],
                    "speed": "standard",
                    "fallback_credit": None,
                },
                "stop_reason": "tool_use",
            },
        ],
    },
    {
        "exit_code": 1,
        "events": [
            {
                "type": "system",
                "subtype": "init",
                "model": "claude-haiku-5-5",
                "apiKeySource": "none",
                "tools": ["StructuredOutput"],
                "skills": [],
                "mcp_servers": [],
                "plugins": [
                    {
                        "name": "cc-plugin-agents-md",
                        "path": "builtin",
                        "source": "cc-plugin-agents-md@builtin",
                    },
                    {
                        "name": "cc-plugin-privacy",
                        "path": "builtin",
                        "source": "cc-plugin-privacy@builtin",
                    },
                    {
                        "name": "cc-plugin-plugin-authoring",
                        "path": "builtin",
                        "source": "cc-plugin-plugin-authoring@builtin",
                    },
                ],
            },
            {
                "type": "assistant",
                "message": {
                    "model": "claude-haiku-5-5",
                    "stop_reason": None,
                    "content": [
                        {
                            "type": "tool_use",
                            "id": "toolu_01NREBRGwDajaiPYisdXLWh4",
                            "name": "ListFiles",
                            "input": {"operation": "list_files", "arguments": "{}"},
                            "caller": {"type": "direct"},
                        }
                    ],
                },
            },
            {
                "type": "result",
                "subtype": "error_max_turns",
                "is_error": True,
                "num_turns": 2,
                "modelUsage": {
                    "claude-haiku-5-5": {
                        "inputTokens": 2,
                        "outputTokens": 76,
                        "cacheReadInputTokens": 1300,
                        "cacheCreationInputTokens": 699,
                        "webSearchRequests": 0,
                        "costUSD": 0.000191,
                        "contextWindow": 1000000,
                        "maxOutputTokens": 128000,
                        "thinkingTokens": 0,
                        "cacheCreationEphemeral5mInputTokens": 0,
                        "cacheCreationEphemeral1hInputTokens": 699,
                        "canonicalModel": "claude-haiku-5-5",
                        "provider": "firstParty",
                        "costBasis": "list",
                    }
                },
                "usage": {
                    "input_tokens": 2,
                    "cache_creation_input_tokens": 699,
                    "cache_read_input_tokens": 1300,
                    "output_tokens": 76,
                    "output_tokens_details": {"thinking_tokens": 0},
                    "server_tool_use": {"web_search_requests": 0, "web_fetch_requests": 0},
                    "service_tier": "standard",
                    "cache_creation": {
                        "ephemeral_1h_input_tokens": 699,
                        "ephemeral_5m_input_tokens": 0,
                    },
                    "inference_geo": "global",
                    "iterations": [],
                    "speed": "standard",
                    "fallback_credit": None,
                },
                "stop_reason": "tool_use",
            },
        ],
    },
]


def test_recorded_native_requests_receive_tool_errors() -> None:
    for event in _RECORDED_NATIVE_RESPONSES:
        turn = ClaudeCliSession.decode_turn(event["events"], "claude-haiku-5-5", event["exit_code"])
        assert turn.termination == "tool_use" and turn.calls
        assert all(call.error and "StructuredOutput" in call.error for call in turn.calls)
        assert turn.usage is not None and turn.usage.output > 0
        assert "ReadFile" in turn.text or "ListFiles" in turn.text


def _successful_events() -> list[dict[str, Any]]:
    events = deepcopy(_RECORDED_NATIVE_RESPONSES[1]["events"])
    reply = events[-1]
    reply.update(
        subtype="success",
        is_error=False,
        structured_output={"actions": [{"operation": "list_files", "arguments": {}}], "text": ""},
    )
    return cast(list[dict[str, Any]], events)


@pytest.mark.parametrize(
    "decision",
    [
        {"actions": [{"operation": "shell", "arguments": {}}], "text": ""},
        {
            "actions": [
                {"operation": "read_file", "arguments": {"path": "TASK.md", "offset": "0"}}
            ],
            "text": "",
        },
        {"actions": None, "text": ""},
    ],
)
def test_invalid_structured_decision_returns_bounded_tool_error(decision: Any) -> None:
    events = _successful_events()
    events[-1]["structured_output"] = decision
    turn = ClaudeCliSession.decode_turn(events, "claude-haiku-5-5", 0)
    assert turn.termination == "tool_use" and turn.calls
    assert all(call.error for call in turn.calls)
    assert turn.usage is not None


@pytest.mark.parametrize("rejection_kind", ["quota", "http"])
def test_quota_repeats_exact_request_and_excludes_wait(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, rejection_kind: str
) -> None:
    config = ModelConfig.model_validate(
        {
            "provider": "claude-cli",
            "model": "claude-haiku-5-5",
            "reasoning_effort": "medium",
            "claude_cli": {"version": "2.1.319", "sha256": "a" * 64},
        }
    )
    trace_path = tmp_path / "provider.json"
    session = ClaudeCliSession(config, trace_path=trace_path)
    session._authenticated = True
    session._binary = Path("/mock/claude")
    waiting: list[float] = []

    class Cancellation:
        def is_set(self) -> bool:
            return False

        def wait(self, delay: float) -> bool:
            waiting.append(delay)
            assert len(json.loads(trace_path.read_bytes())) == 1
            return False

    session._cancelled = Cancellation()  # type: ignore[assignment]
    rejected: list[dict[str, Any]] = [
        {"type": "rate_limit_event", "rate_limit_info": {"status": "rejected", "resetsAt": 101}}
    ]
    if rejection_kind == "http":
        rejected = _successful_events()
        rejected[-1].update(api_error_status=503, is_error=True)
    events = [rejected, _successful_events()]
    requests: list[bytes] = []

    def run(command: Any, **kwargs: Any) -> subprocess.CompletedProcess[bytes]:
        requests.append(kwargs["input"])
        return subprocess.CompletedProcess(
            command,
            1 if len(requests) == 1 else 0,
            stdout=b"\n".join(json.dumps(e).encode() for e in events[len(requests) - 1]),
            stderr=b"",
        )

    monkeypatch.setattr(subprocess, "run", run)
    monkeypatch.setattr(claude_cli, "wall_time", lambda: 100)
    clock = count()
    monkeypatch.setattr(claude_cli, "monotonic", lambda: next(clock))
    turn = session.turn("public prompt", (ToolResult(id="old", output="public result"),), 8192, 240)
    assert requests[0] == requests[1]
    assert waiting == ([2] if rejection_kind == "quota" else [60])
    assert turn.infrastructure_seconds > 0
    assert len(turn.calls) == 1 and len(session.trace) == 2
    assert session._messages[-1]["role"] == "assistant"
    assert len(json.loads(trace_path.read_bytes())) == 2


# Captured November22 response: four fragments of one message, two local schema acknowledgments.
_RECORDED_MULTI_BLOCK_RESPONSE: list[dict[str, Any]] = [
    {
        "type": "system",
        "subtype": "init",
        "model": "claude-haiku-5-5",
        "apiKeySource": "none",
        "tools": ["StructuredOutput"],
        "skills": [],
        "mcp_servers": [],
        "plugins": [
            {
                "name": "cc-plugin-agents-md",
                "path": "builtin",
                "source": "cc-plugin-agents-md@builtin",
            },
            {"name": "cc-plugin-privacy", "path": "builtin", "source": "cc-plugin-privacy@builtin"},
            {
                "name": "cc-plugin-plugin-authoring",
                "path": "builtin",
                "source": "cc-plugin-plugin-authoring@builtin",
            },
        ],
    },
    {
        "type": "assistant",
        "message": {
            "id": "msg_011ChHYCM7XJEdSwTD4P1itv",
            "model": "claude-haiku-5-5",
            "stop_reason": None,
            "content": [],
        },
    },
    {
        "type": "assistant",
        "message": {
            "id": "msg_011ChHYCM7XJEdSwTD4P1itv",
            "model": "claude-haiku-5-5",
            "stop_reason": None,
            "content": [],
        },
    },
    {
        "type": "assistant",
        "message": {
            "id": "msg_011ChHYCM7XJEdSwTD4P1itv",
            "model": "claude-haiku-5-5",
            "stop_reason": None,
            "content": [
                {
                    "type": "tool_use",
                    "id": "toolu_01CJyPsV8aMayXLyTfWjRPwL",
                    "name": "StructuredOutput",
                    "input": {
                        "actions": [
                            {
                                "operation": "read_file",
                                "arguments": {"path": "runner.py", "offset": 0},
                            },
                            {
                                "operation": "read_file",
                                "arguments": {"path": "public-tests.json", "offset": 0},
                            },
                        ],
                        "text": (
                            "Reading the runner and public tests to confirm the input and output "
                            "format before editing solution.py."
                        ),
                    },
                    "caller": {"type": "direct"},
                }
            ],
        },
    },
    {
        "type": "assistant",
        "message": {
            "id": "msg_011ChHYCM7XJEdSwTD4P1itv",
            "model": "claude-haiku-5-5",
            "stop_reason": None,
            "content": [
                {
                    "type": "tool_use",
                    "id": "toolu_01M8v49zWXt3RSdLRPnGDqGb",
                    "name": "StructuredOutput",
                    "input": {"actions": [], "text": "placeholder"},
                    "caller": {"type": "direct"},
                }
            ],
        },
    },
    {
        "type": "result",
        "subtype": "success",
        "is_error": False,
        "num_turns": 3,
        "modelUsage": {
            "claude-haiku-5-5": {
                "inputTokens": 2,
                "outputTokens": 1791,
                "cacheReadInputTokens": 1300,
                "cacheCreationInputTokens": 2615,
                "webSearchRequests": 0,
                "costUSD": 0.0014317000000000002,
                "contextWindow": 1000000,
                "maxOutputTokens": 128000,
                "thinkingTokens": 1516,
                "cacheCreationEphemeral5mInputTokens": 0,
                "cacheCreationEphemeral1hInputTokens": 2615,
                "canonicalModel": "claude-haiku-5-5",
                "provider": "firstParty",
                "costBasis": "list",
            }
        },
        "usage": {
            "input_tokens": 2,
            "cache_creation_input_tokens": 2615,
            "cache_read_input_tokens": 1300,
            "output_tokens": 1791,
            "output_tokens_details": {"thinking_tokens": 1516},
            "server_tool_use": {"web_search_requests": 0, "web_fetch_requests": 0},
            "service_tier": "standard",
            "cache_creation": {"ephemeral_1h_input_tokens": 2615, "ephemeral_5m_input_tokens": 0},
            "inference_geo": "global",
            "iterations": [],
            "speed": "standard",
            "fallback_credit": None,
        },
        "structured_output": {"actions": [], "text": "placeholder"},
        "stop_reason": "tool_use",
    },
]


def test_cli_turn_counter_does_not_reject_one_fragmented_message() -> None:
    turn = ClaudeCliSession.decode_turn(_RECORDED_MULTI_BLOCK_RESPONSE, "claude-haiku-5-5", 0)
    assert turn.termination == "complete" and not turn.calls
    assert json.loads(turn.text) == {"actions": [], "text": "placeholder"}
    assert turn.usage is not None and turn.usage.output > 0


def test_multiple_internal_model_messages_use_aggregate_result_once() -> None:
    events = deepcopy(_RECORDED_MULTI_BLOCK_RESPONSE)
    events[2]["message"]["id"] = "a-second-model-response"
    events[-1]["num_turns"] = 7
    turn = ClaudeCliSession.decode_turn(events, "claude-haiku-5-5", 0)
    assert turn.termination == "complete" and not turn.calls
    assert turn.usage is not None
    assert turn.usage.output == events[-1]["usage"]["output_tokens"]


def test_text_only_model_decision_receives_schema_error() -> None:
    events = deepcopy(_RECORDED_MULTI_BLOCK_RESPONSE)
    for event in events:
        if event["type"] == "assistant":
            event["message"]["content"] = [{"type": "text", "text": "I will inspect the source."}]
    events[-1].update(subtype="error_max_turns", is_error=True, structured_output=None)
    turn = ClaudeCliSession.decode_turn(events, "claude-haiku-5-5", 1)
    assert turn.termination == "tool_use" and len(turn.calls) == 1
    assert turn.calls[0].name == "StructuredOutput" and turn.calls[0].error
    assert turn.usage is not None and turn.usage.output > 0
    assert "I will inspect the source." in turn.text


# Real CLI output limit after four automatic model responses; thinking text omitted.
_RECORDED_OUTPUT_LIMIT: list[dict[str, Any]] = [
    {
        "type": "system",
        "subtype": "init",
        "model": "claude-haiku-5-5",
        "apiKeySource": "none",
        "tools": ["StructuredOutput"],
        "skills": [],
        "mcp_servers": [],
        "plugins": [
            {
                "name": "cc-plugin-agents-md",
                "path": "builtin",
                "source": "cc-plugin-agents-md@builtin",
            },
            {"name": "cc-plugin-privacy", "path": "builtin", "source": "cc-plugin-privacy@builtin"},
            {
                "name": "cc-plugin-plugin-authoring",
                "path": "builtin",
                "source": "cc-plugin-plugin-authoring@builtin",
            },
        ],
    },
    {
        "type": "assistant",
        "message": {
            "id": "msg_011ChHZjUmrw4JJ18Z2ySCh6",
            "model": "claude-haiku-5-5",
            "stop_reason": None,
            "content": [],
        },
    },
    {
        "type": "assistant",
        "message": {
            "id": "msg_011ChHZkDqy4KdJKHRVXeR47",
            "model": "claude-haiku-5-5",
            "stop_reason": None,
            "content": [],
        },
    },
    {
        "type": "assistant",
        "message": {
            "id": "msg_011ChHZkxcCv9hUjvXesKfEP",
            "model": "claude-haiku-5-5",
            "stop_reason": None,
            "content": [],
        },
    },
    {
        "type": "assistant",
        "message": {
            "id": "msg_011ChHZmiDJfebBT9mFWhXqs",
            "model": "claude-haiku-5-5",
            "stop_reason": None,
            "content": [],
        },
    },
    {
        "type": "assistant",
        "message": {
            "id": "e99e27e7-f05c-4a14-b546-bda92e53b553",
            "model": "<synthetic>",
            "stop_reason": "stop_sequence",
            "content": [
                {
                    "type": "text",
                    "text": "API Error: Claude's response exceeded the 2347 output token maximum.",
                }
            ],
        },
        "error": "max_output_tokens",
    },
    {
        "type": "result",
        "subtype": "success",
        "is_error": True,
        "num_turns": 4,
        "modelUsage": {
            "claude-haiku-5-5": {
                "inputTokens": 8,
                "outputTokens": 9388,
                "cacheReadInputTokens": 5200,
                "cacheCreationInputTokens": 19552,
                "webSearchRequests": 0,
                "costUSD": 0.0086572,
                "contextWindow": 1000000,
                "maxOutputTokens": 128000,
                "thinkingTokens": 9083,
                "cacheCreationEphemeral5mInputTokens": 0,
                "cacheCreationEphemeral1hInputTokens": 19552,
                "canonicalModel": "claude-haiku-5-5",
                "provider": "firstParty",
                "costBasis": "list",
            }
        },
        "usage": {
            "input_tokens": 8,
            "cache_creation_input_tokens": 19552,
            "cache_read_input_tokens": 5200,
            "output_tokens": 9388,
            "output_tokens_details": {"thinking_tokens": 9083},
            "server_tool_use": {"web_search_requests": 0, "web_fetch_requests": 0},
            "service_tier": "standard",
            "cache_creation": {"ephemeral_1h_input_tokens": 19552, "ephemeral_5m_input_tokens": 0},
            "inference_geo": "global",
            "iterations": [],
            "speed": "standard",
            "fallback_credit": None,
        },
        "stop_reason": "stop_sequence",
        "terminal_reason": "api_error",
        "api_error_status": None,
        "result": "API Error: Claude's response exceeded the 2347 output token maximum.",
    },
]


def test_cli_synthetic_output_limit_preserves_aggregate_usage() -> None:
    turn = ClaudeCliSession.decode_turn(_RECORDED_OUTPUT_LIMIT, "claude-haiku-5-5", 1)
    assert turn.termination == "truncated" and not turn.calls
    assert turn.stop_detail == "cli-output-token-limit"
    assert turn.usage is not None
    assert turn.usage.input == 24760 and turn.usage.output == 9388


def test_unknown_synthetic_model_error_still_rejects() -> None:
    events = deepcopy(_RECORDED_OUTPUT_LIMIT)
    events[-2]["error"] = "unknown_internal_failure"
    with pytest.raises(ProviderError):
        ClaudeCliSession.decode_turn(events, "claude-haiku-5-5", 1)


def test_explicit_transient_status_enters_recovery() -> None:
    events = _successful_events()
    events[-1].update(api_error_status=503, is_error=True)
    with pytest.raises(ProviderBlocked, match="HTTP 503"):
        ClaudeCliSession.decode_turn(events, "claude-haiku-5-5", 1)
