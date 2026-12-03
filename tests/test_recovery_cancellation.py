# @feature experiments
# @spec docs/features/experiments.md
# @boundary Fake sessions retain the protocol's opaque JSON trace without HTTP dispatch.
from pathlib import Path
from threading import Event, Lock

import httpx
import pytest
from pydantic import JsonValue

from langbench.catalog.store import Catalog
from langbench.experiments.plan import Attempt, ExperimentConfig, Plan, freeze
from langbench.experiments.runner import AttemptResult
from langbench.providers.api import ModelConfig, ProviderBlocked, RecoveryPolicy, ToolResult, Turn


def test_keyboard_interrupt_closes_recovering_sessions_before_draining_workers(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.experiments import batch
    from langbench.providers.session import SessionGroup

    opened = Event()
    lock = Lock()

    class FakeSession:
        def __init__(self) -> None:
            self.trace: list[JsonValue] = []
            self.stopped = Event()

        def close(self) -> None:
            self.stopped.set()

        def turn(
            self,
            prompt: str,
            results: tuple[ToolResult, ...],
            max_output: int | None,
            timeout: float,
        ) -> Turn:
            raise AssertionError("No model calls in cancellation unit test")

    sessions: list[FakeSession] = []

    def execute(
        plan: Plan,
        attempt: Attempt,
        catalog: Catalog,
        destination: Path,
        api_key: str,
        client: httpx.Client,
        session_group: SessionGroup | None = None,
    ) -> AttemptResult:
        assert session_group is not None
        session = FakeSession()
        session_group.add(session)
        with lock:
            sessions.append(session)
            if len(sessions) == 2:
                opened.set()
        assert session.stopped.wait(3), "Batch waited for indefinite retries instead of cancelling"
        session_group.remove(session)
        raise ProviderBlocked("cancelled")

    def interrupt(*args: object, **kwargs: object) -> object:
        assert opened.wait(3)
        raise KeyboardInterrupt

    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig(
        name="cancel-test",
        models={
            "one": ModelConfig(
                provider="responses", model="one", api_key_env="FAKE_KEY", recovery=RecoveryPolicy()
            )
        },
        variants=(catalog.variants()[0].id,),
        repetitions=2,
        parallelism=2,
    )
    plan = freeze(config, catalog, "sha256:fake")
    monkeypatch.setattr(batch, "run_attempt", execute)
    monkeypatch.setattr(batch, "wait", interrupt)
    with pytest.raises(KeyboardInterrupt):
        batch.run_batch(
            plan, plan.attempts, catalog, tmp_path, {"FAKE_KEY": "test-only"}, lambda result: None
        )
    assert len(sessions) == 2 and all(s.stopped.is_set() for s in sessions)


def test_permanent_worker_failure_cancels_recovering_sibling_before_draining(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.experiments import batch
    from langbench.providers.session import SessionGroup

    sibling_opened = Event()
    sibling_cancelled = Event()

    class FakeSession:
        def __init__(self) -> None:
            self.trace: list[JsonValue] = []
            self.stopped = Event()

        def close(self) -> None:
            self.stopped.set()

        def turn(
            self,
            prompt: str,
            results: tuple[ToolResult, ...],
            max_output: int | None,
            timeout: float,
        ) -> Turn:
            raise AssertionError("No model calls in cancellation unit test")

    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig(
        name="permanent-failure-cancel-test",
        models={
            "one": ModelConfig(
                provider="responses", model="one", api_key_env="FAKE_KEY", recovery=RecoveryPolicy()
            )
        },
        variants=(catalog.variants()[0].id,),
        repetitions=2,
        parallelism=2,
    )
    plan = freeze(config, catalog, "sha256:fake")

    def execute(
        plan: Plan,
        attempt: Attempt,
        catalog: Catalog,
        destination: Path,
        api_key: str,
        client: httpx.Client,
        session_group: SessionGroup | None = None,
    ) -> AttemptResult:
        assert session_group is not None
        session = FakeSession()
        session_group.add(session)
        try:
            if attempt == plan.attempts[0]:
                assert sibling_opened.wait(3)
                raise ProviderBlocked("permanent request needs repair")
            sibling_opened.set()
            if session.stopped.wait(3):
                sibling_cancelled.set()
            raise ProviderBlocked("bounded stand-in for an indefinitely recovering sibling")
        finally:
            session.close()
            session_group.remove(session)

    monkeypatch.setattr(batch, "run_attempt", execute)
    with pytest.raises(ProviderBlocked, match="permanent request needs repair"):
        batch.run_batch(
            plan, plan.attempts, catalog, tmp_path, {"FAKE_KEY": "test-only"}, lambda result: None
        )
    assert sibling_cancelled.is_set(), "Permanent failure drained an unclosed recovering sibling"
