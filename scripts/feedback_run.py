# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint run_study
# @boundary Study/release JSON and local custody receipts are typed before admission.
"""Run three released feedback arms through one pool and one key spending guard."""

import argparse
import hashlib
import os
import signal
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from decimal import Decimal
from itertools import zip_longest
from pathlib import Path
from threading import Event
from typing import Annotated, Literal
from zipfile import ZipFile

import httpx
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator

from langbench.catalog.models import Language, Record
from langbench.catalog.store import Catalog
from langbench.cli import _archive_result, _save_new, pending_attempts
from langbench.experiments.batch import BatchControl, BoundAttempt, run_bound_batch
from langbench.experiments.plan import Plan, validate_plan
from langbench.experiments.results import read_results
from langbench.experiments.runner import AttemptResult
from langbench.history.nexus import PlanRegistration
from langbench.providers.recovery import ProviderBlocked
from scripts import domain_run
from scripts.domain_run import (
    Accounting,
    Baseline,
    ControllerPaused,
    KeyMonitor,
    PauseReason,
    RuntimeLease,
    check_runtime,
    partial_attempts,
    reported_accounting,
    sha,
    stamp,
)

ArmLabel = Literal["legacy-raw", "java-raw", "java-checked"]
Existing = Literal["reject", "resume"]
StopReason = (
    PauseReason
    | Literal[
        "provider_blocked",
        "provider_error",
        "infrastructure_error",
        "archive_pending",
        "controller_error",
    ]
)
Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
ARM_COUNTS: dict[ArmLabel, int] = {"legacy-raw": 1920, "java-raw": 480, "java-checked": 480}
INTERLEAVE: tuple[ArmLabel, ...] = (
    "legacy-raw",
    "java-raw",
    "legacy-raw",
    "legacy-raw",
    "java-checked",
    "legacy-raw",
)
KEY_ENV = "OPENROUTER_API_KEY"
POLL_SECONDS = 10.0


class Arm(Record):
    label: ArmLabel
    plan: Path
    catalog: Path
    runtime: Path
    output: Path


class Study(Record):
    arms: tuple[Arm, ...]
    baseline: Path
    spend_limit_usd: Decimal
    parallelism: Literal[8]

    @model_validator(mode="after")
    def validate_study(self) -> "Study":
        if (
            len(self.arms) != len(ARM_COUNTS)
            or {arm.label for arm in self.arms} != ARM_COUNTS.keys()
        ):
            raise ValueError("Exactly one of each feedback arm is required")
        paths = [self.baseline]
        for arm in self.arms:
            paths.extend((arm.plan, arm.catalog, arm.runtime, arm.output))
        if any(not path.is_absolute() for path in paths):
            raise ValueError("Study paths must be absolute")
        outputs = {arm.output.resolve() for arm in self.arms}
        if len(outputs) != len(self.arms) or len({p.parent for p in outputs}) != 1:
            raise ValueError("Arm output roots must be distinct siblings in one study directory")
        if self.spend_limit_usd != Decimal(10):
            raise ValueError("The feedback study has one original $10 spending limit")
        return self


class ArmRelease(Record):
    plan_sha256: Digest
    plan_mtime_ns: int
    runtime_sha256: Digest
    definition_sha256: Digest
    run_id: str


