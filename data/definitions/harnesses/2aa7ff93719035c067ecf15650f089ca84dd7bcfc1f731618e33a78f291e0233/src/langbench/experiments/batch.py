# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint run_batch
"""Admit bounded attempts and collect durable outcomes on the caller's thread."""

from collections.abc import Callable, Mapping
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait
from pathlib import Path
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


def run_batch(
    plan: Plan,
    attempts: tuple[Attempt, ...],
    catalog: Catalog,
    destination: Path,
    credentials: Mapping[str, str],
    on_result: Callable[[AttemptResult], None],
    restorations: Mapping[str, AttemptRestoration] | None = None,
) -> BatchResult:
    """An outage stops new admissions; every running attempt is allowed to finish.

    Each attempt owns an HTTP client and its persisted artifacts. Callbacks run
    sequentially in the collector. Unexpected worker or callback exceptions stop
    admissions, drain the remaining workers, and propagate without invented records.
    """
    starts = restorations or {}
    if not starts.keys() <= {attempt.id for attempt in attempts}:
        raise ValueError("restoration supplied for an unselected attempt")
    for attempt in attempts:
        if attempt.id in starts:
            starts[attempt.id].validate_child(plan, attempt)
    keys = {
        attempt.model: credentials[key]
        for attempt in attempts
        if (key := plan.config.models[attempt.model].key_env) is not None
    }

    sessions = SessionGroup()

    def execute(attempt: Attempt) -> AttemptResult:
        with httpx.Client() as client:
            if attempt.id in starts:
                return run_attempt(
                    plan,
                    attempt,
                    catalog,
                    destination / attempt.id,
                    keys.get(attempt.model, ""),
                    client,
                    session_group=sessions,
                    restoration=starts[attempt.id],
                )
            if plan.config.models[attempt.model].recovery is not None:
                return run_attempt(
                    plan,
                    attempt,
                    catalog,
                    destination / attempt.id,
                    keys.get(attempt.model, ""),
                    client,
                    session_group=sessions,
                )
            return run_attempt(
                plan,
                attempt,
                catalog,
                destination / attempt.id,
                keys.get(attempt.model, ""),
                client,
            )

    results: list[AttemptResult] = []
    active: set[Future[AttemptResult]] = set()
    admitted = 0
    stopped_reason: Literal["provider_error", "infrastructure_error"] | None = None
    unexpected: Exception | None = None
    with ThreadPoolExecutor(max_workers=plan.config.parallelism) as workers:
        try:
            while active or admitted < len(attempts):
                if not any(future.done() for future in active):
                    while (
                        stopped_reason is None
                        and unexpected is None
                        and len(active) < plan.config.parallelism
                        and admitted < len(attempts)
                    ):
                        active.add(workers.submit(execute, attempts[admitted]))
                        admitted += 1
                if not active:
                    break
                finished, _ = wait(active, return_when=FIRST_COMPLETED)
                for future in finished:
                    active.remove(future)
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
                        on_result(result)
                    except Exception as failure:
                        unexpected = unexpected or failure
                if unexpected is not None:
                    sessions.cancel()
        except BaseException:
            sessions.cancel()
            raise
    if unexpected is not None:
        raise unexpected
    return BatchResult(
        results=tuple(results), stopped_reason=stopped_reason, pending=len(attempts) - admitted
    )
