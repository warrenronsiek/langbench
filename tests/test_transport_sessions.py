# @feature providers
# @spec docs/features/providers.md
# @boundary Fake module registration and serialized events simulate external transports.
"""Transport dispatch and lifecycle use fake subscription sessions without subprocesses."""

import json
import sys
from pathlib import Path
from types import ModuleType

import httpx
import pytest
from pydantic import JsonValue

from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade
from langbench.experiments import judge, runner
from langbench.experiments.plan import ExperimentConfig, freeze
from langbench.providers.api import (
    ModelConfig,
    ProviderError,
    Purpose,
    ToolCall,
    ToolResult,
    Turn,
    Usage,
)


def codex_config() -> ModelConfig:
    return ModelConfig.model_validate(
        {
            "provider": "codex",
            "model": "mock-codex",
            "codex": {"version": "mock", "sha256": "a" * 64},
        }
    )


class FakeSession:
    def __init__(self, mode: str = "completed") -> None:
        self.trace: list[JsonValue] = []
        self.mode = mode
        self.closed = False
        self.limits: list[int | None] = []
        self.results: list[tuple[ToolResult, ...]] = []

    def turn(
        self, prompt: str, results: tuple[ToolResult, ...], max_output: int | None, timeout: float
    ) -> Turn:
        self.limits.append(max_output)
        self.results.append(results)
        self.trace.extend(
            [{"method": "turn/start"}, {"method": "item/started"}, {"method": "turn/completed"}]
        )
        if self.mode == "provider_failure":
            raise ProviderError("mock subscription unavailable")
        text = "done"
        if self.mode == "judge":
            text = json.dumps(
                {
                    "summary": "mock",
                    "requirements": [],
                    "limitations": [],
                    "contradicts_executable_grade": False,
                }
            )
        elif self.mode == "invalid_judge":
            text = "unstructured assessment"
        calls: tuple[ToolCall, ...] = ()
        usage: Usage | None = Usage(input=10, output=3, cached_input=0)
        if self.mode == "tool" and len(self.limits) == 1:
            calls = (ToolCall(id="one", name="shell", command="inspect workspace", stdin=""),)
            usage = None
        return Turn(
            text=text,
            calls=calls,
            usage=usage,
            model="mock-codex",
            stop="completed",
            termination="tool_use" if calls else "complete",
        )

    def close(self) -> None:
        self.closed = True


def measured_grade() -> Grade:
    return Grade.model_validate(
        {
            "build": {"status": "exited", "exit_code": 0, "stdout": "", "stderr": "", "seconds": 0},
            "execution": None,
            "cases": [],
            "protocol_error": "scripted grade, not model evidence",
        }
    )


def test_session_factory_selects_lazy_codex_and_existing_api_transports(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from langbench.providers.api import ProviderSession
    from langbench.providers.session import create_session

    created: list[tuple[ModelConfig, Purpose]] = []
    fake = FakeSession()
    module = ModuleType("langbench.providers.codex")

    def constructor(config: ModelConfig, purpose: Purpose = Purpose.IMPLEMENT) -> FakeSession:
        created.append((config, purpose))
        return fake

    monkeypatch.setattr(module, "CodexSession", constructor, raising=False)
    monkeypatch.setitem(sys.modules, "langbench.providers.codex", module)
    with httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(500))) as client:
        subscription = create_session(codex_config(), "", client, Purpose.ASSESS)
        assert subscription is fake
        assert created == [(codex_config(), Purpose.ASSESS)]
        api = create_session(
            ModelConfig(provider="responses", model="mock-api"), "fake-key", client
        )
        assert isinstance(api, ProviderSession)
        api.close()


