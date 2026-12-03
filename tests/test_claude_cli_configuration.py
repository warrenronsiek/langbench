# @feature providers
# @feature experiments
# @spec docs/features/providers.md
# @spec docs/features/experiments.md
"""Validate the subscription CLI boundary with a fake session and no network."""

import sys
from pathlib import Path
from types import ModuleType

import httpx
import pytest

from langbench.experiments.plan import ExperimentConfig
from langbench.providers.access import check_access
from langbench.providers.api import CodexRuntime, ModelConfig, ProviderError, Purpose
from langbench.providers.session import create_session


def configured() -> ModelConfig:
    return ModelConfig.model_validate(
        {
            "provider": "claude-cli",
            "model": "claude-haiku-5-5",
            "reasoning_effort": "medium",
            "claude_cli": {"version": "2.1.319 (Claude Code)", "sha256": "a" * 64},
        }
    )


def test_claude_cli_workspace_plan_has_local_auth_and_an_explicit_cap() -> None:
    model = configured()
    assert model.key_env is None
    for completion in ("model-stop", "compile-gated"):
        plan = ExperimentConfig.model_validate(
            {
                "name": "haiku-workspace",
                "interaction": "workspace-edit",
                "completion": completion,
                "models": {"haiku": model},
                "budget": {"max_output_tokens": 4096},
            }
        )
        assert plan.models["haiku"].claude_cli == CodexRuntime(
            version="2.1.319 (Claude Code)", sha256="a" * 64
        )
        assert plan.budget.max_output_tokens == 4096


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("api_key_env", "ANTHROPIC_API_KEY"),
        ("endpoint", "https://api.anthropic.com/v1/messages"),
        (
            "pricing",
            {
                "input_per_million": 1,
                "cached_input_per_million": 1,
                "cache_write_per_million": 1,
                "output_per_million": 1,
                "as_of": "test",
            },
        ),
        ("openrouter", {"only": ["unrelated"]}),
        ("recovery", {}),
    ],
)
def test_claude_cli_rejects_api_transport_fields(field: str, value: object) -> None:
    with pytest.raises(ValueError, match="Claude CLI subscription"):
        ModelConfig.model_validate({**configured().model_dump(), field: value})


def test_claude_cli_is_workspace_only_and_requires_separate_plan() -> None:
    model = configured()
    with pytest.raises(ValueError, match="reasoning effort"):
        ModelConfig.model_validate({**model.model_dump(), "reasoning_effort": None})
    with pytest.raises(ValueError, match="runtime"):
        ModelConfig.model_validate({**model.model_dump(), "claude_cli": None})
    with pytest.raises(ValueError, match="require the Claude CLI"):
        ModelConfig.model_validate({**model.model_dump(), "provider": "anthropic"})
    base = {"name": "haiku-workspace", "models": {"haiku": model}}
    with pytest.raises(ValueError, match="workspace-edit"):
        ExperimentConfig.model_validate(base)
    base["interaction"] = "workspace-edit"
    with pytest.raises(ValueError, match="output-token"):
        ExperimentConfig.model_validate(
            {**base, "budget": {"max_output_tokens": "provider-default"}}
        )
    with pytest.raises(ValueError, match="separate"):
        ExperimentConfig.model_validate(
            {**base, "models": {"haiku": model, "other": {"provider": "responses", "model": "api"}}}
        )


def test_dispatch_and_access_use_managed_session_only(monkeypatch: pytest.MonkeyPatch) -> None:
    observed: list[str] = []
    fail_preflight = False

    class FakeSession:
        def __init__(
            self, config: ModelConfig, purpose: Purpose, trace_path: Path | None = None
        ) -> None:
            assert config.key_env is None and purpose == Purpose.EDIT_WORKSPACE
            observed.append("create")

        def preflight(self) -> None:
            observed.append("preflight")
            if fail_preflight:
                raise ProviderError("subscription unavailable")

        def close(self) -> None:
            observed.append("close")

    fake_module = ModuleType("langbench.providers.claude_cli")
    fake_module.ClaudeCliSession = FakeSession  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, fake_module.__name__, fake_module)
    model = configured()
    with httpx.Client(
        transport=httpx.MockTransport(lambda request: pytest.fail("API request"))
    ) as client:
        session = create_session(model, "", client, Purpose.EDIT_WORKSPACE)
        assert isinstance(session, FakeSession)
        session.close()
        assert check_access({"haiku": model}, {}, client)[0].state == "ready"
        fail_preflight = True
        assert check_access({"haiku": model}, {}, client)[0].state == "provider_error"
    assert observed == [
        "create",
        "close",
        "create",
        "preflight",
        "close",
        "create",
        "preflight",
        "close",
    ]


def test_claude_dispatch_preserves_trace_destination(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    observed: list[Path | None] = []

    class FakeSession:
        def __init__(
            self, config: ModelConfig, purpose: Purpose, trace_path: Path | None = None
        ) -> None:
            observed.append(trace_path)

    fake_module = ModuleType("langbench.providers.claude_cli")
    fake_module.ClaudeCliSession = FakeSession  # type: ignore[attr-defined]
    monkeypatch.setitem(sys.modules, fake_module.__name__, fake_module)
    trace = tmp_path / "provider.json"
    with httpx.Client() as client:
        create_session(configured(), "", client, Purpose.EDIT_WORKSPACE, trace_path=trace)
    assert observed == [trace]
