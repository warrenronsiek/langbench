# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint run_batch
# @entrypoint run_bound_batch
"""Admit bounded attempts and collect durable outcomes on the caller's thread."""

from collections.abc import Callable, Mapping
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from dataclasses import dataclass
from pathlib import Path
from threading import Event
from typing import Literal

import httpx

from langbench.catalog.models import Record
from langbench.catalog.store import Catalog
from langbench.experiments.plan import Attempt, Plan
from langbench.experiments.restoration import AttemptRestoration
from langbench.experiments.runner import AttemptResult, run_attempt
from langbench.providers.session import SessionGroup


class BatchResult(Record):
    results: tuple[AttemptResult, ...]
    stopped_reason: Literal["provider_error", "infrastructure_error"] | None
    pending: int


@dataclass(frozen=True)
class BoundAttempt:
    plan: Plan
    attempt: Attempt
    catalog: Catalog
    destination: Path
    restoration: AttemptRestoration | None = None


class BatchControl:
    """Share admission and cancellation state with the owning monitor."""

    def __init__(self) -> None:
        self.sessions = SessionGroup()
        self._admission = Event()
        self._stopped = Event()

    @property
    def stopped(self) -> bool:
        return self._stopped.is_set()

    @property
    def admitting(self) -> bool:
        return self._admission.is_set() and not self.stopped

    def open_admissions(self) -> None:
        self._admission.set()

    def pause_admissions(self) -> None:
        self._admission.clear()

    def drain(self) -> None:
        self._stopped.set()
        self._admission.set()

    def cancel(self) -> None:
        self.drain()
        self.sessions.cancel()

    def wait_for_admission(self) -> None:
        self._admission.wait(timeout=0.1)


def run_batch(
    plan: Plan,
    attempts: tuple[Attempt, ...],
    catalog: Catalog,
    destination: Path,
    credentials: Mapping[str, str],
    on_result: Callable[[AttemptResult], None],
    restorations: Mapping[str, AttemptRestoration] | None = None,
) -> BatchResult:
    """Run a single plan through the shared bounded collector."""
    starts = restorations or {}
    if not starts.keys() <= {attempt.id for attempt in attempts}:
        raise ValueError("restoration supplied for an unselected attempt")
    return run_bound_batch(
        tuple(
            BoundAttempt(plan, attempt, catalog, destination / attempt.id, starts.get(attempt.id))
            for attempt in attempts
        ),
        plan.config.parallelism,
        credentials,
        lambda _, result: on_result(result),
    )


def run_bound_batch(
    jobs: tuple[BoundAttempt, ...],
    parallelism: int,
    credentials: Mapping[str, str],
    on_result: Callable[[BoundAttempt, AttemptResult], None],
    control: BatchControl | None = None,
) -> BatchResult:
    """Use one worker pool and session group, with durable callbacks on the caller's thread."""
    if len({job.destination.resolve() for job in jobs}) != len(jobs):
        raise ValueError("duplicate bound attempt destination")
    for job in jobs:
        if job.restoration is not None:
            job.restoration.validate_child(job.plan, job.attempt)
    keys = {
        key: credentials[key]
        for job in jobs
        if (key := job.plan.config.models[job.attempt.model].key_env) is not None
    }
    gate = control or BatchControl()
    if control is None:
        gate.open_admissions()

    def execute(job: BoundAttempt) -> AttemptResult:
        plan, attempt = job.plan, job.attempt
        config = plan.config.models[attempt.model]
        api_key = keys[config.key_env] if config.key_env is not None else ""
        with httpx.Client() as client:
            if job.restoration is not None:
                return run_attempt(
                    plan,
                    attempt,
                    job.catalog,
                    job.destination,
                    api_key,
                    client,
                    session_group=gate.sessions,
                    restoration=job.restoration,
                )
            if config.recovery is not None or config.provider == "claude-cli":
                return run_attempt(
                    plan,
                    attempt,
                    job.catalog,
                    job.destination,
                    api_key,
                    client,
                    session_group=gate.sessions,
                )
            return run_attempt(plan, attempt, job.catalog, job.destination, api_key, client)

    results: list[AttemptResult] = []
    active: dict[Future[AttemptResult], BoundAttempt] = {}
    admitted = 0
    stopped_reason: Literal["provider_error", "infrastructure_error"] | None = None
    unexpected: Exception | None = None
    with ThreadPoolExecutor(max_workers=parallelism) as workers:
        try:
            while active or admitted < len(jobs):
                if not any(future.done() for future in active):
                    while (
                        stopped_reason is None
                        and unexpected is None
                        and gate.admitting
                        and len(active) < parallelism
                        and admitted < len(jobs)
                    ):
                        job = jobs[admitted]
                        active[workers.submit(execute, job)] = job
                        admitted += 1
                if not active:
                    if gate.stopped or stopped_reason is not None or unexpected is not None:
                        break
                    gate.wait_for_admission()
                    continue
                finished, _ = wait(active, return_when=FIRST_COMPLETED)
                for future in finished:
                    job = active.pop(future)
                    try:
                        result = future.result()
                    except Exception as failure:
                        unexpected = unexpected or failure
                        continue
                    results.append(result)
                    if stopped_reason is None:
                        if result.status == "provider_error":
                            stopped_reason = "provider_error"
                        elif result.status == "infrastructure_error":
                            stopped_reason = "infrastructure_error"
                    try:
                        on_result(job, result)
                    except Exception as failure:
                        unexpected = unexpected or failure
                if unexpected is not None:
                    gate.cancel()
        except BaseException:
            gate.cancel()
            raise
    if unexpected is not None:
        raise unexpected
    return BatchResult(
        results=tuple(results), stopped_reason=stopped_reason, pending=len(jobs) - admitted
    )
