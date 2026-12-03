# @feature experiments
# @spec docs/features/experiments.md
# @boundary Controller HTTP/process doubles never invoke models, Docker or Nexus.
import hashlib
import json
import signal
import subprocess
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from email.utils import format_datetime
from pathlib import Path

import httpx
import pytest

from langbench.catalog.store import Catalog
from langbench.experiments.plan import ExperimentConfig, Plan, freeze
from langbench.experiments.runner import AttemptResult
from scripts import domain_run


def test_continuation_controller_retains_parent_result_and_runs_only_unresolved_child(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from langbench.experiments.continuation import ContinuationManifest, RetainedSlot

    config, plan = configuration(tmp_path, monkeypatch, repetitions=2)
    manifest_path = config.output / "continuation.json"
    manifest_path.write_text('{"synthetic":"manifest boundary is stubbed"}')
    config = config.model_copy(update={"continuation": manifest_path})
    release_path = config.output / "preregistration-verification.json"
    release = json.loads(release_path.read_text())
    release["continuation_manifest_sha256"] = domain_run.sha(manifest_path)
    release_path.write_text(json.dumps(release))
    parent = tmp_path / "parent"
    actual = plan.attempts[0].model_copy(update={"id": "actual-parent-id"})
    retained = AttemptResult(
        attempt=actual,
        started_at="2026-11-08T00:00:00Z",
        image=plan.image,
        catalog_digest=plan.catalog_digest,
        harness_digest="original-source-epoch",
        prompt_digest="original",
        source_digest=None,
        status="budget_exhausted",
        error=None,
        turns=(),
        tool_calls=0,
        implementation_seconds=2,
        grade=None,
        total_tokens=None,
        cost_usd=None,
    )
    slot = RetainedSlot.model_construct(
        child_attempt_id=plan.attempts[0].id, parent_attempt_id=actual.id, kind="retained"
    )
    manifest = ContinuationManifest.model_construct(parent_directory=parent, slots=(slot,))
    monkeypatch.setattr(domain_run, "load_continuation", lambda *_: manifest, raising=False)
    monkeypatch.setattr(domain_run, "retained_results", lambda *_: (retained,), raising=False)
    monkeypatch.setattr(
        domain_run,
        "pending_continuation",
        lambda *_: (
            ()
            if (config.output / "attempts" / plan.attempts[1].id / "result.json").exists()
            else (plan.attempts[1],)
        ),
        raising=False,
    )
    key_responses(monkeypatch, ["3.25"] * 6)
    commands: list[list[str]] = []

    def start(command: list[str], **_: object) -> Process:
        commands.append(command)

        def finish() -> int:
            completed(plan, config.output / "attempts", 1)
            return 0

        return Process(on_wait=finish)

    monkeypatch.setattr("scripts.domain_run.subprocess.Popen", start)
    closed = domain_run.run_controller(config)

    assert closed.recorded == 2 and closed.pending == 0 and closed.stop is None
    assert len(commands) == 1
    assert "--continuation" in commands[0] and str(manifest_path) in commands[0]
    assert not (config.output / "attempts" / plan.attempts[0].id).exists()
    started = json.loads((config.output / "session-001-start.json").read_text())
    assert started["continuation_manifest_sha256"] == domain_run.sha(manifest_path)


def configuration(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, repetitions: int = 1
) -> tuple[domain_run.ControllerConfig, Plan]:
    catalog = Catalog(Path("tasks"))
    settings = ExperimentConfig.model_validate(
        {
            "name": "domain-controller-test",
            "completion": "compile-gated",
            "models": {
                "probe": {
                    "provider": "responses",
                    "model": "qwen/qwen3-14b",
                    "endpoint": "https://openrouter.ai/api/v1/responses",
                    "openrouter": {
                        "only": ["deepinfra/fp8"],
                        "quantizations": ["fp8"],
                        "allow_fallbacks": False,
                        "require_parameters": True,
                    },
                    "recovery": {"strategy": "until-success"},
                }
            },
            "variants": [catalog.variants()[0].id],
            "repetitions": repetitions,
        }
    )
    plan = freeze(settings, catalog, "sha256:controller-test")
    root = tmp_path / "cohort"
    root.mkdir()
    path = root / "plan.json"
    path.write_text(plan.model_dump_json(indent=2))
    baseline = root / "baseline.json"
    baseline.write_text('{"key_usage_usd":"3.25","purpose":"original shared baseline"}')
    runtime = root / "runtime.json"
    runtime.write_text(
        json.dumps(
            {"image": plan.image, "lease_name": "owned-lease", "lease_id": "owned-container-id"}
        )
    )
    release = {
        "passed": True,
        "driver_sha256": hashlib.sha256(Path(domain_run.__file__).read_bytes()).hexdigest(),
        "plan_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "plan_mtime_ns": path.stat().st_mtime_ns,
        "baseline_sha256": hashlib.sha256(baseline.read_bytes()).hexdigest(),
    }
    (root / "preregistration-verification.json").write_text(json.dumps(release))
    monkeypatch.setenv("OPENROUTER_API_KEY", "PRIVATE-CONTROLLER-KEY")
    monkeypatch.setattr(domain_run, "validate_plan", lambda *_: None)
    monkeypatch.setattr(domain_run, "check_runtime", lambda *_: None)
    return domain_run.ControllerConfig(
        plan=path,
        output=root,
        catalog=Path("tasks").resolve(),
        baseline=baseline,
        runtime=runtime,
        spend_limit_usd=Decimal("10"),
        poll_seconds=0.01,
    ), plan


def key_responses(
    monkeypatch: pytest.MonkeyPatch, values: list[str | Exception | httpx.Response]
) -> None:
    original = httpx.Client
    queue = iter(values)

    def respond(request: httpx.Request) -> httpx.Response:
        assert str(request.url) == "https://openrouter.ai/api/v1/key"
        assert all(timeout <= 10 for timeout in request.extensions["timeout"].values())
        value = next(queue)
        if isinstance(value, Exception):
            raise value
        if isinstance(value, httpx.Response):
            return value
        return httpx.Response(
            200, json={"data": {"usage": value, "label": "PRIVATE LABEL", "hash": "PRIVATE HASH"}}
        )

    monkeypatch.setattr(
        "scripts.domain_run.httpx.Client", lambda: original(transport=httpx.MockTransport(respond))
    )


class Process:
    def __init__(self, on_wait: Callable[[], int] | None = None) -> None:
        self.pid = 54321
        self.returncode: int | None = None
        self.on_wait = on_wait

    def poll(self) -> int | None:
        return self.returncode

    def wait(self, timeout: float | None = None) -> int:
        if self.returncode is None and self.on_wait is not None:
            self.returncode = self.on_wait()
        if self.returncode is None:
            raise subprocess.TimeoutExpired("fake-child", timeout or 0)
        return self.returncode


def completed(plan: Plan, folder: Path, index: int = 0) -> None:
    attempt = plan.attempts[index]
    destination = folder / attempt.id
    destination.mkdir(parents=True, exist_ok=True)
    result = AttemptResult(
        attempt=attempt,
        started_at="2026-11-08T00:00:00Z",
        image=plan.image,
        catalog_digest=plan.catalog_digest,
        harness_digest=plan.harness_digest,
        prompt_digest="unit-only",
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
    (destination / "result.json").write_text(result.model_dump_json())


def test_wallet_threshold_before_admission_never_starts_child(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config, _ = configuration(tmp_path, monkeypatch)
    key_responses(monkeypatch, ["13.25"])

    def forbidden(*_: object, **__: object) -> None:
        raise AssertionError("paid child must not start")

    monkeypatch.setattr("scripts.domain_run.subprocess.Popen", forbidden)
    closed = domain_run.run_controller(config)
    assert closed.stop == "spend_threshold" and closed.recorded == 0 and closed.pending == 1
    assert closed.all_invocations_closed


def test_wallet_is_polled_during_busy_child_and_interrupt_preserves_pending(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config, plan = configuration(tmp_path, monkeypatch)
    key_responses(monkeypatch, ["3.25", "3.30", "13.30"])
    child = Process()
    spawned = []
    signals = []

    def spawn(command: list[str], **kwargs: object) -> Process:
        assert kwargs["start_new_session"] is True
        assert command[3:5] == ["--tasks", str(config.catalog)]
        spawned.append(command)
        return child

    def interrupt(pid: int, sig: int) -> None:
        signals.append((pid, sig))
        child.returncode = 130
        destination = config.output / "attempts" / plan.attempts[0].id
        destination.mkdir(parents=True)
        (destination / "pending-state.json").write_text('{"reason":"cancelled by spending guard"}')
        (destination / "provider.json").write_text(
            '[{"request":{"model":"probe"},"transport_error":"ReadTimeout"}]'
        )

    monkeypatch.setattr("scripts.domain_run.subprocess.Popen", spawn)
    monkeypatch.setattr("scripts.domain_run.os.killpg", interrupt)
    closed = domain_run.run_controller(config)
    assert len(spawned) == 1 and signals == [(54321, signal.SIGINT)]
    assert closed.stop == "spend_threshold" and closed.all_invocations_closed
    assert closed.recorded == 0 and closed.pending == 1
    assert closed.partial_attempts == (plan.attempts[0].id,)
    assert closed.accounting.unavailable_request_charges == 1
    assert closed.accounting.complete_reported_cost_total is None
    assert not (config.output / "attempts" / plan.attempts[0].id / "result.json").exists()
    captured = "".join(p.read_text() for p in config.output.glob("*.json*"))
    assert "PRIVATE" not in captured and "Authorization" not in captured


@pytest.mark.parametrize(
    "later",
    [
        "3.24",
        httpx.ConnectError("PRIVATE SERVER BODY"),
        httpx.ReadTimeout("PRIVATE BODY"),
        httpx.Response(429, headers={"retry-after": "120"}),
        httpx.Response(503),
    ],
)
def test_transient_metadata_does_not_interrupt_admitted_paid_child(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, later: str | Exception | httpx.Response
) -> None:
    config, plan = configuration(tmp_path, monkeypatch)
    key_responses(monkeypatch, ["3.25", later])

    def finish() -> int:
        completed(plan, config.output / "attempts")
        return 0

    child = Process(finish)
    monkeypatch.setattr("scripts.domain_run.subprocess.Popen", lambda *_, **__: child)

    def forbidden(*_: object) -> None:
        raise AssertionError("transient metadata must not interrupt already admitted paid work")

    monkeypatch.setattr("scripts.domain_run.os.killpg", forbidden)
    closed = domain_run.run_controller(config)
    assert closed.stop is None
    assert closed.all_invocations_closed and closed.recorded == 1 and closed.pending == 0
    assert "PRIVATE" not in (config.output / "DRIVER-CLOSED.json").read_text()


def test_resume_never_retries_recorded_or_partial_attempts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config, plan = configuration(tmp_path, monkeypatch)

    def forbidden(*_: object, **__: object) -> None:
        raise AssertionError("no child or HTTP admission expected")

    monkeypatch.setattr("scripts.domain_run.subprocess.Popen", forbidden)
    completed(plan, config.output / "attempts")
    closed = domain_run.run_controller(config.model_copy(update={"existing": "resume"}))
    assert closed.recorded == 1 and closed.pending == 0 and closed.stop is None
    (config.output / "attempts" / plan.attempts[0].id / "result.json").unlink()
    (config.output / "attempts" / plan.attempts[0].id / "pending-state.json").write_text("{}")
    closed = domain_run.run_controller(config.model_copy(update={"existing": "resume"}))
    assert closed.stop == "partial_attempt_requires_inspection" and closed.pending == 1


def test_costs_include_retries_and_partial_trace_unknowns(tmp_path: Path) -> None:
    directory = tmp_path / "partial"
    directory.mkdir()
    (directory / "provider.json").write_text(
        '[{"request":{},"response":{"usage":{"cost":0.001000000001}}},{"request":{},"status_code":429},{"request":{},"response":{"usage":{"cost":"0.002"}}}]'
    )
    result = domain_run.reported_accounting(tmp_path)
    assert result.reported_usd_subtotal == Decimal("0.003000000001")
    assert result.request_count_lower_bound == 3 and result.unavailable_request_charges == 1
    assert result.complete_reported_cost_total is None
    (directory / "provider.json").write_text('[{"request":')
    result = domain_run.reported_accounting(tmp_path)
    assert result.unreadable_trace_files == ("partial/provider.json",)
    assert result.complete_reported_cost_total is None


def test_child_that_closes_during_guard_failure_is_proven_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config, _ = configuration(tmp_path, monkeypatch)
    child = Process()
    monkeypatch.setattr("scripts.domain_run.subprocess.Popen", lambda *_, **__: child)
    original = httpx.Client
    count = 0

    def respond(request: httpx.Request) -> httpx.Response:
        nonlocal count
        count += 1
        if count == 1:
            return httpx.Response(200, json={"data": {"usage": "3.25"}})
        child.returncode = 130
        raise httpx.ConnectError("service unavailable")

    monkeypatch.setattr(
        "scripts.domain_run.httpx.Client", lambda: original(transport=httpx.MockTransport(respond))
    )
    closed = domain_run.run_controller(config)
    assert closed.stop == "cli_failed" and closed.all_invocations_closed


def test_missing_key_pauses_before_http_or_child(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config, _ = configuration(tmp_path, monkeypatch)
    monkeypatch.delenv("OPENROUTER_API_KEY")
    closed = domain_run.run_controller(config)
    assert closed.stop == "key_usage_unavailable" and closed.all_invocations_closed


def test_missing_trace_on_pending_case_is_unavailable_not_zero_cost(tmp_path: Path) -> None:
    destination = tmp_path / "interrupted"
    destination.mkdir()
    (destination / "pending-state.json").write_text("{}")
    accounting = domain_run.reported_accounting(tmp_path)
    assert accounting.unreadable_trace_files == ("interrupted/provider.json",)
    assert accounting.complete_reported_cost_total is None


def test_child_still_live_after_cancel_blocks_any_resume(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config, _ = configuration(tmp_path, monkeypatch)
    key_responses(monkeypatch, ["3.25", "13.25"])
    child = Process()
    monkeypatch.setattr("scripts.domain_run.subprocess.Popen", lambda *_, **__: child)
    monkeypatch.setattr("scripts.domain_run.os.killpg", lambda *_: None)
    closed = domain_run.run_controller(config)
    assert closed.stop == "spend_threshold" and not closed.all_invocations_closed
    with pytest.raises(ValueError, match="not proven closed"):
        domain_run.run_controller(config.model_copy(update={"existing": "resume"}))


def test_high_water_survives_decrease_recovery_and_a_new_monitor(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config, _ = configuration(tmp_path, monkeypatch)
    key_responses(monkeypatch, ["3.25", "3.40", "3.30", "3.45", "3.44"])
    clock = [0.0]
    monkeypatch.setattr("scripts.domain_run.time.monotonic", lambda: clock[0])
    with httpx.Client() as client:
        monitor = domain_run.KeyMonitor(Decimal("3.25"), client, "PRIVATE", config.output)
        assert monitor.observe() == Decimal("0.00")
        assert monitor.observe() == Decimal("0.15")
        assert monitor.observe() is None
        assert monitor.last == Decimal("3.40") and monitor.delta == Decimal("0.15")
        clock[0] = 2
        assert monitor.observe() == Decimal("0.20")
        resumed = domain_run.KeyMonitor(Decimal("3.25"), client, "PRIVATE", config.output)
        assert resumed.last == Decimal("3.45") and resumed.delta == Decimal("0.20")
        assert resumed.observe() is None and resumed.last == Decimal("3.45")
    snapshots = [
        json.loads(line)
        for line in (config.output / "spend-snapshots.jsonl").read_text().splitlines()
    ]
    assert snapshots[2]["key_usage_usd"] == "3.30" and snapshots[2]["delta_usd"] == "0.15"


@pytest.mark.parametrize("usage", [None, "", "NaN", "Infinity", "-1", False])
def test_unusable_key_counter_never_admits_work(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, usage: object
) -> None:
    config, _ = configuration(tmp_path, monkeypatch)
    original = httpx.Client
    monkeypatch.setattr(
        "scripts.domain_run.httpx.Client",
        lambda: original(
            transport=httpx.MockTransport(
                lambda _: httpx.Response(200, json={"data": {"usage": usage}})
            )
        ),
    )

    def forbidden(*_: object, **__: object) -> None:
        raise AssertionError("invalid accounting must stop before model admission")

    monkeypatch.setattr("scripts.domain_run.subprocess.Popen", forbidden)
    monkeypatch.setattr(
        "scripts.domain_run.time.sleep", lambda _: (_ for _ in ()).throw(KeyboardInterrupt())
    )
    closed = domain_run.run_controller(config)
    assert closed.stop == "user_interrupted" and closed.all_invocations_closed


def test_permanent_cli_pause_preserves_case_and_stops_new_batches(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config, plan = configuration(tmp_path, monkeypatch)
    key_responses(monkeypatch, ["3.25", "3.25"])
    spawned: list[Process] = []

    def pause() -> int:
        folder = config.output / "attempts" / plan.attempts[0].id
        folder.mkdir(parents=True)
        (folder / "pending-state.json").write_text('{"reason":"permanent request repair required"}')
        (folder / "provider.json").write_text('[{"request":{},"status_code":400}]')
        return 1

    child = Process(pause)

    def spawn(*_: object, **__: object) -> Process:
        spawned.append(child)
        return child

    monkeypatch.setattr("scripts.domain_run.subprocess.Popen", spawn)
    closed = domain_run.run_controller(config)
    assert len(spawned) == 1 and closed.stop == "partial_attempt_requires_inspection"
    assert closed.recorded == 0 and closed.pending == 1 and closed.all_invocations_closed
    assert closed.accounting.unavailable_request_charges == 1


@pytest.mark.parametrize("admitted", [False, True])
def test_permanent_metadata_rejection_pauses_admissions_after_natural_child_close(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, admitted: bool
) -> None:
    config, plan = configuration(tmp_path, monkeypatch)
    responses: list[str | Exception | httpx.Response] = []
    if admitted:
        responses.append("3.25")
    responses.append(httpx.Response(401, text="PRIVATE SERVER MESSAGE"))
    key_responses(monkeypatch, responses)
    spawned: list[Process] = []

    def finish() -> int:
        completed(plan, config.output / "attempts")
        return 0

    def spawn(*_: object, **__: object) -> Process:
        assert admitted
        child = Process(finish)
        spawned.append(child)
        return child

    def forbidden(*_: object) -> None:
        raise AssertionError("metadata rejection must drain existing paid work naturally")

    monkeypatch.setattr("scripts.domain_run.subprocess.Popen", spawn)
    monkeypatch.setattr("scripts.domain_run.os.killpg", forbidden)
    closed = domain_run.run_controller(config)
    assert closed.stop == "key_metadata_rejected" and closed.all_invocations_closed
    assert len(spawned) == int(admitted) and closed.recorded == int(admitted)
    snapshots = (config.output / "spend-snapshots.jsonl").read_text()
    assert '"http_status":401' in snapshots and "PRIVATE" not in snapshots


def test_stale_counter_blocks_next_batch_until_fresh_high_water_reading(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config, plan = configuration(tmp_path, monkeypatch, repetitions=2)
    config = config.model_copy(update={"batch_size": 1, "poll_seconds": 1})
    key_responses(monkeypatch, ["3.25", "3.40", "3.30", "3.45", "3.46"])
    clock = [0.0]
    waits = []

    def sleep(seconds: float) -> None:
        assert 0 < seconds <= 1
        waits.append(seconds)
        clock[0] += seconds

    monkeypatch.setattr("scripts.domain_run.time.monotonic", lambda: clock[0])
    monkeypatch.setattr("scripts.domain_run.time.sleep", sleep)
    children: list[Process] = []

    def spawn(*_: object, **__: object) -> Process:
        index = len(children)
        if index == 1:
            assert clock[0] >= 2, "next paid batch must await metadata recovery"

        def finish() -> int:
            completed(plan, config.output / "attempts", index)
            return 0

        child = Process(finish)
        children.append(child)
        return child

    monkeypatch.setattr("scripts.domain_run.subprocess.Popen", spawn)
    closed = domain_run.run_controller(config)
    assert closed.stop is None and closed.recorded == 2 and len(children) == 2
    assert waits and closed.key_spend_delta_last_observation_usd == Decimal("0.21")


@pytest.mark.parametrize("http_date", [False, True])
def test_metadata_retry_after_is_honored_above_exponential_cap(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, http_date: bool
) -> None:
    config, _ = configuration(tmp_path, monkeypatch)
    hint = (
        format_datetime(datetime.now(UTC) + timedelta(seconds=120), usegmt=True)
        if http_date
        else "120"
    )
    key_responses(monkeypatch, [httpx.Response(429, headers={"retry-after": hint}), "3.30"])
    clock = [0.0]
    monkeypatch.setattr("scripts.domain_run.time.monotonic", lambda: clock[0])
    with httpx.Client() as client:
        monitor = domain_run.KeyMonitor(Decimal("3.25"), client, "PRIVATE", config.output)
        assert monitor.observe() is None
        clock[0] = 61
        assert monitor.observe() is None, "provider Retry-After is not capped to 60 seconds"
        clock[0] = 121
        assert monitor.observe() == Decimal("0.05")


def test_user_cancel_still_interrupts_owned_child_while_metadata_waits(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config, _ = configuration(tmp_path, monkeypatch)
    key_responses(monkeypatch, ["3.25", httpx.Response(429, headers={"retry-after": "120"})])

    def cancel() -> int:
        raise KeyboardInterrupt

    child = Process(cancel)
    signals = []
    monkeypatch.setattr("scripts.domain_run.subprocess.Popen", lambda *_, **__: child)

    def interrupt(pid: int, sig: int) -> None:
        signals.append((pid, sig))
        child.returncode = 130

    monkeypatch.setattr("scripts.domain_run.os.killpg", interrupt)
    closed = domain_run.run_controller(config)
    assert closed.stop == "user_interrupted" and closed.all_invocations_closed
    assert signals == [(child.pid, signal.SIGINT)]
