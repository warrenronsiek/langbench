# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint run
# @boundary Released plans, shared definitions, spend history, and session receipts gate admission.
"""Run the source-control matrix through shared provider recovery and delta publication."""

import argparse
import fcntl
import hashlib
import json
import os
import shutil
import signal
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, wait
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from itertools import zip_longest
from pathlib import Path
from threading import Event
from typing import Annotated, Literal
from zipfile import ZipFile

import httpx
from pydantic import Field, TypeAdapter

from langbench.catalog.models import Record
from langbench.catalog.store import Catalog
from langbench.cli import _access, _save_new, pending_attempts
from langbench.experiments.batch import BatchControl, BoundAttempt, run_bound_batch
from langbench.experiments.plan import Plan, validate_plan
from langbench.experiments.results import read_results
from langbench.experiments.runner import AttemptResult
from langbench.history.nexus import PlanRegistration
from langbench.history.registered import publish_registered_attempt
from scripts.domain_run import Baseline, KeyMonitor, RuntimeLease, check_runtime, partial_attempts
from scripts.feedback_run import watch_spending
from scripts.source_control_matrix import TRANSPORTS, Population, Transport, configurations

Digest = Annotated[str, Field(pattern="^[0-9a-f]{64}$")]
Existing = Literal["reject", "resume"]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Arm(Record):
    label: str
    population: Population
    transport: Transport
    plan: Path
    output: Path
    definition: Path


class Study(Record):
    catalog: Path
    arms: tuple[Arm, ...]
    baseline: Path
    runtime: Path
    spend_limit_usd: Decimal = Decimal(50)
    api_workers: Literal[8] = 8
    haiku_workers: Literal[8] = 8
    minimum_free_bytes: int = Field(default=2 * 1024**3, ge=64 * 1024**2)


class ArmRelease(Record):
    plan_sha256: Digest
    definition_sha256: Digest


class Release(Record):
    passed: Literal[True]
    study_sha256: Digest
    controller_sha256: Digest
    matrix_sha256: Digest
    analysis_sha256: Digest
    monitor_sha256: Digest
    guard_sha256: Digest
    baseline_sha256: Digest
    runtime_sha256: Digest
    spend_prefix_bytes: int = Field(ge=0)
    spend_prefix_sha256: Digest
    arms: dict[str, ArmRelease]


class SessionIdentity(Record):
    study_sha256: Digest
    release_sha256: Digest
    controller_sha256: Digest


class Started(SessionIdentity):
    started_at: str
    selected: dict[Transport, int]
    api_workers: int
    haiku_workers: int
    spend_limit_usd: Decimal
    selected_attempt_ids: tuple[str, ...] = ()
    selection_sha256: Digest | None = None


class Progress(Record):
    scheduled: int
    recorded: int
    pending: int
    archived: int
    partial_attempts: tuple[str, ...]
    statuses: dict[str, int]


class Closure(SessionIdentity):
    finished_at: str
    scheduled: int
    recorded: int
    pending: int
    archived: int
    all_invocations_closed: Literal[True] = True
    drained: bool
    errors: tuple[str, ...]
    spend_stop: str | None
    key_usage_delta_usd: Decimal | None
    arms: dict[str, Progress]
    complete: bool


@dataclass(frozen=True)
class LoadedArm:
    spec: Arm
    plan: Plan
    catalog: Catalog


