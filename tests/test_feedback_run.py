# @feature experiments
# @spec docs/features/experiments.md
"""Exercise the shared spend gate without live provider or Nexus calls."""

import json
from decimal import Decimal
from pathlib import Path
from threading import Barrier, Event
from types import SimpleNamespace
from typing import cast

import httpx
import pytest

from langbench.catalog.store import Catalog
from langbench.experiments import batch
from langbench.experiments.batch import BatchControl, BatchResult, BoundAttempt
from langbench.experiments.plan import Attempt, ExperimentConfig, Plan, freeze
from langbench.experiments.runner import AttemptResult
from langbench.providers.api import ModelConfig
from langbench.providers.recovery import ProviderBlocked, RecoveryPolicy
from langbench.providers.session import Session, SessionGroup
from scripts import feedback_run as driver
from scripts.domain_run import KeyMonitor, RuntimeLease, sha


def test_spend_watch_pauses_on_unknown_counter_and_cancels_at_cap(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    control = BatchControl()
    cancelled: list[bool] = []
    monkeypatch.setattr(control.sessions, "cancel", lambda: cancelled.append(True))
    monkeypatch.setattr(driver, "POLL_SECONDS", 0.001)

    class Monitor:
        permanent_status: int | None = None
        until_retry = 0.001

        def __init__(self) -> None:
            self.observations = iter((Decimal("9.8"), None, Decimal("10")))
            self.admission_states: list[bool] = []

        def observe(self) -> Decimal | None:
            assert cancelled == []
            self.admission_states.append(control.admitting)
            return next(self.observations)

    probe = Monitor()
    reason = driver.watch_spending(
        cast(KeyMonitor, probe), control, Decimal("10"), Event(), Event()
    )
    assert reason == "spend_threshold" and control.stopped and not control.admitting
    assert probe.admission_states == [False, True, False]
    assert cancelled == [True]


def small_study(
    tmp_path: Path,
) -> tuple[driver.Study, driver.Release, dict[driver.ArmLabel, driver.LoadedArm]]:
    catalog = Catalog(Path("tasks"))
    digest = "a" * 64
    arms: dict[driver.ArmLabel, driver.LoadedArm] = {}
    for label in driver.ARM_COUNTS:
        output = tmp_path / label
        spec = driver.Arm(
            label=label,
            plan=output / "plan.json",
            catalog=catalog.root,
            runtime=output / "runtime.json",
            output=output,
        )
        config = ExperimentConfig(
            name=label,
            models={
                "probe": ModelConfig(
                    provider="responses",
                    model="scripted",
                    api_key_env=driver.KEY_ENV,
                    recovery=RecoveryPolicy(),
                )
            },
            variants=(catalog.variants()[0].id,),
            repetitions=8 if label == "legacy-raw" else 2,
            parallelism=8,
        )
        plan = freeze(config, catalog, "sha256:synthetic")
        runtime = RuntimeLease(image=plan.image, lease_name="test", lease_id="test")
        binding = driver.ArmRelease(
            plan_sha256=digest,
            plan_mtime_ns=1,
            runtime_sha256=digest,
            definition_sha256=digest,
            run_id=label,
        )
        arms[label] = driver.LoadedArm(spec, plan, catalog, runtime, binding)
    baseline = tmp_path / "baseline.json"
    baseline.write_text('{"key_usage_usd":"0"}')
    study = driver.Study(
        arms=tuple(a.spec for a in arms.values()),
        baseline=baseline,
        spend_limit_usd=Decimal(10),
        parallelism=8,
    )
    release = driver.Release(
        passed=True,
        study_sha256=digest,
        driver_sha256=digest,
        monitor_sha256=digest,
        baseline_sha256=digest,
        arms={label: a.released for label, a in arms.items()},
    )
    return study, release, arms


def save_result(plan: Plan, attempt: Attempt, destination: Path) -> AttemptResult:
    result = AttemptResult(
        attempt=attempt,
        started_at="2026-11-10T00:00:00Z",
        image=plan.image,
        catalog_digest=plan.catalog_digest,
        harness_digest=plan.harness_digest,
        prompt_digest="scripted",
        source_digest=None,
        status="completed",
        error=None,
        turns=(),
        tool_calls=0,
        implementation_seconds=0,
        grade=None,
        total_tokens=None,
        cost_usd=None,
    )
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "result.json").write_text(result.model_dump_json())
    return result


