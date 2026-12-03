# @feature experiments
# @spec docs/features/experiments.md
# @boundary Scripted source answers and public-only feedback isolate the submission protocol.
import hashlib
import json
from pathlib import Path

import httpx
import pytest

from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade
from langbench.experiments import runner
from langbench.experiments.plan import ExperimentConfig, freeze
from langbench.providers.api import ModelConfig, Purpose, ToolResult, Turn, Usage


def source_config() -> ExperimentConfig:
    return ExperimentConfig.model_validate(
        {
            "name": "source-test",
            "interaction": "source-revision",
            "models": {"probe": {"provider": "responses", "model": "fake-model"}},
            "variants": ["ledger/python/descriptive"],
            "repetitions": 1,
            "budget": {"max_turns": 3, "max_seconds": 600},
        }
    )


def feedback_grade() -> Grade:
    command = {"status": "exited", "exit_code": 0, "stdout": "", "stderr": "", "seconds": 0}
    return Grade.model_validate(
        {
            "build": command,
            "execution": command,
            "protocol_error": None,
            "cases": [
                {
                    "id": "public-example",
                    "kind": "feature",
                    "requirement": "public",
                    "expected": "42",
                    "actual": "42",
                    "passed": True,
                }
            ],
        }
    )


def test_source_interaction_is_explicit_and_default_agentic_plan_is_preserved() -> None:
    config = source_config()
    assert config.interaction == "source-revision"
    baseline = ExperimentConfig.model_validate(
        {"name": "old", "models": {"probe": {"provider": "responses", "model": "fake-model"}}}
    )
    assert baseline.interaction == "agentic-shell"
    with pytest.raises(ValueError):
        ExperimentConfig.model_validate({**config.model_dump(), "interaction": "guess-source"})


@pytest.mark.parametrize("bad_round", [None, 0, 1])
def test_harness_applies_exact_complete_source_and_uses_only_public_revision_feedback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, bad_round: int | None
) -> None:
    config = source_config()
    catalog = Catalog(Path("tasks"))
    plan = freeze(config, catalog, "sha256:mock")
    sources = (
        "def solve(text):\n    return 'first'\n",
        "def solve(text):\n    return 'second'\n",
        "def solve(text):\n    return 'third'\n",
    )
    prompts: list[str] = []
    public_sources: list[str] = []
    final_sources: list[str] = []

    class SourceSession:
        def __init__(self) -> None:
            self.trace: list[object] = []
            self.closed = False

        def turn(
            self,
            prompt: str,
            results: tuple[ToolResult, ...],
            max_output: int | None,
            timeout: float,
        ) -> Turn:
            assert results == (), "source revision must never send or execute shell commands"
            assert 590 < timeout <= 600, "source answers use the declared remaining time budget"
            index = len(prompts)
            prompts.append(prompt)
            text = (
                "not structured JSON"
                if index == bad_round
                else json.dumps({"source": sources[index]})
            )
            self.trace.append({"request": prompt, "response": text})
            return Turn(
                text=text,
                calls=(),
                usage=Usage(input=10, output=5, cached_input=0),
                model="fake-model",
                stop="completed",
                termination="complete",
            )

        def close(self) -> None:
            self.closed = True

    session = SourceSession()

    def factory(
        model: ModelConfig, key: str, client: httpx.Client, purpose: Purpose = Purpose.IMPLEMENT
    ) -> SourceSession:
        assert purpose == Purpose.SUBMIT_SOURCE
        return session

    def packet(*args: object) -> str:
        return "PUBLIC_CONTRACT\nCOMPLETE_PUBLIC_STARTER\nCOMPLETE_PUBLIC_RUNNER\nPUBLIC_EXAMPLES"

    def public_feedback(*args: object) -> Grade:
        source = args[2]
        assert isinstance(source, str)
        public_sources.append(source)
        return feedback_grade()

    def final_grade(*args: object) -> Grade:
        assert len(public_sources) == 3, "hidden grade must run only after all source revisions"
        source = args[2]
        assert isinstance(source, str)
        final_sources.append(source)
        return feedback_grade().model_copy(update={"protocol_error": "HIDDEN_ONLY_RESULT"})

    monkeypatch.setattr(runner, "create_session", factory)
    monkeypatch.setattr(runner, "DockerSandbox", lambda _, **kwargs: object())
    monkeypatch.setattr(runner, "source_packet", packet)
    monkeypatch.setattr(runner, "public_feedback", public_feedback)
    monkeypatch.setattr(runner, "grade", final_grade)
    destination = tmp_path / "attempt"
    with httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(500))) as client:
        result = runner.run_attempt(plan, plan.attempts[0], catalog, destination, "", client)
    assert session.closed
    assert all("HIDDEN_ONLY_RESULT" not in prompt for prompt in prompts)
    assert result.tool_calls == 0
    if bad_round is None:
        assert len(prompts) == 3, "public success must not remove later revision opportunities"
        assert public_sources == list(sources)
        assert final_sources == [sources[-1]]
        assert result.status == "completed" and result.grade is not None
        assert (destination / "submission.txt").read_text() == sources[-1]
        for index, source in enumerate(sources, 1):
            revision = destination / "revisions" / str(index)
            assert (revision / "source.txt").read_text() == source
            assert (revision / "source.sha256").read_text().strip() == hashlib.sha256(
                source.encode()
            ).hexdigest()
            assert (revision / "public-grade.json").exists()
            assert (revision / "prompt.txt").read_text() == prompts[index - 1]
    else:
        assert result.status == "submission_error"
        assert result.grade is None and final_sources == []
        assert len(public_sources) == bad_round


