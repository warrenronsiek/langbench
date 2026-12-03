# @feature experiments
# @spec docs/features/experiments.md
"""Batch scheduling uses fake attempts and networkless clients only."""

from pathlib import Path
from threading import Barrier, Event, Lock, get_ident

import httpx
import pytest

from langbench.catalog.store import Catalog
from langbench.experiments.plan import Attempt, ExperimentConfig, Plan, freeze
from langbench.experiments.runner import AttemptResult, AttemptStatus


def batch_plan() -> tuple[Plan, Catalog]:
    catalog = Catalog(Path("tasks"))
    config = ExperimentConfig.model_validate(
        {
            "name": "batch-test",
            "models": {
                "probe": {
                    "provider": "responses",
                    "model": "fake-model",
                    "api_key_env": "BATCH_TEST_API_KEY",
                }
            },
            "variants": [catalog.variants()[0].id],
            "repetitions": 5,
            "parallelism": 2,
        }
    )
    return freeze(config, catalog, "sha256:fake"), catalog


def fake_result(plan: Plan, attempt: Attempt, status: AttemptStatus) -> AttemptResult:
    return AttemptResult(
        attempt=attempt,
        started_at="2026-10-31T12:00:00Z",
        image=plan.image,
        catalog_digest=plan.catalog_digest,
        harness_digest=plan.harness_digest,
        prompt_digest="fake-prompt",
        source_digest=None,
        status=status,
        error=None,
        turns=(),
        tool_calls=0,
        implementation_seconds=0,
        grade=None,
        total_tokens=None,
        cost_usd=None,
    )


def isolate_clients(monkeypatch: pytest.MonkeyPatch) -> list[httpx.Client]:
    original = httpx.Client
    clients: list[httpx.Client] = []

    def create() -> httpx.Client:
        def forbidden(request: httpx.Request) -> httpx.Response:
            raise AssertionError("batch unit tests must not dispatch HTTP requests")

        client = original(transport=httpx.MockTransport(forbidden))
        clients.append(client)
        return client

    monkeypatch.setattr(httpx, "Client", create)
    return clients


