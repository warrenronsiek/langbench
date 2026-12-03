# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint run_controller
# @boundary OpenRouter metadata/provider traces and Docker JSON are decoded into typed receipts.
"""Monitor a frozen recovering cohort without replaying recorded or interrupted work."""

import argparse
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from collections import Counter
from datetime import UTC, datetime
from decimal import Decimal
from email.utils import parsedate_to_datetime
from math import isfinite
from pathlib import Path
from typing import Literal

import httpx
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError

from langbench.catalog.models import Record
from langbench.catalog.store import Catalog
from langbench.cli import pending_attempts
from langbench.experiments.continuation import (
    ContinuationManifest,
    load_continuation,
    pending_continuation,
    retained_results,
)
from langbench.experiments.plan import Plan, validate_plan
from langbench.experiments.results import read_results

PauseReason = Literal[
    "spend_threshold",
    "key_usage_unavailable",
    "key_metadata_rejected",
    "usage_counter_decreased",
    "runtime_unavailable",
    "partial_attempt_requires_inspection",
    "cli_failed",
    "no_progress",
    "release_unverified",
    "user_interrupted",
]


class ControllerConfig(Record):
    plan: Path
    output: Path
    catalog: Path
    baseline: Path
    runtime: Path
    continuation: Path | None = None
    spend_limit_usd: Decimal = Field(default=Decimal("10"), gt=0, allow_inf_nan=False)
    poll_seconds: float = Field(default=10, gt=0, le=15, allow_inf_nan=False)
    batch_size: int = Field(default=32, ge=1, le=32)
    existing: Literal["reject", "resume"] = "reject"
    key_env: str = "OPENROUTER_API_KEY"


class RuntimeLease(Record):
    image: str
    lease_name: str
    lease_id: str