class Release(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    passed: Literal[True]
    study_sha256: Digest
    driver_sha256: Digest
    monitor_sha256: Digest
    baseline_sha256: Digest
    arms: dict[ArmLabel, ArmRelease]


class SpendAmendment(Record):
    study_sha256: Digest
    release_sha256: Digest
    baseline_sha256: Digest
    original_driver_source: Path
    controller_sha256: Digest
    previous_spend_limit_usd: Decimal
    spend_limit_usd: Decimal
    authorized_at: AwareDatetime
    prior_session_starts: tuple[Digest, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_amendment(self) -> "SpendAmendment":
        if not self.original_driver_source.is_absolute():
            raise ValueError("Archived original controller path must be absolute")
        if self.previous_spend_limit_usd != Decimal(10) or self.spend_limit_usd != Decimal(50):
            raise ValueError("Expected the authorized $10 to $50 spending amendment")
        return self


@dataclass(frozen=True)
class LoadedArm:
    spec: Arm
    plan: Plan
    catalog: Catalog
    runtime: RuntimeLease
    released: ArmRelease

    @property
    def attempts(self) -> Path:
        return self.spec.output / "attempts"


class SessionIdentity(Record):
    session_id: int
    study_sha256: Digest
    release_sha256: Digest
    driver_sha256: Digest
    baseline_sha256: Digest
    amendment_sha256: Digest | None = Field(default=None, exclude_if=lambda value: value is None)
    effective_spend_limit_usd: Decimal | None = Field(
        default=None, exclude_if=lambda value: value is None
    )


class Started(SessionIdentity):
    started_at: str
    admission_order_sha256: Digest
    selected_attempts: int


class ArmProgress(Record):
    plan_sha256: Digest
    scheduled: int
    recorded: int
    pending: int
    nexus_recorded: int
    partial_attempts: tuple[str, ...]
    accounting: Accounting


class Closure(SessionIdentity):
    finished_at: str
    scheduled: int
    recorded: int
    pending: int
    all_invocations_closed: Literal[True] = True
    stop: StopReason | None
    partial_attempts: tuple[str, ...]
    key_spend_delta_last_observation_usd: Decimal | None
    arms: dict[ArmLabel, ArmProgress]


def load_spend_amendment(
    path: Path, study_path: Path, release_path: Path
) -> tuple[SpendAmendment, str]:
    """Verify the append-only spending authorization without opening a provider session."""
    contents = path.read_bytes()
    amendment = SpendAmendment.model_validate_json(contents)
    release = Release.model_validate_json(release_path.read_bytes())
    if (
        amendment.study_sha256 != sha(study_path)
        or amendment.study_sha256 != release.study_sha256
        or amendment.release_sha256 != sha(release_path)
        or amendment.baseline_sha256 != release.baseline_sha256
        or amendment.controller_sha256 != sha(Path(__file__))
        or sha(amendment.original_driver_source) != release.driver_sha256
    ):
        raise ValueError("Spending amendment differs from original release or current controller")
    return amendment, hashlib.sha256(contents).hexdigest()


def load_released_arms(
    study_path: Path, release_path: Path, original_driver_source: Path | None = None
) -> tuple[Study, Release, dict[ArmLabel, LoadedArm]]:
    study = Study.model_validate_json(study_path.read_bytes())
    release = Release.model_validate_json(release_path.read_bytes())
    if (
        release.study_sha256 != sha(study_path)
        or release.driver_sha256 != sha(original_driver_source or Path(__file__))
        or release.monitor_sha256 != sha(Path(domain_run.__file__))
        or release.baseline_sha256 != sha(study.baseline)
        or release.arms.keys() != ARM_COUNTS.keys()
    ):
        raise ValueError("Study, controller, monitor or baseline differs from released bytes")
    arms: dict[ArmLabel, LoadedArm] = {}
    for spec in study.arms:
        binding = release.arms[spec.label]
        definition_path = spec.output / "definition/nexus-plan.json"
        if (
            binding.plan_sha256 != sha(spec.plan)
            or binding.plan_mtime_ns != spec.plan.stat().st_mtime_ns
            or binding.runtime_sha256 != sha(spec.runtime)
            or binding.definition_sha256 != sha(definition_path)
        ):
            raise ValueError(f"Released arm evidence differs: {spec.label}")
        plan = Plan.model_validate_json(spec.plan.read_bytes())
        definition = PlanRegistration.model_validate_json(definition_path.read_bytes())
        evidence = definition_path.with_name(definition.evidence)
        if (
            definition.run_id != binding.run_id
            or sha(evidence) != definition.digest
            or evidence.stat().st_size != definition.byte_size
        ):
            raise ValueError(f"Arm definition archive differs: {spec.label}")
        with ZipFile(evidence) as archive:
            if Plan.model_validate_json(archive.read("plan.json")) != plan:
                raise ValueError(f"Registered definition has a different plan: {spec.label}")
        catalog = Catalog(spec.catalog)
        validate_plan(plan, catalog)
        runtime = RuntimeLease.model_validate_json(spec.runtime.read_bytes())
        config = plan.config
        expected_completion = "compile-gated" if spec.label == "java-checked" else "model-stop"
        languages = {catalog.variant(a.variant).language for a in plan.attempts}
        expected_languages = set(Language) if spec.label == "legacy-raw" else {"java"}
        if (
            len(plan.attempts) != ARM_COUNTS[spec.label]
            or config.parallelism != study.parallelism
            or config.interaction != "workspace-edit"
            or config.completion != expected_completion
            or runtime.image != plan.image
            or languages != expected_languages
        ):
            raise ValueError(f"Unexpected frozen population, interaction or runtime: {spec.label}")
        arms[spec.label] = LoadedArm(spec, plan, catalog, runtime, binding)
    legacy, raw, checked = (arms[label] for label in ARM_COUNTS)
    configs = [arm.plan.config for arm in (legacy, raw, checked)]
    if (
        any(c.models != configs[0].models or c.budget != configs[0].budget for c in configs)
        or any(
            model.key_env != KEY_ENV or model.recovery is None or model.openrouter is None
            for model in configs[0].models.values()
        )
        or raw.plan.catalog_digest != checked.plan.catalog_digest
        or raw.runtime != checked.runtime
        or legacy.runtime.image == raw.runtime.image
        or {(a.variant, a.model, a.repetition) for a in raw.plan.attempts}
        != {(a.variant, a.model, a.repetition) for a in checked.plan.attempts}
        or len({a.id for arm in arms.values() for a in arm.plan.attempts})
        != sum(ARM_COUNTS.values())
        or len({arm.released.run_id for arm in arms.values()}) != len(arms)
    ):
        raise ValueError(
            "Feedback arms must share matched model settings and distinct attempt identities"
        )
    return study, release, arms


def interleaved_jobs(
    arms: dict[ArmLabel, LoadedArm], existing: Existing
) -> tuple[BoundAttempt, ...]:
    pending: set[str] = set()
    for arm in arms.values():
        if partial_attempts(arm.plan, arm.attempts):
            raise ValueError(f"Incomplete attempt requires inspection: {arm.spec.label}")
        pending.update(a.id for a in pending_attempts(arm.plan, arm.attempts, existing))
    streams = {
        label: iter(
            tuple(
                BoundAttempt(arm.plan, a, arm.catalog, arm.attempts / a.id)
                for a in arm.plan.attempts
            )
        )
        for label, arm in arms.items()
    }
    return tuple(
        job
        for wave in zip_longest(*(streams[label] for label in INTERLEAVE))
        for job in wave
        if job is not None and job.attempt.id in pending
    )


def watch_spending(
    monitor: KeyMonitor, control: BatchControl, limit: Decimal, done: Event, interrupted: Event
) -> StopReason | None:
    """Poll independently of workers and publication; only a fresh reading opens admission."""
    try:
        while not done.is_set():
            if interrupted.is_set():
                control.cancel()
                return "user_interrupted"
            started = time.monotonic()
            observed = monitor.observe()
            if interrupted.is_set():
                control.cancel()
                return "user_interrupted"
            if observed is not None and observed >= limit:
                control.cancel()
                return "spend_threshold"
            if monitor.permanent_status is not None:
                control.drain()
                return "key_metadata_rejected"
            if observed is None:
                control.pause_admissions()
            else:
                control.open_admissions()
            poll_remaining = max(0.001, POLL_SECONDS - (time.monotonic() - started))
            delay = min(poll_remaining, monitor.until_retry) if observed is None else poll_remaining
            deadline = time.monotonic() + delay
            while not done.is_set() and not interrupted.is_set():
                left = deadline - time.monotonic()
                if left <= 0:
                    break
                done.wait(min(left, 0.25))
    except BaseException:
        control.cancel()
        raise
    return None


def arm_progress(arm: LoadedArm) -> ArmProgress:
    results = read_results(arm.plan, arm.attempts)
    return ArmProgress(
        plan_sha256=arm.released.plan_sha256,
        scheduled=len(arm.plan.attempts),
        recorded=len(results),
        pending=len(arm.plan.attempts) - len(results),
        nexus_recorded=sum(
            (arm.attempts / r.attempt.id / "nexus-record.json").is_file() for r in results
        ),
        partial_attempts=partial_attempts(arm.plan, arm.attempts),
        accounting=reported_accounting(arm.attempts),
    )


def run_study(
    study_path: Path,
    release_path: Path,
    output: Path,
    existing: Existing,
    interrupted: Event,
    spend_amendment: Path | None = None,
) -> Closure:
    amendment = None
    amendment_sha = None
    if spend_amendment is not None:
        if existing != "resume":
            raise ValueError("A spending amendment requires --existing resume")
        amendment, amendment_sha = load_spend_amendment(spend_amendment, study_path, release_path)
    study, release, arms = load_released_arms(
        study_path,
        release_path,
        amendment.original_driver_source if amendment is not None else None,
    )
    output = output.resolve()
    if output != study_path.resolve().parent or output != study.arms[0].output.resolve().parent:
        raise ValueError("Shared output must contain the released study and all three arm roots")
    jobs = interleaved_jobs(arms, existing)
    starts = sorted(output.glob("session-*-start.json"))
    if starts and existing == "reject":
        raise ValueError("Explicit --existing resume required for a previous feedback session")
    original_identity = SessionIdentity(
        session_id=len(starts) + 1,
        study_sha256=release.study_sha256,
        release_sha256=sha(release_path),
        driver_sha256=release.driver_sha256,
        baseline_sha256=release.baseline_sha256,
    )
    identity = original_identity
    effective_limit = study.spend_limit_usd
    original_starts = () if amendment is None else amendment.prior_session_starts
    if amendment is not None:
        if len(starts) < len(original_starts):
            raise ValueError("Spending amendment is missing an original session receipt")
        effective_limit = amendment.spend_limit_usd
        identity = original_identity.model_copy(
            update={
                "driver_sha256": amendment.controller_sha256,
                "amendment_sha256": amendment_sha,
                "effective_spend_limit_usd": effective_limit,
            }
        )
    prior_delta: Decimal | None = None
    for number, path in enumerate(starts, 1):
        prior_scope = identity
        if number <= len(original_starts):
            if sha(path) != original_starts[number - 1]:
                raise ValueError("Original session start differs from spending amendment")
            prior_scope = original_identity
        start = Started.model_validate_json(path.read_bytes())
        closed = Closure.model_validate_json(
            path.with_name(path.name.replace("-start", "-closed")).read_bytes()
        )
        expected = prior_scope.model_copy(update={"session_id": number})
        if any(
            getattr(start, key) != getattr(expected, key)
            or getattr(closed, key) != getattr(expected, key)
            for key in SessionIdentity.model_fields
        ):
            raise ValueError("A previous feedback session is unclosed or changed bindings")
        if amendment is not None and (
            "all_invocations_closed" not in closed.model_fields_set
            or closed.partial_attempts
            or any(arm.partial_attempts for arm in closed.arms.values())
        ):
            raise ValueError("Spending amendment requires a clean previous session closure")
        observed = closed.key_spend_delta_last_observation_usd
        if observed is not None and (prior_delta is None or observed > prior_delta):
            prior_delta = observed
    output.mkdir(parents=True, exist_ok=True)
    prefix = f"session-{identity.session_id:03d}"
    started = Started(
        **identity.model_dump(),
        started_at=stamp(),
        selected_attempts=len(jobs),
        admission_order_sha256=hashlib.sha256(
            "\n".join(job.attempt.id for job in jobs).encode()
        ).hexdigest(),
    )
    _save_new(output / f"{prefix}-start.json", started.model_dump_json(indent=2))
    stop: StopReason | None = None
    monitor: KeyMonitor | None = None

    def collect(job: BoundAttempt, result: AttemptResult) -> None:
        _archive_result(job.plan, job.catalog, job.destination.parent, result)

    try:
        if jobs:
            key = os.environ.get(KEY_ENV)
            if not key:
                raise ControllerPaused("key_usage_unavailable")
            for runtime in dict.fromkeys(arm.runtime for arm in arms.values()):
                check_runtime(runtime, output)
            control, done = BatchControl(), Event()
            baseline = Baseline.model_validate_json(study.baseline.read_bytes())
            with httpx.Client() as client, ThreadPoolExecutor(max_workers=1) as watcher:
                monitor = KeyMonitor(baseline.key_usage_usd, client, key, output)
                if (
                    amendment is not None
                    and prior_delta is not None
                    and (monitor.delta is None or monitor.delta < prior_delta)
                ):
                    raise ValueError("Original key spending high-water is unavailable")
                spending = watcher.submit(
                    watch_spending, monitor, control, effective_limit, done, interrupted
                )
                try:
                    result = run_bound_batch(
                        jobs, study.parallelism, {KEY_ENV: key}, collect, control
                    )
                    stop = result.stopped_reason
                except ProviderBlocked:
                    stop = "provider_blocked"
                finally:
                    done.set()
                stop = spending.result() or stop
    except ControllerPaused as pause:
        stop = pause.reason
    except KeyboardInterrupt:
        stop = "user_interrupted"
    except BaseException:
        stop = "controller_error"
        raise
    finally:
        progress = {label: arm_progress(arm) for label, arm in arms.items()}
        partial = tuple(a for p in progress.values() for a in p.partial_attempts)
        scheduled = sum(p.scheduled for p in progress.values())
        recorded = sum(p.recorded for p in progress.values())
        if stop is None and any(p.nexus_recorded != p.recorded for p in progress.values()):
            stop = "archive_pending"
        closure = Closure(
            **identity.model_dump(),
            finished_at=stamp(),
            scheduled=scheduled,
            recorded=recorded,
            pending=scheduled - recorded,
            stop=stop,
            partial_attempts=partial,
            arms=progress,
            key_spend_delta_last_observation_usd=monitor.delta if monitor is not None else None,
        )
        _save_new(output / f"{prefix}-closed.json", closure.model_dump_json(indent=2))
        latest = output / "DRIVER-CLOSED.tmp"
        latest.write_text(closure.model_dump_json(indent=2) + "\n")
        latest.replace(output / "DRIVER-CLOSED.json")
    return closure


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path)
    parser.add_argument("--release", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--existing", choices=("reject", "resume"), default="reject")
    parser.add_argument("--spend-amendment", type=Path)
    args = parser.parse_args()
    interrupted = Event()
    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, lambda *_: interrupted.set())
    closure = run_study(
        args.study, args.release, args.output, args.existing, interrupted, args.spend_amendment
    )
    print(closure.model_dump_json(indent=2), flush=True)
    raise SystemExit(0 if closure.stop is None and closure.pending == 0 else 2)


if __name__ == "__main__":
    main()