def test_batch_runs_bounded_attempts_and_collects_callbacks_on_calling_thread(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.experiments import batch

    plan, catalog = batch_plan()
    clients = isolate_clients(monkeypatch)
    collector = get_ident()
    first_pair = Barrier(2, timeout=3)
    lock = Lock()
    active = 0
    peak = 0
    started: list[str] = []
    completed: list[str] = []

    def execute(
        passed_plan: Plan,
        attempt: Attempt,
        passed_catalog: Catalog,
        destination: Path,
        api_key: str,
        client: httpx.Client,
    ) -> AttemptResult:
        nonlocal active, peak
        assert passed_plan is plan and passed_catalog is catalog
        assert api_key == "fake-key"
        assert client in clients and not client.is_closed
        assert get_ident() != collector
        with lock:
            active += 1
            peak = max(peak, active)
            started.append(attempt.id)
            position = len(started)
        if position <= 2:
            first_pair.wait()
        result = fake_result(plan, attempt, "completed")
        destination.mkdir(parents=True)
        (destination / "result.json").write_text(result.model_dump_json())
        with lock:
            active -= 1
        return result

    def collect(result: AttemptResult) -> None:
        assert get_ident() == collector
        assert (tmp_path / result.attempt.id / "result.json").is_file()
        completed.append(result.attempt.id)

    monkeypatch.setattr(batch, "run_attempt", execute)
    result = batch.run_batch(
        plan, plan.attempts, catalog, tmp_path, {"BATCH_TEST_API_KEY": "fake-key"}, collect
    )
    assert peak == 2
    assert len(result.results) == len(plan.attempts)
    assert set(started) == set(completed) == {attempt.id for attempt in plan.attempts}
    assert result.pending == 0
    assert result.stopped_reason is None
    assert len(clients) == len(plan.attempts)
    assert all(client.is_closed for client in clients)


def test_bound_attempts_share_one_worker_pool_and_recovery_group(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.experiments import batch
    from langbench.providers.recovery import RecoveryPolicy
    from langbench.providers.session import SessionGroup

    original, catalog = batch_plan()
    models = {
        name: model.model_copy(update={"recovery": RecoveryPolicy()})
        for name, model in original.config.models.items()
    }
    plans = tuple(
        freeze(
            original.config.model_copy(update={"name": name, "models": models}),
            catalog,
            original.image,
        )
        for name in ("first-arm", "second-arm", "third-arm")
    )
    jobs = tuple(
        batch.BoundAttempt(plan, attempt, catalog, tmp_path / plan.config.name / attempt.id)
        for plan, attempt in zip(plans, (plan.attempts[0] for plan in plans), strict=True)
    )
    isolate_clients(monkeypatch)
    first_pair = Barrier(2, timeout=3)
    lock = Lock()
    groups: list[SessionGroup] = []
    active = peak = 0
    routed: list[tuple[str, str]] = []

    def execute(
        plan: Plan,
        attempt: Attempt,
        catalog: Catalog,
        destination: Path,
        api_key: str,
        client: httpx.Client,
        session_group: SessionGroup,
    ) -> AttemptResult:
        nonlocal active, peak
        assert destination == tmp_path / plan.config.name / attempt.id
        with lock:
            groups.append(session_group)
            active += 1
            peak = max(active, peak)
            first = len(groups) <= 2
        if first:
            first_pair.wait()
        with lock:
            active -= 1
        return fake_result(plan, attempt, "completed")

    def collect(job: batch.BoundAttempt, result: AttemptResult) -> None:
        routed.append((job.plan.config.name, result.attempt.id))

    monkeypatch.setattr(batch, "run_attempt", execute)
    outcome = batch.run_bound_batch(jobs, 2, {"BATCH_TEST_API_KEY": "fake-key"}, collect)
    assert outcome.pending == 0 and peak == 2
    assert len(groups) == 3 and len({id(group) for group in groups}) == 1
    assert set(routed) == {(job.plan.config.name, job.attempt.id) for job in jobs}


@pytest.mark.parametrize("failure_status", ["provider_error", "infrastructure_error"])
def test_batch_stops_admissions_on_outage_and_preserves_running_outcome(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, failure_status: AttemptStatus
) -> None:
    from langbench.experiments import batch

    plan, catalog = batch_plan()
    clients = isolate_clients(monkeypatch)
    pair_started = Barrier(2, timeout=3)
    finish_sibling = Event()
    started: list[str] = []
    collected: list[AttemptResult] = []
    collector = get_ident()

    def execute(
        passed_plan: Plan,
        attempt: Attempt,
        passed_catalog: Catalog,
        destination: Path,
        api_key: str,
        client: httpx.Client,
    ) -> AttemptResult:
        started.append(attempt.id)
        assert len(started) <= 2, "outage must stop further admissions"
        pair_started.wait()
        if attempt == plan.attempts[0]:
            status = failure_status
        else:
            assert finish_sibling.wait(3), "collector must process outage before waiting on sibling"
            status = "completed"
        result = fake_result(plan, attempt, status)
        destination.mkdir(parents=True)
        (destination / "result.json").write_text(result.model_dump_json())
        return result

    def collect(result: AttemptResult) -> None:
        assert get_ident() == collector
        collected.append(result)
        if result.status == failure_status:
            finish_sibling.set()

    monkeypatch.setattr(batch, "run_attempt", execute)
    result = batch.run_batch(
        plan, plan.attempts, catalog, tmp_path, {"BATCH_TEST_API_KEY": "fake-key"}, collect
    )
    assert len(started) == len(result.results) == len(collected) == 2
    assert result.stopped_reason == failure_status
    assert result.pending == len(plan.attempts) - 2
    assert {item.status for item in result.results} == {failure_status, "completed"}
    assert all(client.is_closed for client in clients)


def test_unexpected_attempt_exception_is_propagated_without_fabricated_results(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.experiments import batch

    plan, catalog = batch_plan()
    plan = plan.model_copy(update={"config": plan.config.model_copy(update={"parallelism": 1})})
    clients = isolate_clients(monkeypatch)
    started: list[str] = []
    collected: list[AttemptResult] = []

    def crash(
        passed_plan: Plan,
        attempt: Attempt,
        passed_catalog: Catalog,
        destination: Path,
        api_key: str,
        client: httpx.Client,
    ) -> AttemptResult:
        started.append(attempt.id)
        raise RuntimeError("unexpected runner crash: no complete attempt record")

    monkeypatch.setattr(batch, "run_attempt", crash)
    with pytest.raises(RuntimeError, match="unexpected runner crash"):
        batch.run_batch(
            plan,
            plan.attempts,
            catalog,
            tmp_path,
            {"BATCH_TEST_API_KEY": "fake-key"},
            collected.append,
        )
    assert started == [plan.attempts[0].id]
    assert collected == []
    assert not list(tmp_path.rglob("result.json"))
    assert all(client.is_closed for client in clients)


def test_callback_exception_drains_running_outcomes_before_propagating(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.experiments import batch

    plan, catalog = batch_plan()
    clients = isolate_clients(monkeypatch)
    pair_started = Barrier(2, timeout=3)
    finish_sibling = Event()
    started: list[str] = []
    collected: list[str] = []

    def execute(
        passed_plan: Plan,
        attempt: Attempt,
        passed_catalog: Catalog,
        destination: Path,
        api_key: str,
        client: httpx.Client,
    ) -> AttemptResult:
        started.append(attempt.id)
        assert len(started) <= 2
        pair_started.wait()
        if attempt != plan.attempts[0]:
            assert finish_sibling.wait(3)
        result = fake_result(plan, attempt, "completed")
        destination.mkdir(parents=True)
        (destination / "result.json").write_text(result.model_dump_json())
        return result

    def collect(result: AttemptResult) -> None:
        collected.append(result.attempt.id)
        if result.attempt == plan.attempts[0]:
            finish_sibling.set()
            raise ValueError("collector failed after attempt was saved")

    monkeypatch.setattr(batch, "run_attempt", execute)
    with pytest.raises(ValueError, match="collector failed"):
        batch.run_batch(
            plan, plan.attempts, catalog, tmp_path, {"BATCH_TEST_API_KEY": "fake-key"}, collect
        )
    assert set(started) == set(collected) == {attempt.id for attempt in plan.attempts[:2]}
    assert len(list(tmp_path.rglob("result.json"))) == 2
    assert all(client.is_closed for client in clients)