@pytest.mark.parametrize(
    "failure",
    [
        "completed",
        "provider_failure",
        "submission_failure",
        "grading_failure",
        "sandbox_failure",
        "tool",
    ],
)
def test_runner_routes_subscription_turns_and_always_closes_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, failure: str
) -> None:
    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "subscription-lifecycle",
            "models": {"probe": codex_config().model_dump()},
            "variants": ["ledger/python/descriptive"],
            "repetitions": 1,
            "budget": {"max_output_tokens": "provider-default"},
        }
    )
    plan = freeze(config, catalog, "sha256:mock")
    session = FakeSession(failure)
    purposes: list[Purpose] = []

    def factory(
        config: ModelConfig, key: str, client: httpx.Client, purpose: Purpose = Purpose.IMPLEMENT
    ) -> FakeSession:
        assert config.provider == "codex" and key == ""
        purposes.append(purpose)
        return session

    monkeypatch.setattr(runner, "create_session", factory, raising=False)

    def sandbox(image: str, output_limit: int) -> object:
        if failure == "sandbox_failure":
            raise RuntimeError("mock sandbox startup failed")
        from langbench.execution.sandbox import CommandResult

        class Commands:
            def run(
                self, workspace: Path, command: str, stdin: str, timeout: float
            ) -> CommandResult:
                assert command == "inspect workspace"
                return CommandResult(
                    status="exited", exit_code=0, stdout="mock Docker", stderr="", seconds=0
                )

        return Commands()

    def grading(*args: object) -> Grade:
        if failure == "grading_failure":
            raise RuntimeError("mock grading failed")
        return measured_grade()

    monkeypatch.setattr(runner, "DockerSandbox", sandbox)
    monkeypatch.setattr(runner, "grade", grading)
    if failure == "submission_failure":

        def submission(path: Path) -> str:
            raise ValueError("mock unreadable submission")

        monkeypatch.setattr(runner, "read_submission", submission)
    with httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(500))) as client:
        result = runner.run_attempt(
            plan, plan.attempts[0], catalog, tmp_path / "attempt", "", client
        )
    assert session.closed
    assert purposes == [Purpose.IMPLEMENT]
    assert all(limit is None for limit in session.limits)
    assert result.cost_usd is None and result.known_cost_usd is None
    assert result.total_tokens is None
    if failure == "tool":
        assert result.tool_calls == 1
        assert session.results[1][0].id == "one"
        assert result.known_tokens == 13
    elif failure not in {"provider_failure", "sandbox_failure"}:
        assert result.known_tokens == 13
    assert (tmp_path / "attempt" / "result.json").exists()
    assert json.loads((tmp_path / "attempt" / "provider.json").read_text()) == session.trace


@pytest.mark.parametrize("mode", ["judge", "invalid_judge", "provider_failure"])
def test_judge_uses_tool_free_subscription_and_closes_on_all_outcomes(
    monkeypatch: pytest.MonkeyPatch, mode: str
) -> None:
    session = FakeSession(mode)
    purposes: list[Purpose] = []

    def factory(
        config: ModelConfig, key: str, client: httpx.Client, purpose: Purpose = Purpose.IMPLEMENT
    ) -> FakeSession:
        assert key == ""
        purposes.append(purpose)
        return session

    monkeypatch.setattr(judge, "create_session", factory, raising=False)
    with httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(500))) as client:
        result = judge.assess(
            codex_config(), "", client, "contract", "reference", "submission", "{}"
        )
    assert session.closed
    assert session.limits == [None]
    assert purposes == [Purpose.ASSESS]
    assert result.cost_usd is None
    assert (
        result.status
        == {
            "judge": "assessed",
            "invalid_judge": "invalid_assessment",
            "provider_failure": "provider_error",
        }[mode]
    )


@pytest.mark.parametrize("later_failure", [False, True])
def test_subscription_progress_counter_controls_budget_and_survives_later_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, later_failure: bool
) -> None:
    from langbench.execution.sandbox import CommandResult

    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "subscription-progress",
            "models": {"probe": codex_config().model_dump()},
            "variants": ["ledger/python/descriptive"],
            "repetitions": 1,
            "budget": {
                "max_output_tokens": "provider-default",
                "max_reported_tokens": 100 if later_failure else 10,
            },
        }
    )
    plan = freeze(config, catalog, "sha256:mock")

    class ProgressSession(FakeSession):
        def turn(
            self,
            prompt: str,
            results: tuple[ToolResult, ...],
            max_output: int | None,
            timeout: float,
        ) -> Turn:
            if self.limits:
                if later_failure:
                    self.trace.append({"method": "error", "message": "mock later failure"})
                    raise ProviderError("mock later provider failure")
                raise AssertionError("the reported token threshold must stop additional turns")
            turn = super().turn(prompt, results, max_output, timeout)
            return turn.model_copy(update={"cumulative_tokens": 11})

    session = ProgressSession("tool")

    def factory(
        config: ModelConfig, key: str, client: httpx.Client, purpose: Purpose = Purpose.IMPLEMENT
    ) -> FakeSession:
        return session

    class Commands:
        def run(self, workspace: Path, command: str, stdin: str, timeout: float) -> CommandResult:
            return CommandResult(status="exited", exit_code=0, stdout="mock", stderr="", seconds=0)

    monkeypatch.setattr(runner, "create_session", factory)
    monkeypatch.setattr(runner, "DockerSandbox", lambda _, **kwargs: Commands())
    monkeypatch.setattr(runner, "grade", lambda *args: measured_grade())
    with httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(500))) as client:
        result = runner.run_attempt(
            plan, plan.attempts[0], catalog, tmp_path / "attempt", "", client
        )
    assert session.closed
    assert len(result.turns) == 1
    assert result.known_tokens == 11
    assert result.total_tokens is None and result.cost_usd is None
    assert result.status == ("provider_error" if later_failure else "budget_exhausted")
    if not later_failure:
        assert result.grade == measured_grade()
