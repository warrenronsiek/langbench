# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint prepare
# @entrypoint run
# @boundary A published scheduling operation pins the unchanged released controller and pending IDs.
"""Isolate the three frozen OpenRouter routes without replacing the study lifecycle."""

import argparse
import fcntl
import json
import signal
from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path
from threading import Event, Lock
from typing import Literal
from unittest.mock import patch

from langbench.catalog.models import Record
from langbench.cli import _save_new
from langbench.experiments import batch as batch_module
from langbench.experiments.batch import BatchControl, BatchResult, BoundAttempt
from langbench.experiments.batch import run_bound_batch as _base_batch
from langbench.experiments.runner import AttemptResult
from scripts import source_control_run as controller

Route = tuple[str, tuple[str, ...]]
PINS = {"deepinfra/fp8", "siliconflow/fp8", "venice/fp8"}


def route_queues(jobs: tuple[BoundAttempt, ...]) -> dict[Route, tuple[BoundAttempt, ...]]:
    """Stable partition by the same endpoint/provider key as frozen HTTP recovery."""
    if len({job.destination.resolve() for job in jobs}) != len(jobs):
        raise ValueError("duplicate bound attempt destination")
    if len({job.attempt.id for job in jobs}) != len(jobs):
        raise ValueError("duplicate frozen attempt identity")
    queues: dict[Route, list[BoundAttempt]] = {}
    for job in jobs:
        model = job.plan.config.models[job.attempt.model]
        if (
            model.provider != "responses"
            or model.endpoint != "https://openrouter.ai/api/v1/responses"
            or model.openrouter is None
            or model.openrouter.only[0] not in PINS
            or model.recovery is None
            or model.recovery.route_parallelism != 2
            or model.recovery.strategy != "until-success"
        ):
            raise ValueError("Only the three released OpenRouter routes with cap two are supported")
        key = (model.endpoint, model.openrouter.only)
        queues.setdefault(key, []).append(job)
    return {key: tuple(queue) for key, queue in queues.items()}


def route_batch(
    jobs: tuple[BoundAttempt, ...],
    parallelism: int,
    credentials: Mapping[str, str],
    on_result: Callable[[BoundAttempt, AttemptResult], None],
    control: BatchControl | None = None,
) -> BatchResult:
    """Run unchanged bounded collectors concurrently with shared admission and sessions."""
    if not jobs:
        return _base_batch(jobs, parallelism, credentials, on_result, control)
    queues = route_queues(jobs)
    if parallelism != 8 or len(queues) * 2 > parallelism:
        raise ValueError("Route workers must fit the released eight-worker ceiling")
    gate = control or BatchControl()
    if control is None:
        gate.open_admissions()
    callback_lock = Lock()

    def collect(job: BoundAttempt, result: AttemptResult) -> None:
        if result.status in ("provider_error", "infrastructure_error"):
            gate.drain()
        with callback_lock:
            try:
                on_result(job, result)
            except BaseException:
                gate.cancel()
                raise

    outcomes = []
    failure: Exception | None = None
    with ThreadPoolExecutor(max_workers=len(queues)) as workers:
        running = tuple(
            workers.submit(_base_batch, queue, 2, credentials, collect, gate)
            for queue in queues.values()
        )
        try:
            for future in as_completed(running):
                try:
                    outcomes.append(future.result())
                except Exception as error:
                    gate.cancel()
                    failure = failure or error
        except BaseException:
            gate.cancel()
            raise
    if failure is not None:
        raise failure
    order = {job.attempt.id: index for index, job in enumerate(jobs)}
    return BatchResult(
        results=tuple(
            sorted(
                (result for outcome in outcomes for result in outcome.results),
                key=lambda result: order[result.attempt.id],
            )
        ),
        stopped_reason=next(
            (outcome.stopped_reason for outcome in outcomes if outcome.stopped_reason), None
        ),
        pending=sum(outcome.pending for outcome in outcomes),
    )


class Binding(Record):
    path: Path
    sha256: controller.Digest

    @classmethod
    def capture(cls, path: Path) -> "Binding":
        return cls(path=path.resolve(), sha256=controller.sha(path))

    def verify(self) -> None:
        if not self.path.is_absolute() or controller.sha(self.path) != self.sha256:
            raise ValueError(f"Scheduling input changed: {self.path}")


class Queue(Record):
    endpoint: str
    provider: tuple[str, ...]
    attempt_ids: tuple[str, ...]


def queue_records(jobs: tuple[BoundAttempt, ...]) -> tuple[Queue, ...]:
    return tuple(
        Queue(endpoint=key[0], provider=key[1], attempt_ids=tuple(j.attempt.id for j in queue))
        for key, queue in route_queues(jobs).items()
    )


class Operation(Record):
    prepared_at: str
    study: Binding
    release: Binding
    controller: Binding
    base_batch: Binding
    wrapper: Binding
    predecessors: tuple[Binding, ...]
    selection: Binding
    output: Path
    queues: tuple[Queue, ...]
    route_workers: Literal[2] = 2
    maximum_case_workers: Literal[6] = 6
    released_case_worker_ceiling: Literal[8] = 8
    ordering: Literal["stable within-route case admission; concurrent wire order unspecified"] = (
        "stable within-route case admission; concurrent wire order unspecified"
    )
    timing: Literal["global order and queue/infrastructure timing change"] = (
        "global order and queue/infrastructure timing change"
    )


class Admission(Record):
    passed: Literal[True]
    operation_sha256: controller.Digest
    nexus_verification: Binding


class SchedulingClosure(Record):
    finished_at: str
    operation_sha256: controller.Digest
    admission_sha256: controller.Digest
    controller_closure: Binding | None
    error: str | None


class SchedulingStarted(Record):
    started_at: str
    operation: Binding
    admission: Binding