class Baseline(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    key_usage_usd: Decimal = Field(ge=0, allow_inf_nan=False)


class Release(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    passed: Literal[True]
    driver_sha256: str
    plan_sha256: str
    plan_mtime_ns: int
    baseline_sha256: str
    continuation_manifest_sha256: str | None = None


class KeyData(BaseModel):
    model_config = ConfigDict(extra="ignore")
    usage: Decimal = Field(ge=0, allow_inf_nan=False)


class KeyResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    data: KeyData


class KeySnapshot(Record):
    checked_at: str
    state: Literal["observed", "unavailable", "counter_decreased", "blocked"]
    key_usage_usd: Decimal | None = None
    delta_usd: Decimal | None = None
    high_water_usd: Decimal | None = None
    http_status: int | None = None
    retry_delay_seconds: float | None = None
    error_type: str | None = None


class CostUsage(BaseModel):
    model_config = ConfigDict(extra="ignore")
    cost: Decimal | None = Field(default=None, ge=0, allow_inf_nan=False)


class CostResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    usage: CostUsage | None = None


class CostEvent(BaseModel):
    model_config = ConfigDict(extra="ignore")
    request: dict[str, object] | None = None
    response: CostResponse | None = None


class Accounting(Record):
    reported_usd_subtotal: Decimal
    request_count_lower_bound: int
    unavailable_request_charges: int
    unreadable_trace_files: tuple[str, ...]
    complete_reported_cost_total: Decimal | None


class Started(Record):
    started_at: str
    session_id: int
    settings: ControllerConfig
    source_sha256: str
    plan_sha256: str
    plan_mtime_ns: int
    baseline_sha256: str
    original_key_usage_usd: Decimal
    continuation_manifest_sha256: str | None = None
    retained_observations: int = 0


class InvocationStarted(Record):
    started_at: str
    invocation: int
    process_group: int
    command: tuple[str, ...]


class Progress(Record):
    checked_at: str
    invocation: int
    exit_code: int | None
    recorded: int
    pending: int
    outcomes: dict[str, int]
    partial_attempts: tuple[str, ...]
    key_spend_delta_usd: Decimal | None
    accounting: Accounting


class Closure(Record):
    finished_at: str
    session_id: int
    scheduled: int
    recorded: int
    pending: int
    stop: PauseReason | None
    all_invocations_closed: bool
    partial_attempts: tuple[str, ...]
    invocations: int
    key_spend_delta_last_observation_usd: Decimal | None
    accounting: Accounting
    source_sha256: str
    plan_sha256: str
    plan_mtime_ns: int
    baseline_sha256: str
    continuation_manifest_sha256: str | None = None
    retained_observations: int = 0
    new_observations: int = 0
    recorded_attempt_retries: Literal[0] = 0


class ControllerPaused(RuntimeError):
    def __init__(self, reason: PauseReason) -> None:
        super().__init__(reason)
        self.reason = reason


def stamp() -> str:
    return datetime.now(UTC).isoformat()


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reported_accounting(attempts: Path, *, retained_attempts: tuple[Path, ...] = ()) -> Accounting:
    """Retain charge-bearing failed/retried/pending requests and explicit unknowns."""
    total, calls, unavailable = Decimal(0), 0, 0
    unreadable: list[str] = []
    adapter = TypeAdapter(list[CostEvent])
    sources = {path: str(path.relative_to(attempts)) for path in attempts.glob("*/provider.json")}
    retained_paths = tuple(directory.resolve() / "provider.json" for directory in retained_attempts)
    current_paths = {source.resolve() for source in sources}
    if len(set(retained_paths)) != len(retained_paths) or current_paths.intersection(
        retained_paths
    ):
        raise ValueError("A retained accounting source was supplied more than once")
    for path in retained_paths:
        if path.is_file():
            sources[path] = str(path)
        else:
            unreadable.append(str(path))
    for directory in sorted(attempts.iterdir()) if attempts.exists() else []:
        if (
            directory.is_dir()
            and any(
                (directory / name).exists()
                for name in ["result.json", "pending-state.json", "prompt.txt"]
            )
            and not (directory / "provider.json").is_file()
        ):
            unreadable.append(str((directory / "provider.json").relative_to(attempts)))
    for path, label in sorted(sources.items()):
        try:
            events = adapter.validate_python(json.loads(path.read_text(), parse_float=Decimal))
        except (ValueError, OSError, ValidationError):
            unreadable.append(label)
            continue
        for event in events:
            if event.request is None:
                continue
            calls += 1
            cost = event.response.usage.cost if event.response and event.response.usage else None
            if cost is None:
                unavailable += 1
            else:
                total += cost
    return Accounting(
        reported_usd_subtotal=total,
        request_count_lower_bound=calls,
        unavailable_request_charges=unavailable,
        unreadable_trace_files=tuple(unreadable),
        complete_reported_cost_total=total if not unavailable and not unreadable else None,
    )


def continuation_accounting(attempts: Path, manifest: ContinuationManifest | None) -> Accounting:
    """Carry an unstarted checkpoint's paid prefix until its cumulative child trace exists."""
    if manifest is None:
        return reported_accounting(attempts)
    parent_ids = [slot.parent_attempt_id for slot in manifest.retained]
    parent_ids.extend(
        slot.parent_attempt_id
        for slot in manifest.restorations
        if not (attempts / slot.child_attempt_id / "provider.json").is_file()
    )
    return reported_accounting(
        attempts,
        retained_attempts=tuple(manifest.parent_directory / "attempts" / key for key in parent_ids),
    )


class KeyMonitor:
    """Read only the numeric key counter; never persist credentials or raw metadata."""

    def __init__(self, baseline: Decimal, client: httpx.Client, key: str, output: Path) -> None:
        self.baseline = baseline
        self.last = baseline
        self.delta: Decimal | None = None
        self.client, self.key, self.output = client, key, output
        self.retry_at = 0.0
        self.failures = 0
        self.permanent_status: int | None = None
        saved = output / "spend-snapshots.jsonl"
        if saved.exists():
            try:
                for line in saved.read_text().splitlines():
                    observed = KeySnapshot.model_validate_json(line)
                    if observed.state == "observed":
                        if observed.key_usage_usd is None:
                            raise ValueError("Observed counter missing")
                        self.last = max(self.last, observed.key_usage_usd)
                        self.delta = self.last - self.baseline
            except (OSError, ValueError):
                raise ControllerPaused("key_usage_unavailable") from None

    def observe(self) -> Decimal | None:
        if self.permanent_status is not None or time.monotonic() < self.retry_at:
            return None
        try:
            response = self.client.get(
                "https://openrouter.ai/api/v1/key",
                headers={"Authorization": "Bearer " + self.key},
                timeout=10,
            )
            response.raise_for_status()
            value = KeyResponse.model_validate(response.json(parse_float=Decimal)).data.usage
        except httpx.HTTPStatusError as failure:
            status = failure.response.status_code
            if status in (408, 425, 429) or 500 <= status < 600:
                self._defer(
                    "unavailable",
                    error_type=type(failure).__name__,
                    status=status,
                    retry_after=self._retry_after(failure.response),
                )
            else:
                self.permanent_status = status
                self._append(
                    KeySnapshot(
                        checked_at=stamp(),
                        state="blocked",
                        http_status=status,
                        delta_usd=self.delta,
                        high_water_usd=self.last,
                        error_type=type(failure).__name__,
                    )
                )
            return None
        except (httpx.HTTPError, ValidationError, ValueError) as failure:
            self._defer("unavailable", error_type=type(failure).__name__)
            return None
        if value < self.last:
            self._defer("counter_decreased", value=value)
            return None
        self.last, self.delta = value, value - self.baseline
        self.failures, self.retry_at = 0, 0.0
        self._append(
            KeySnapshot(
                checked_at=stamp(),
                state="observed",
                key_usage_usd=value,
                delta_usd=self.delta,
                high_water_usd=self.last,
            )
        )
        return self.delta

    @property
    def until_retry(self) -> float:
        return max(0.001, self.retry_at - time.monotonic())

    def _retry_after(self, response: httpx.Response) -> float:
        hint = response.headers.get("retry-after")
        if hint is None:
            return 0.0
        try:
            seconds = float(hint)
            return max(0.0, seconds) if isfinite(seconds) else 0.0
        except ValueError:
            try:
                target = parsedate_to_datetime(hint)
                if target.tzinfo is None:
                    target = target.replace(tzinfo=UTC)
                return max(0.0, (target - datetime.now(UTC)).total_seconds())
            except (TypeError, ValueError, OverflowError):
                return 0.0

    def _defer(
        self,
        state: Literal["unavailable", "counter_decreased"],
        *,
        error_type: str | None = None,
        status: int | None = None,
        value: Decimal | None = None,
        retry_after: float = 0,
    ) -> None:
        self.failures += 1
        delay = max(min(60.0, 2.0 ** min(self.failures, 6)), retry_after)
        self.retry_at = time.monotonic() + delay
        self._append(
            KeySnapshot(
                checked_at=stamp(),
                state=state,
                key_usage_usd=value,
                delta_usd=self.delta,
                high_water_usd=self.last,
                http_status=status,
                retry_delay_seconds=delay,
                error_type=error_type,
            )
        )

    def _append(self, receipt: KeySnapshot) -> None:
        with (self.output / "spend-snapshots.jsonl").open("a") as stream:
            stream.write(receipt.model_dump_json() + "\n")


class DockerState(BaseModel):
    model_config = ConfigDict(extra="ignore")
    Running: bool


class DockerConfig(BaseModel):
    model_config = ConfigDict(extra="ignore")
    Labels: dict[str, str]


class DockerLease(BaseModel):
    model_config = ConfigDict(extra="ignore")
    Id: str
    Image: str
    State: DockerState
    Config: DockerConfig


class RuntimeSnapshot(Record):
    checked_at: str
    image: str
    lease_id: str
    passed: bool
    error_type: str | None = None


def check_runtime(runtime: RuntimeLease, output: Path) -> None:
    passed, error_type = False, None
    try:
        image = subprocess.run(
            ["docker", "image", "inspect", "--format", "{{.Id}}", runtime.image],
            capture_output=True,
            text=True,
            timeout=15,
            check=True,
        )
        lease = subprocess.run(
            ["docker", "container", "inspect", runtime.lease_name],
            capture_output=True,
            text=True,
            timeout=15,
            check=True,
        )
        records = TypeAdapter(list[DockerLease]).validate_json(lease.stdout)
        passed = (
            image.stdout.strip() == runtime.image
            and len(records) == 1
            and records[0].Id == runtime.lease_id
            and records[0].Image == runtime.image
            and records[0].State.Running
            and records[0].Config.Labels.get("owner") == "langbench"
            and records[0].Config.Labels.get("purpose") == "active-evaluation-runtime"
        )
    except (OSError, subprocess.SubprocessError, ValidationError) as failure:
        error_type = type(failure).__name__
    with (output / "runtime-guards.jsonl").open("a") as stream:
        stream.write(
            RuntimeSnapshot(
                checked_at=stamp(),
                image=runtime.image,
                lease_id=runtime.lease_id,
                passed=passed,
                error_type=error_type,
            ).model_dump_json()
            + "\n"
        )
    if not passed:
        raise ControllerPaused("runtime_unavailable")


def verify_release(config: ControllerConfig, release: Release) -> None:
    if (
        sha(Path(__file__)) != release.driver_sha256
        or sha(config.plan) != release.plan_sha256
        or config.plan.stat().st_mtime_ns != release.plan_mtime_ns
        or sha(config.baseline) != release.baseline_sha256
        or (sha(config.continuation) if config.continuation is not None else None)
        != release.continuation_manifest_sha256
    ):
        raise ControllerPaused("release_unverified")


def partial_attempts(plan: Plan, attempts: Path) -> tuple[str, ...]:
    expected = {a.id for a in plan.attempts}
    unknown = (
        [
            p.name
            for p in attempts.iterdir()
            if p.is_dir() and p.name not in expected | {"_definition"}
        ]
        if attempts.exists()
        else []
    )
    if unknown:
        raise ValueError("Unexpected attempt directories require inspection")
    return tuple(
        sorted(
            a.id
            for a in plan.attempts
            if (attempts / a.id).exists() and not (attempts / a.id / "result.json").is_file()
        )
    )


def interrupt_child(child: subprocess.Popen[str]) -> bool:
    """Signal only our new process group, then wait for a durable CLI pause."""
    if child.poll() is None:
        try:
            os.killpg(child.pid, signal.SIGINT)
        except ProcessLookupError:
            pass
    try:
        child.wait(timeout=60)
    except subprocess.TimeoutExpired:
        return False
    return child.poll() is not None


def run_controller(config: ControllerConfig) -> Closure:
    """Run unattempted frozen slots; spending and partial work always stop admission."""
    config = config.model_copy(
        update={
            name: getattr(config, name).resolve()
            for name in ["plan", "output", "catalog", "baseline", "runtime"]
        }
    )
    if config.continuation is not None:
        config = config.model_copy(update={"continuation": config.continuation.resolve()})
    plan = Plan.model_validate_json(config.plan.read_text())
    catalog = Catalog(config.catalog)
    validate_plan(plan, catalog)
    manifest = (
        load_continuation(config.continuation, plan, catalog)
        if config.continuation is not None
        else None
    )
    retained = retained_results(manifest) if manifest is not None else ()
    runtime = RuntimeLease.model_validate_json(config.runtime.read_text())
    baseline = Baseline.model_validate_json(config.baseline.read_text())
    release = Release.model_validate_json(
        (config.output / "preregistration-verification.json").read_text()
    )
    if runtime.image != plan.image:
        raise ValueError("Runtime differs from frozen image")
    if any(
        model.recovery is None or model.key_env != config.key_env or model.openrouter is None
        for model in plan.config.models.values()
    ):
        raise ValueError("Controller requires one monitored OpenRouter key and explicit recovery")
    starts = sorted(config.output.glob("session-*-start.json"))
    if starts and config.existing == "reject":
        raise ValueError("Explicit --existing resume required for an existing controller session")
    for start in starts:
        previous_closure = Path(str(start).replace("-start.json", "-closed.json"))
        if (
            not previous_closure.exists()
            or not Closure.model_validate_json(previous_closure.read_text()).all_invocations_closed
        ):
            raise ValueError(
                "A previous invocation is not proven closed; inspect it before resuming"
            )
    if config.existing == "reject" and any(
        (config.output / "attempts" / a.id).exists() for a in plan.attempts
    ):
        raise ValueError("Existing outcomes require explicit --existing resume")
    config.output.mkdir(parents=True, exist_ok=True)
    session = len(starts) + 1
    started = Started(
        started_at=stamp(),
        session_id=session,
        settings=config,
        source_sha256=sha(Path(__file__)),
        plan_sha256=sha(config.plan),
        plan_mtime_ns=config.plan.stat().st_mtime_ns,
        baseline_sha256=sha(config.baseline),
        original_key_usage_usd=baseline.key_usage_usd,
        continuation_manifest_sha256=sha(config.continuation) if config.continuation else None,
        retained_observations=len(retained),
    )
    with (config.output / f"session-{session:03d}-start.json").open("x") as stream:
        stream.write(started.model_dump_json(indent=2) + "\n")
    attempts = config.output / "attempts"
    invocation = len(list(config.output.glob("invocation-*-start.json")))
    child: subprocess.Popen[str] | None = None
    all_closed = True
    stop: PauseReason | None = None
    monitor: KeyMonitor | None = None
    try:
        verify_release(config, release)
        with httpx.Client() as client:
            while True:
                records = (*retained, *read_results(plan, attempts))
                partial = partial_attempts(plan, attempts)
                if partial:
                    raise ControllerPaused("partial_attempt_requires_inspection")
                remaining = (
                    pending_continuation(manifest, plan, attempts, "resume")
                    if manifest is not None
                    else pending_attempts(plan, attempts, "resume")
                )
                if not remaining:
                    break
                if monitor is None:
                    key = os.environ.get(config.key_env)
                    if not key:
                        raise ControllerPaused("key_usage_unavailable")
                    monitor = KeyMonitor(baseline.key_usage_usd, client, key, config.output)
                current_spend = monitor.observe()
                if current_spend is None:
                    if monitor.permanent_status is not None:
                        raise ControllerPaused("key_metadata_rejected")
                    time.sleep(min(config.poll_seconds, monitor.until_retry))
                    continue
                if current_spend >= config.spend_limit_usd:
                    raise ControllerPaused("spend_threshold")
                verify_release(config, release)
                check_runtime(runtime, config.output)
                invocation += 1
                command = [
                    sys.executable,
                    "-m",
                    "langbench.cli",
                    "--tasks",
                    str(config.catalog),
                    "run",
                    str(config.plan),
                    "--output",
                    str(attempts),
                    "--existing",
                    "resume",
                    "--limit",
                    str(config.batch_size),
                ]
                if config.continuation is not None:
                    command.extend(["--continuation", str(config.continuation)])
                with (config.output / f"invocation-{invocation:03d}.log").open("x") as log:
                    child = subprocess.Popen(
                        command,
                        stdout=log,
                        stderr=subprocess.STDOUT,
                        text=True,
                        start_new_session=True,
                    )
                    all_closed = False
                    with (config.output / f"invocation-{invocation:03d}-start.json").open(
                        "x"
                    ) as stream:
                        stream.write(
                            InvocationStarted(
                                started_at=stamp(),
                                invocation=invocation,
                                process_group=child.pid,
                                command=tuple(command),
                            ).model_dump_json(indent=2)
                            + "\n"
                        )
                    while child.poll() is None:
                        checked = time.monotonic()
                        current_spend = monitor.observe()
                        if current_spend is not None and current_spend >= config.spend_limit_usd:
                            raise ControllerPaused("spend_threshold")
                        try:
                            child.wait(
                                timeout=max(
                                    0.001, config.poll_seconds - (time.monotonic() - checked)
                                )
                            )
                        except subprocess.TimeoutExpired:
                            pass
                    all_closed = True
                after = (*retained, *read_results(plan, attempts))
                partial = partial_attempts(plan, attempts)
                progress = Progress(
                    checked_at=stamp(),
                    invocation=invocation,
                    exit_code=child.returncode,
                    recorded=len(after),
                    pending=len(plan.attempts) - len(after),
                    outcomes=dict(Counter(r.status for r in after)),
                    partial_attempts=partial,
                    key_spend_delta_usd=monitor.delta,
                    accounting=continuation_accounting(attempts, manifest),
                )
                (config.output / f"invocation-{invocation:03d}.json").write_text(
                    progress.model_dump_json(indent=2) + "\n"
                )
                (config.output / "progress.json").write_text(
                    progress.model_dump_json(indent=2) + "\n"
                )
                if partial:
                    raise ControllerPaused("partial_attempt_requires_inspection")
                if child.returncode != 0:
                    raise ControllerPaused("cli_failed")
                if len(after) <= len(records):
                    raise ControllerPaused("no_progress")
                child = None
                if monitor.permanent_status is not None:
                    raise ControllerPaused("key_metadata_rejected")
    except ControllerPaused as failure:
        stop = failure.reason
    except KeyboardInterrupt:
        stop = "user_interrupted"
    finally:
        if child is not None:
            all_closed = child.poll() is not None or interrupt_child(child)
        new_results = read_results(plan, attempts)
        recorded = len(retained) + len(new_results)
        closed = Closure(
            finished_at=stamp(),
            session_id=session,
            scheduled=len(plan.attempts),
            recorded=recorded,
            pending=len(plan.attempts) - recorded,
            stop=stop,
            all_invocations_closed=all_closed,
            partial_attempts=partial_attempts(plan, attempts),
            invocations=invocation,
            key_spend_delta_last_observation_usd=monitor.delta if monitor else None,
            accounting=continuation_accounting(attempts, manifest),
            source_sha256=started.source_sha256,
            plan_sha256=started.plan_sha256,
            plan_mtime_ns=started.plan_mtime_ns,
            baseline_sha256=started.baseline_sha256,
            continuation_manifest_sha256=started.continuation_manifest_sha256,
            retained_observations=len(retained),
            new_observations=len(new_results),
        )
        with (config.output / f"session-{session:03d}-closed.json").open("x") as stream:
            stream.write(closed.model_dump_json(indent=2) + "\n")
        (config.output / "DRIVER-CLOSED.json").write_text(closed.model_dump_json(indent=2) + "\n")
    return closed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["plan", "output", "catalog", "baseline", "runtime"]:
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--spend-limit-usd", type=Decimal, default=Decimal("10"))
    parser.add_argument("--poll-seconds", type=float, default=10)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--existing", choices=["reject", "resume"], default="reject")
    parser.add_argument("--key-env", default="OPENROUTER_API_KEY")
    parser.add_argument("--continuation", type=Path)
    closed = run_controller(ControllerConfig.model_validate(vars(parser.parse_args())))
    print(closed.model_dump_json(indent=2), flush=True)
    raise SystemExit(0 if closed.stop is None and closed.pending == 0 else 2)


if __name__ == "__main__":
    main()