def load_release(
    study_path: Path, release_path: Path, output: Path
) -> tuple[Study, dict[str, LoadedArm]]:
    study = Study.model_validate_json(study_path.read_bytes())
    release = Release.model_validate_json(release_path.read_bytes())
    if (
        sha(study_path) != release.study_sha256
        or sha(Path(__file__)) != release.controller_sha256
        or sha(Path(__file__).with_name("source_control_matrix.py")) != release.matrix_sha256
        or sha(Path(__file__).with_name("source_control_analysis.py")) != release.analysis_sha256
        or sha(Path(__file__).with_name("domain_run.py")) != release.monitor_sha256
        or sha(Path(__file__).with_name("feedback_run.py")) != release.guard_sha256
        or sha(study.baseline) != release.baseline_sha256
        or sha(study.runtime) != release.runtime_sha256
        or study.spend_limit_usd != Decimal(50)
    ):
        raise ValueError("Study, source, baseline, runtime, or approved guard differs from release")
    ledger = (output / "spend-snapshots.jsonl").read_bytes()
    prefix = ledger[: release.spend_prefix_bytes]
    if (
        len(prefix) != release.spend_prefix_bytes
        or hashlib.sha256(prefix).hexdigest() != release.spend_prefix_sha256
    ):
        raise ValueError("Inherited spending history differs from release")
    catalog = Catalog(study.catalog)
    expected = {arm.label: arm for arm in configurations(catalog)}
    if (
        {arm.label for arm in study.arms} != expected.keys()
        or len(study.arms) != 8
        or release.arms.keys() != expected.keys()
    ):
        raise ValueError("Exactly the eight declared source-control arms are required")
    runtime = RuntimeLease.model_validate_json(study.runtime.read_bytes())
    arms = {}
    for spec in study.arms:
        if (
            not all(p.is_absolute() for p in (spec.plan, spec.output, spec.definition))
            or spec.output.parent != output
        ):
            raise ValueError("Arm paths must be absolute children of the shared study output")
        binding = release.arms[spec.label]
        if (
            sha(spec.plan) != binding.plan_sha256
            or sha(spec.definition) != binding.definition_sha256
        ):
            raise ValueError("Released arm or definition receipt differs")
        plan = Plan.model_validate_json(spec.plan.read_bytes())
        validate_plan(plan, catalog)
        arm = expected[spec.label]
        registration = PlanRegistration.model_validate_json(spec.definition.read_bytes())
        evidence = spec.definition.parent / registration.evidence
        with ZipFile(evidence) as archive:
            registered = Plan.model_validate_json(archive.read("plan.json"))
        if (
            plan.config != arm.config
            or spec.population != arm.population
            or spec.transport != arm.transport
            or plan.image != runtime.image
            or registered != plan
            or sha(evidence) != registration.digest
            or evidence.stat().st_size != registration.byte_size
            or spec.definition != spec.output / "attempts/_definition/nexus-plan.json"
        ):
            raise ValueError("Arm population, instrument, runtime, or shared definition differs")
        arms[spec.label] = LoadedArm(spec, plan, catalog)
    if len({a.id for arm in arms.values() for a in arm.plan.attempts}) != 6000:
        raise ValueError("Expected 6000 distinct new attempt identities")
    return study, arms


def interleaved_jobs(
    arms: dict[str, LoadedArm], transport: Transport, existing: Existing
) -> tuple[BoundAttempt, ...]:
    streams = []
    for arm in arms.values():
        if arm.spec.transport != transport:
            continue
        destination = arm.spec.output / "attempts"
        if partial_attempts(arm.plan, destination):
            raise ValueError("A partial attempt requires inspection before resuming")
        streams.append(
            tuple(
                BoundAttempt(arm.plan, attempt, arm.catalog, destination / attempt.id)
                for attempt in pending_attempts(arm.plan, destination, existing)
            )
        )
    return tuple(job for wave in zip_longest(*streams) for job in wave if job is not None)


def select_jobs(
    jobs: dict[Transport, tuple[BoundAttempt, ...]],
    arms: dict[str, LoadedArm],
    identifiers: tuple[str, ...],
) -> dict[Transport, tuple[BoundAttempt, ...]]:
    known = {attempt.id for arm in arms.values() for attempt in arm.plan.attempts}
    if len(set(identifiers)) != len(identifiers) or not set(identifiers) <= known:
        raise ValueError("Selection contains duplicate or unknown frozen attempt IDs")
    return {
        transport: tuple(job for job in bound if job.attempt.id in identifiers)
        for transport, bound in jobs.items()
    }