def prepare(study: Path, release: Path, output: Path, destination: Path) -> Operation:
    """Capture metadata only, after the old controller has closed and released its lock."""
    output = output.resolve()
    with (output / "controller.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        _, arms = controller.load_release(study, release, output)
        starts = sorted(output.glob("controller-*-start.json"))
        if not starts:
            raise ValueError("A closed predecessor controller is required")
        predecessors: list[Binding] = []
        for index, start in enumerate(starts):
            closed = start.with_name(start.name.replace("-start", "-closed"))
            closure = controller.Closure.model_validate_json(closed.read_bytes())
            if not closure.all_invocations_closed or (
                index == len(starts) - 1
                and (
                    closure.errors
                    or any(
                        p.partial_attempts or p.recorded != p.archived
                        for p in closure.arms.values()
                    )
                )
            ):
                raise ValueError("Latest predecessor must be clean, closed and archived")
            predecessors.extend((Binding.capture(start), Binding.capture(closed)))
        if controller.interleaved_jobs(arms, "haiku", "resume"):
            raise ValueError("Native cohort must be terminal before this API-only amendment")
        jobs = controller.interleaved_jobs(arms, "openrouter", "resume")
        if not jobs:
            raise ValueError("No pending OpenRouter attempts")
        queues = queue_records(jobs)
        destination.mkdir(parents=True, exist_ok=False)
        selection = destination / "selection.json"
        _save_new(selection, json.dumps([job.attempt.id for job in jobs], indent=2))
        operation = Operation(
            prepared_at=datetime.now(UTC).isoformat(),
            study=Binding.capture(study),
            release=Binding.capture(release),
            controller=Binding.capture(Path(controller.__file__)),
            base_batch=Binding.capture(Path(batch_module.__file__)),
            wrapper=Binding.capture(Path(__file__)),
            predecessors=tuple(predecessors),
            selection=Binding.capture(selection),
            output=output,
            queues=queues,
        )
        _save_new(destination / "operation.json", operation.model_dump_json(indent=2))
        return operation


def run(operation_path: Path, admission_path: Path, drain: Event) -> controller.Closure:
    operation = Operation.model_validate_json(operation_path.read_bytes())
    admission = Admission.model_validate_json(admission_path.read_bytes())
    if admission.operation_sha256 != controller.sha(operation_path):
        raise ValueError("Admission does not bind this scheduling operation")
    admission.nexus_verification.verify()
    for binding in (
        operation.study,
        operation.release,
        operation.controller,
        operation.base_batch,
        operation.wrapper,
        operation.selection,
        *operation.predecessors,
    ):
        binding.verify()
    if (
        operation.wrapper.path != Path(__file__).resolve()
        or operation.controller.path != Path(controller.__file__).resolve()
        or operation.base_batch.path != Path(batch_module.__file__).resolve()
    ):
        raise ValueError("Imported controller or wrapper differs from the captured source")
    if controller.run_bound_batch is not _base_batch:  # type: ignore[attr-defined]
        raise ValueError("Controller already has a scheduling augmentation")
    controller.load_release(operation.study.path, operation.release.path, operation.output)
    seen_api = False

    def dispatch(
        jobs: tuple[BoundAttempt, ...],
        workers: int,
        credentials: Mapping[str, str],
        callback: Callable[[BoundAttempt, AttemptResult], None],
        control: BatchControl | None = None,
    ) -> BatchResult:
        nonlocal seen_api
        if jobs:
            if seen_api or queue_records(jobs) != operation.queues:
                raise ValueError("Pending route queues differ from the admitted FIFO selection")
            seen_api = True
        return route_batch(jobs, workers, credentials, callback, control)

    result = None
    error = None
    _save_new(
        operation_path.with_name("scheduling-start.json"),
        SchedulingStarted(
            started_at=datetime.now(UTC).isoformat(),
            operation=Binding.capture(operation_path),
            admission=Binding.capture(admission_path),
        ).model_dump_json(indent=2),
    )
    try:
        with patch.object(controller, "run_bound_batch", dispatch):
            result = controller.run(
                operation.study.path,
                operation.release.path,
                operation.output,
                "resume",
                drain,
                operation.selection.path,
            )
        return result
    except BaseException as failure:
        error = f"{type(failure).__name__}: {failure}"
        raise
    finally:
        closed = sorted(operation.output.glob("controller-*-closed.json"))
        prior = {binding.path for binding in operation.predecessors}
        fresh = tuple(path for path in closed if path.resolve() not in prior)
        _save_new(
            operation_path.with_name("scheduling-closed.json"),
            SchedulingClosure(
                finished_at=datetime.now(UTC).isoformat(),
                operation_sha256=controller.sha(operation_path),
                admission_sha256=controller.sha(admission_path),
                controller_closure=Binding.capture(fresh[0]) if len(fresh) == 1 else None,
                error=error,
            ).model_dump_json(indent=2),
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    metadata = commands.add_parser("prepare")
    metadata.add_argument("study", type=Path)
    metadata.add_argument("--release", type=Path, required=True)
    metadata.add_argument("--output", type=Path, required=True)
    metadata.add_argument("--destination", type=Path, required=True)
    execute = commands.add_parser("run")
    execute.add_argument("operation", type=Path)
    execute.add_argument("--admission", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        operation = prepare(args.study, args.release, args.output, args.destination)
        print(operation.model_dump_json(indent=2))
        return
    drain = Event()
    signal.signal(signal.SIGUSR1, lambda *_: drain.set())
    outcome = run(args.operation, args.admission, drain)
    print(outcome.model_dump_json(indent=2), flush=True)
    raise SystemExit(0 if outcome.complete else 2)


if __name__ == "__main__":
    main()