def test_interleave_preserves_arm_bindings_and_skips_only_terminal_results(tmp_path: Path) -> None:
    _, _, arms = small_study(tmp_path)
    ordered = driver.interleaved_jobs(arms, "reject")
    assert tuple(j.plan.config.name for j in ordered) == driver.INTERLEAVE * 2
    assert all(
        j.attempt in j.plan.attempts and j.destination.parent.parent.name == j.plan.config.name
        for j in ordered
    )
    first = ordered[0]
    save_result(first.plan, first.attempt, first.destination)
    assert driver.interleaved_jobs(arms, "resume") == ordered[1:]
    partial = ordered[1].destination
    partial.mkdir(parents=True)
    with pytest.raises(ValueError, match="Incomplete attempt requires inspection"):
        driver.interleaved_jobs(arms, "resume")


def test_cap_cancels_one_eight_worker_pool_while_result_archival_is_busy(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    study, release, arms = small_study(tmp_path)
    study_path, release_path = tmp_path / "study.json", tmp_path / "release.json"
    study_path.write_text(study.model_dump_json())
    release_path.write_text(release.model_dump_json())
    monkeypatch.setattr(driver, "load_released_arms", lambda *_: (study, release, arms))
    monkeypatch.setattr(driver, "check_runtime", lambda *_: None)
    monkeypatch.setattr(driver, "POLL_SECONDS", 0.001)
    monkeypatch.setenv(driver.KEY_ENV, "synthetic-key")
    first = driver.interleaved_jobs(arms, "reject")[0].attempt
    workers_ready = Barrier(8, timeout=5)
    archiving = Event()
    cancelled = Event()
    groups: list[SessionGroup] = []

    class Monitor:
        permanent_status: int | None = None
        until_retry = 0.001
        delta: Decimal | None = None

        def observe(self) -> Decimal:
            if self.delta is None:
                self.delta = Decimal("9.9")
            else:
                assert archiving.wait(5)
                self.delta = Decimal("10")
            return self.delta

    def forbidden(_: httpx.Request) -> httpx.Response:
        raise AssertionError("unexpected real request")

    client = httpx.Client
    monkeypatch.setattr(httpx, "Client", lambda: client(transport=httpx.MockTransport(forbidden)))
    monkeypatch.setattr(driver, "KeyMonitor", lambda *_: Monitor())

    def execute(
        plan: Plan,
        attempt: Attempt,
        catalog: Catalog,
        destination: Path,
        key: str,
        http: httpx.Client,
        session_group: SessionGroup,
    ) -> AttemptResult:
        groups.append(session_group)
        session = cast(Session, type("SessionProbe", (), {"close": lambda _: cancelled.set()})())
        session_group.add(session)
        destination.mkdir(parents=True)
        (destination / "provider.json").write_text("[]")
        try:
            workers_ready.wait()
            if attempt == first:
                return save_result(plan, attempt, destination)
            assert cancelled.wait(5)
            (destination / "pending-state.json").write_text("{}")
            raise ProviderBlocked("cancelled for test")
        finally:
            session_group.remove(session)

    def archive(plan: Plan, catalog: Catalog, directory: Path, result: AttemptResult) -> None:
        archiving.set()
        assert cancelled.wait(5)
        (directory / result.attempt.id / "nexus-record.json").write_text('{"run_id":"synthetic"}')

    monkeypatch.setattr(batch, "run_attempt", execute)
    monkeypatch.setattr(driver, "_archive_result", archive)
    closure = driver.run_study(study_path, release_path, tmp_path, "reject", Event())
    assert len(groups) == 8 and len({id(group) for group in groups}) == 1
    assert closure.stop == "spend_threshold" and closure.all_invocations_closed
    assert (closure.recorded, closure.pending, len(closure.partial_attempts)) == (1, 11, 7)
    assert closure.arms["legacy-raw"].nexus_recorded == 1
    assert (tmp_path / "session-001-closed.json").read_bytes() == (
        tmp_path / "DRIVER-CLOSED.json"
    ).read_bytes()
    with pytest.raises(ValueError, match="Incomplete attempt requires inspection"):
        driver.run_study(study_path, release_path, tmp_path, "resume", Event())


def test_spend_amendment_keeps_closed_session_and_resumes_at_fifty(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    study, release, arms = small_study(tmp_path)
    study_path, release_path = tmp_path / "study.json", tmp_path / "release.json"
    original = tmp_path / "feedback_run.original.py"
    original.write_text("# frozen original driver fixture\n")
    study_path.write_text(study.model_dump_json())
    release = release.model_copy(
        update={
            "study_sha256": sha(study_path),
            "driver_sha256": sha(original),
            "baseline_sha256": sha(study.baseline),
        }
    )
    release_path.write_text(release.model_dump_json())
    identity = driver.SessionIdentity(
        session_id=1,
        study_sha256=release.study_sha256,
        release_sha256=sha(release_path),
        driver_sha256=release.driver_sha256,
        baseline_sha256=release.baseline_sha256,
    )
    ordered = driver.interleaved_jobs(arms, "reject")
    first = ordered[0]
    save_result(first.plan, first.attempt, first.destination)
    start = tmp_path / "session-001-start.json"
    end = tmp_path / "session-001-closed.json"
    start.write_text(
        driver.Started(
            **identity.model_dump(),
            started_at="2026-11-10T00:00:00Z",
            selected_attempts=12,
            admission_order_sha256="a" * 64,
        ).model_dump_json()
    )
    end.write_text(
        driver.Closure(
            **identity.model_dump(),
            finished_at="2026-11-10T01:00:00Z",
            scheduled=12,
            recorded=1,
            pending=11,
            stop="spend_threshold",
            partial_attempts=(),
            key_spend_delta_last_observation_usd=Decimal("10.1"),
            arms={label: driver.arm_progress(arm) for label, arm in arms.items()},
        ).model_dump_json()
    )
    prior_bytes = (start.read_bytes(), end.read_bytes())
    amendment = tmp_path / "spend-amendment.json"
    amendment.write_text(
        json.dumps(
            {
                "study_sha256": release.study_sha256,
                "release_sha256": sha(release_path),
                "baseline_sha256": release.baseline_sha256,
                "original_driver_source": str(original),
                "controller_sha256": sha(Path(driver.__file__)),
                "previous_spend_limit_usd": 10,
                "spend_limit_usd": 50,
                "authorized_at": "2026-11-10T00:30:00Z",
                "prior_session_starts": [sha(start)],
            }
        )
    )
    limits: list[Decimal] = []

    def watch(monitor: KeyMonitor, control: BatchControl, limit: Decimal, *_: Event) -> None:
        limits.append(limit)

    def schedule(jobs: tuple[BoundAttempt, ...], *_: object) -> BatchResult:
        assert jobs == ordered[1:]
        return BatchResult(results=(), stopped_reason=None, pending=len(jobs))

    def released(
        *paths: Path,
    ) -> tuple[driver.Study, driver.Release, dict[driver.ArmLabel, driver.LoadedArm]]:
        assert paths == (study_path, release_path, original)
        return study, release, arms

    client = httpx.Client
    monkeypatch.setattr(
        httpx,
        "Client",
        lambda: client(transport=httpx.MockTransport(lambda _: pytest.fail("API request"))),
    )
    monkeypatch.setenv(driver.KEY_ENV, "synthetic-key")
    monkeypatch.setattr(driver, "load_released_arms", released)
    monkeypatch.setattr(driver, "check_runtime", lambda *_: None)
    monkeypatch.setattr(driver, "KeyMonitor", lambda *_: SimpleNamespace(delta=Decimal("10.1")))
    monkeypatch.setattr(driver, "watch_spending", watch)
    monkeypatch.setattr(driver, "run_bound_batch", schedule)

    closure = driver.run_study(study_path, release_path, tmp_path, "resume", Event(), amendment)

    assert limits == [Decimal(50)]
    assert (start.read_bytes(), end.read_bytes()) == prior_bytes
    assert closure.session_id == 2 and closure.effective_spend_limit_usd == Decimal(50)
    assert closure.amendment_sha256 == sha(amendment)
    assert closure.study_sha256 == identity.study_sha256
    assert closure.release_sha256 == identity.release_sha256
    assert closure.baseline_sha256 == identity.baseline_sha256
    assert closure.driver_sha256 == sha(Path(driver.__file__))

    start.write_bytes(prior_bytes[0] + b"\n")
    with pytest.raises(ValueError, match="Original session start differs"):
        driver.run_study(study_path, release_path, tmp_path, "resume", Event(), amendment)
    start.write_bytes(prior_bytes[0])
    partial = json.loads(prior_bytes[1])
    partial["partial_attempts"] = [ordered[1].attempt.id]
    end.write_text(json.dumps(partial))
    with pytest.raises(ValueError, match="requires a clean previous session closure"):
        driver.run_study(study_path, release_path, tmp_path, "resume", Event(), amendment)
    assert limits == [Decimal(50)]