def _archive(job: BoundAttempt, result: AttemptResult, project: Path) -> None:
    try:
        run_id = publish_registered_attempt(job.plan, job.destination, job.catalog, project)
        (job.destination / "nexus-record.json").write_text(json.dumps({"run_id": run_id}) + "\n")
    except (OSError, RuntimeError, ValueError) as error:
        (job.destination / "nexus-error.txt").write_text(str(error))
    print(f"{result.attempt.id} {result.status}", flush=True)


def run(
    study_path: Path,
    release_path: Path,
    output: Path,
    existing: Existing,
    drain: Event,
    attempt_ids: Path | None = None,
) -> Closure:
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    with (output / "controller.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("Another source-control controller owns this output") from None
        study, arms = load_release(study_path, release_path, output)
        jobs = {transport: interleaved_jobs(arms, transport, existing) for transport in TRANSPORTS}
        identifiers = (
            TypeAdapter(tuple[str, ...]).validate_json(attempt_ids.read_bytes())
            if attempt_ids is not None
            else ()
        )
        if attempt_ids is not None:
            if not identifiers:
                raise ValueError("An explicit attempt selection must not be empty")
            jobs = select_jobs(jobs, arms, identifiers)
        starts = sorted(output.glob("controller-*-start.json"))
        identity = SessionIdentity(
            study_sha256=sha(study_path),
            release_sha256=sha(release_path),
            controller_sha256=sha(Path(__file__)),
        )
        for start in starts:
            before = Started.model_validate_json(start.read_bytes())
            closed = Closure.model_validate_json(
                start.with_name(start.name.replace("-start", "-closed")).read_bytes()
            )
            if (
                any(
                    getattr(before, key) != value or getattr(closed, key) != value
                    for key, value in identity.model_dump().items()
                )
                or not closed.all_invocations_closed
            ):
                raise ValueError("A prior controller session has unclosed or changed bindings")
        if starts and existing != "resume":
            raise ValueError("A previous session requires explicit --existing resume")
        selected = {transport: len(selected_jobs) for transport, selected_jobs in jobs.items()}
        prefix = f"controller-{len(starts) + 1:03d}"
        controls = {transport: BatchControl() for transport in jobs}
        done, interrupted = Event(), Event()
        controls["haiku"].open_admissions()
        api_jobs = jobs["openrouter"]
        key = os.environ.get("OPENROUTER_API_KEY", "")
        if api_jobs and not key:
            raise ValueError("OpenRouter credential is unavailable")
        for transport, selected_jobs in jobs.items():
            if selected_jobs and any(
                check.state != "ready" for check in _access(selected_jobs[0].plan)
            ):
                raise ValueError(f"{transport} preflight failed before admission")
        if any(jobs.values()):
            check_runtime(RuntimeLease.model_validate_json(study.runtime.read_bytes()), output)
            if shutil.disk_usage(output).free < study.minimum_free_bytes:
                raise ValueError("Free disk is below the released admission threshold")
        _save_new(
            output / (prefix + "-start.json"),
            Started(
                **identity.model_dump(),
                started_at=datetime.now(UTC).isoformat(),
                selected=selected,
                api_workers=study.api_workers,
                haiku_workers=study.haiku_workers,
                spend_limit_usd=study.spend_limit_usd,
                selected_attempt_ids=identifiers,
                selection_sha256=sha(attempt_ids) if attempt_ids is not None else None,
            ).model_dump_json(indent=2),
        )
        failures: list[str] = []
        spend_stop = None
        monitor = None
        try:
            with httpx.Client() as client, ThreadPoolExecutor(max_workers=3) as pool:
                if api_jobs:
                    baseline = Baseline.model_validate_json(study.baseline.read_bytes())
                    monitor = KeyMonitor(baseline.key_usage_usd, client, key, output)
                    spending = pool.submit(
                        watch_spending,
                        monitor,
                        controls["openrouter"],
                        study.spend_limit_usd,
                        done,
                        interrupted,
                    )
                else:
                    spending = None
                workers = {
                    transport: pool.submit(
                        run_bound_batch,
                        selected_jobs,
                        study.api_workers if transport == "openrouter" else study.haiku_workers,
                        {"OPENROUTER_API_KEY": key},
                        lambda job, result: _archive(job, result, Path.cwd()),
                        controls[transport],
                    )
                    for transport, selected_jobs in jobs.items()
                }
                try:
                    while any(not future.done() for future in workers.values()):
                        if (
                            drain.is_set()
                            or shutil.disk_usage(output).free < study.minimum_free_bytes
                        ):
                            for control in controls.values():
                                control.drain()
                        wait(tuple(workers.values()), timeout=0.5)
                    for transport, future in workers.items():
                        try:
                            outcome = future.result()
                            if outcome.stopped_reason:
                                failures.append(f"{transport}: {outcome.stopped_reason}")
                        except Exception as error:
                            failures.append(f"{transport}: {type(error).__name__}: {error}")
                except BaseException:
                    interrupted.set()
                    for control in controls.values():
                        control.cancel()
                    raise
                finally:
                    done.set()
                    if spending is not None:
                        spend_stop = spending.result()
        finally:
            progress: dict[str, Progress] = {}
            for label, arm in arms.items():
                results = read_results(arm.plan, arm.spec.output / "attempts")
                for result in results:
                    destination = arm.spec.output / "attempts" / result.attempt.id
                    if not (destination / "nexus-record.json").is_file():
                        _archive(
                            BoundAttempt(arm.plan, result.attempt, arm.catalog, destination),
                            result,
                            Path.cwd(),
                        )
                progress[label] = Progress(
                    scheduled=len(arm.plan.attempts),
                    recorded=len(results),
                    pending=len(arm.plan.attempts) - len(results),
                    archived=sum(
                        (
                            arm.spec.output / "attempts" / r.attempt.id / "nexus-record.json"
                        ).is_file()
                        for r in results
                    ),
                    partial_attempts=partial_attempts(arm.plan, arm.spec.output / "attempts"),
                    statuses=dict(Counter(result.status for result in results)),
                )
            closure = Closure(
                **identity.model_dump(),
                finished_at=datetime.now(UTC).isoformat(),
                scheduled=sum(p.scheduled for p in progress.values()),
                recorded=sum(p.recorded for p in progress.values()),
                pending=sum(p.pending for p in progress.values()),
                archived=sum(p.archived for p in progress.values()),
                drained=drain.is_set(),
                errors=tuple(failures),
                spend_stop=spend_stop,
                key_usage_delta_usd=monitor.delta if monitor is not None else None,
                arms=progress,
                complete=all(
                    p.pending == 0 and p.archived == p.recorded and not p.partial_attempts
                    for p in progress.values()
                )
                and not failures
                and spend_stop is None,
            )
            _save_new(output / (prefix + "-closed.json"), closure.model_dump_json(indent=2))
            (output / "DRIVER-CLOSED.json").write_text(closure.model_dump_json(indent=2) + "\n")
        return closure


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=Path)
    parser.add_argument("--release", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--existing", choices=("reject", "resume"), default="reject")
    parser.add_argument("--attempt-ids", type=Path)
    args = parser.parse_args()
    drain = Event()
    signal.signal(signal.SIGUSR1, lambda *_: drain.set())
    closure = run(args.study, args.release, args.output, args.existing, drain, args.attempt_ids)
    print(closure.model_dump_json(indent=2), flush=True)
    raise SystemExit(0 if closure.complete else 2)


if __name__ == "__main__":
    main()
