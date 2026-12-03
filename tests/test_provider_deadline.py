# @feature experiments
# @spec docs/features/experiments.md
# @boundary Fake provider latency verifies declared deadlines without external calls.
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest

from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade
from langbench.experiments import runner
from langbench.experiments.plan import ExperimentConfig, freeze
from langbench.providers.api import ProviderError, Turn


@pytest.mark.parametrize(
    ("elapsed_before_request", "response_seconds", "expected"),
    [(0, 180, "completed"), (510, 100, "provider_error"), (0, 30, "completed")],
)
def test_agentic_provider_can_use_remaining_declared_attempt_time(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    elapsed_before_request: int,
    response_seconds: int,
    expected: str,
) -> None:
    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "deadline-contract",
            "models": {"probe": {"provider": "responses", "model": "fake"}},
            "variants": ["ledger/python/descriptive"],
            "repetitions": 1,
            "budget": {"max_seconds": 600},
        }
    )
    plan = freeze(config, catalog, "sha256:mock")
    clock_calls = 0
    elapsed = float(elapsed_before_request)

    def clock() -> float:
        nonlocal clock_calls
        clock_calls += 1
        return 0 if clock_calls == 1 else elapsed

    class SlowProvider:
        trace: list[dict[str, object]] = []

        def turn(self, prompt: str, results: object, output: object, timeout: float) -> Turn:
            nonlocal elapsed
            self.trace.append({"simulated_response_seconds": response_seconds, "timeout": timeout})
            if response_seconds > timeout:
                elapsed += timeout
                raise ProviderError("simulated provider response deadline exceeded")
            elapsed += response_seconds
            return Turn(
                text="saved",
                calls=(),
                usage=None,
                model="fake",
                stop="completed",
                termination="complete",
            )

        def close(self) -> None:
            pass

    provider = SlowProvider()
    measured_grade = Grade.model_validate(
        {
            "build": {"status": "exited", "exit_code": 0, "stdout": "", "stderr": "", "seconds": 0},
            "execution": {
                "status": "exited",
                "exit_code": 0,
                "stdout": "1\n",
                "stderr": "",
                "seconds": 0,
            },
            "cases": [
                {
                    "id": "mock",
                    "kind": "feature",
                    "requirement": "mock",
                    "expected": "1",
                    "actual": "1",
                    "passed": True,
                }
            ],
            "protocol_error": None,
        }
    )
    monkeypatch.setattr(runner, "time", SimpleNamespace(monotonic=clock))
    monkeypatch.setattr(runner, "create_session", lambda *args: provider)
    monkeypatch.setattr(runner, "DockerSandbox", lambda *args, **kwargs: None)
    monkeypatch.setattr(runner, "grade", lambda *args: measured_grade)
    with httpx.Client(transport=httpx.MockTransport(lambda _: httpx.Response(500))) as client:
        result = runner.run_attempt(
            plan, plan.attempts[0], catalog, tmp_path / "attempt", "", client
        )
    assert result.status == expected
    assert (result.grade == measured_grade) == (expected == "completed")
    assert result.implementation_seconds <= config.budget.max_seconds
