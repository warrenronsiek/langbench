# @feature experiments
# @spec docs/features/experiments.md
# @boundary Judge API test envelopes and assessment JSON.
import json

import httpx
import pytest
from pydantic import JsonValue


def test_judge_has_no_tools_and_rejects_unstructured_assessment() -> None:
    from langbench.experiments.judge import assess
    from langbench.providers.api import ModelConfig

    requests: list[dict[str, object]] = []

    def respond(request: httpx.Request) -> httpx.Response:
        requests.append(json.loads(request.content))
        return httpx.Response(
            200,
            json={
                "model": "judge",
                "status": "completed",
                "output": [
                    {"type": "message", "content": [{"type": "output_text", "text": "looks fine"}]}
                ],
                "usage": {"input_tokens": 50, "output_tokens": 10},
            },
        )

    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        result = assess(
            ModelConfig(provider="responses", model="judge"),
            "key",
            client,
            "contract",
            "reference source",
            "submitted source",
            '{"success": false}',
        )
    assert result.status == "invalid_assessment"
    assert result.assessment is None
    assert result.turn is not None and result.turn.usage is not None
    assert requests[0]["tools"] == []
    assert "submitted source" in json.dumps(requests[0]["input"])
    assert "reference source" in json.dumps(requests[0]["input"])
    assert "secondary" in str(requests[0]["instructions"])
    assert result.trace[0] == {
        "request": requests[0],
        "status_code": 200,
        "response": {
            "model": "judge",
            "status": "completed",
            "output": [
                {"type": "message", "content": [{"type": "output_text", "text": "looks fine"}]}
            ],
            "usage": {"input_tokens": 50, "output_tokens": 10},
        },
    }


def test_valid_judge_retains_trace_and_reads_legacy_results() -> None:
    from langbench.experiments.judge import JudgeResult, assess
    from langbench.providers.api import ModelConfig

    assessment = {
        "summary": "saved synthetic assessment",
        "requirements": [],
        "limitations": ["mock response only"],
        "contradicts_executable_grade": False,
    }
    envelope = {
        "model": "judge",
        "status": "completed",
        "output": [
            {
                "type": "message",
                "content": [{"type": "output_text", "text": json.dumps(assessment)}],
            }
        ],
        "usage": {"input_tokens": 50, "output_tokens": 10},
    }
    with httpx.Client(
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json=envelope))
    ) as client:
        result = assess(
            ModelConfig(provider="responses", model="judge"),
            "synthetic-auth-secret",
            client,
            "contract",
            "reference",
            "submission",
            "{}",
        )
    assert result.status == "assessed" and result.assessment is not None
    assert result.assessment.summary == assessment["summary"]
    assert result.turn is not None and result.turn.usage is not None
    assert result.turn.usage.total == 60 and result.cost_usd is None
    assert result.trace
    trace = result.trace[0]
    assert isinstance(trace, dict)
    assert trace == {
        "request": trace["request"],
        "status_code": 200,
        "response": envelope,
    }
    assert "synthetic-auth-secret" not in result.model_dump_json()
    assert JudgeResult.model_validate_json(result.model_dump_json()) == result
    legacy = result.model_dump(mode="json", exclude={"trace"})
    assert JudgeResult.model_validate(legacy).trace == ()


def test_failed_judge_rpc_retains_trace_without_a_returned_turn(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from langbench.experiments.judge import assess
    from langbench.providers.api import (
        CodexRuntime,
        ModelConfig,
        ProviderError,
        Purpose,
        ToolResult,
        Turn,
    )
    from langbench.providers.session import Session

    class FailedSession:
        def __init__(self) -> None:
            self.trace: list[JsonValue] = []
            self.closed = False

        def turn(
            self,
            prompt: str,
            results: tuple[ToolResult, ...],
            max_output: int | None,
            timeout: float,
        ) -> Turn:
            assert results == () and max_output is None and timeout == 120
            self.trace.append({"request": {"method": "turn/start", "params": {"input": prompt}}})
            self.trace.append(
                {
                    "event": {
                        "method": "error",
                        "params": {
                            "code": "model_request_failed",
                            "message": "synthetic rejection",
                        },
                    }
                }
            )
            raise ProviderError("Codex model request failed")

        def close(self) -> None:
            self.closed = True
            self.trace.append({"cleanup": "synthetic cleanup observation"})

    session = FailedSession()

    def factory(
        config: ModelConfig,
        api_key: str,
        client: httpx.Client,
        purpose: Purpose = Purpose.IMPLEMENT,
    ) -> Session:
        assert config.provider == "codex" and purpose == Purpose.ASSESS
        return session

    monkeypatch.setattr("langbench.experiments.judge.create_session", factory)
    with httpx.Client() as client:
        result = assess(
            ModelConfig(
                provider="codex",
                model="test-judge",
                codex=CodexRuntime(version="synthetic-cli", sha256="0" * 64),
            ),
            "",
            client,
            "contract",
            "reference",
            "submission",
            "{}",
        )
    assert result.status == "provider_error"
    assert result.error == "Codex model request failed"
    assert result.turn is None and result.assessment is None and result.cost_usd is None
    assert session.closed
    assert result.trace == tuple(session.trace)
    assert result.trace[-1] == {"cleanup": "synthetic cleanup observation"}


def test_judge_refusal_cannot_be_accepted_as_an_assessment() -> None:
    from langbench.experiments.judge import assess
    from langbench.providers.api import ModelConfig

    refused_json = json.dumps(
        {
            "summary": "refusal text is data, not an accepted assessment",
            "requirements": [],
            "limitations": [],
            "contradicts_executable_grade": False,
        }
    )
    envelope = {
        "status": "completed",
        "output": [{"type": "message", "content": [{"type": "refusal", "refusal": refused_json}]}],
    }
    with httpx.Client(
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json=envelope))
    ) as client:
        result = assess(
            ModelConfig(provider="responses", model="test-judge"),
            "fake-key",
            client,
            "contract",
            "reference",
            "submission",
            "{}",
        )
    assert result.status == "invalid_assessment"
    assert result.assessment is None
    assert result.turn is not None and result.turn.termination == "refused"