@pytest.mark.parametrize("termination", ["refused", "truncated", "provider_error"])
def test_noncompleted_source_answers_are_not_semantically_graded(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, termination: str
) -> None:
    config = source_config()
    catalog = Catalog(Path("tasks"))
    plan = freeze(config, catalog, "sha256:mock")

    class TerminalSession:
        trace: list[object] = []

        def turn(
            self,
            prompt: str,
            results: tuple[ToolResult, ...],
            max_output: int | None,
            timeout: float,
        ) -> Turn:
            return Turn.model_validate(
                {
                    "text": json.dumps({"source": "print(42)\n"}),
                    "calls": [],
                    "usage": None,
                    "model": "fake-model",
                    "stop": "raw-provider-stop",
                    "termination": termination,
                }
            )

        def close(self) -> None:
            pass

    def forbidden_grade(*args: object) -> Grade:
        raise AssertionError("a noncompleted source answer is not a semantic correctness failure")

    monkeypatch.setattr(runner, "create_session", lambda *args: TerminalSession())
    monkeypatch.setattr(runner, "DockerSandbox", lambda _, **kwargs: object())
    monkeypatch.setattr(runner, "source_packet", lambda *args: "complete public packet")
    monkeypatch.setattr(runner, "public_feedback", forbidden_grade)
    monkeypatch.setattr(runner, "grade", forbidden_grade)
    with httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(500))) as client:
        result = runner.run_attempt(
            plan, plan.attempts[0], catalog, tmp_path / "attempt", "", client
        )
    assert result.status == termination
    assert result.grade is None and result.source_digest is None
    assert result.turns[0].stop == "raw-provider-stop"


def test_source_budget_keeps_last_valid_candidate_without_an_extra_request(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config = source_config()
    config = config.model_copy(
        update={"budget": config.budget.model_copy(update={"max_reported_tokens": 15})}
    )
    catalog = Catalog(Path("tasks"))
    plan = freeze(config, catalog, "sha256:mock")
    source = "def solve(text):\n    return 42\n"
    calls = 0

    class LimitedSession:
        trace: list[object] = []

        def turn(
            self,
            prompt: str,
            results: tuple[ToolResult, ...],
            max_output: int | None,
            timeout: float,
        ) -> Turn:
            nonlocal calls
            calls += 1
            assert calls == 1, "reported budget must stop another source revision"
            return Turn(
                text=json.dumps({"source": source}),
                calls=(),
                usage=Usage(input=10, output=5, cached_input=0),
                model="fake-model",
                stop="completed",
                termination="complete",
            )

        def close(self) -> None:
            pass

    graded: list[str] = []

    def final_grade(*args: object) -> Grade:
        actual = args[2]
        assert isinstance(actual, str)
        graded.append(actual)
        return feedback_grade()

    monkeypatch.setattr(runner, "create_session", lambda *args: LimitedSession())
    monkeypatch.setattr(runner, "DockerSandbox", lambda _, **kwargs: object())
    monkeypatch.setattr(runner, "source_packet", lambda *args: "complete public packet")
    monkeypatch.setattr(runner, "public_feedback", lambda *args: feedback_grade())
    monkeypatch.setattr(runner, "grade", final_grade)
    with httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(500))) as client:
        result = runner.run_attempt(
            plan, plan.attempts[0], catalog, tmp_path / "attempt", "", client
        )
    assert calls == 1 and result.status == "budget_exhausted"
    assert result.grade is not None and graded == [source]
