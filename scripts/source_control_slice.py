# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint run
# @boundary A separately bound operational slice uses the original frozen release and attempt IDs.
"""Finish untouched Haiku slots while preserving blocked API checkpoints and original closures."""

import argparse
import fcntl
import shutil
import signal
from collections import Counter
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor, wait
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from threading import Event
from typing import Literal

from langbench.catalog.models import Record
from langbench.cli import _access
from langbench.experiments.batch import BatchControl, BoundAttempt, run_bound_batch
from langbench.experiments.continuation import FileBinding
from langbench.experiments.plan import Attempt
from langbench.experiments.results import read_results
from scripts import source_control_run as frozen
from scripts.domain_run import RuntimeLease, check_runtime, partial_attempts
from scripts.source_control_run import _archive


class Selected(Record):
    arm: str
    attempt: Attempt


class Operation(Record):
    kind: Literal["original-haiku-pristine-slice"] = "original-haiku-pristine-slice"
    study: FileBinding
    release: FileBinding
    parent_closure: FileBinding
    driver: FileBinding
    frozen_controller: FileBinding
    project: Path
    workers: Literal[8] = 8
    selection: tuple[Selected, ...]
    plans: dict[str, FileBinding]
    api_checkpoint_files: tuple[FileBinding, ...]
    retained_haiku_terminal_ids: tuple[str, ...]


class Started(Record):
    operation_sha256: str
    started_at: str
    selected_attempt_ids: tuple[str, ...]
    workers: Literal[8] = 8


class Closure(Record):
    operation_sha256: str
    finished_at: str
    all_invocations_closed: Literal[True] = True
    selected_scheduled: int
    selected_recorded: int
    selected_pending: int
    selected_archived: int
    selected_statuses: dict[str, int]
    selected_partial_attempts: tuple[str, ...]
    overall_scheduled: int
    overall_recorded: int
    overall_pending: int
    overall_archived: int
    arms: dict[str, frozen.Progress]
    api_checkpoint_files_unchanged: bool
    original_closure_unchanged: bool
    retained_terminal_provider_errors: tuple[str, ...]
    drained: bool
    errors: tuple[str, ...]
    complete: bool


def _checkpoint_files(arms: dict[str, frozen.LoadedArm]) -> tuple[FileBinding, ...]:
    files = []
    for arm in arms.values():
        if arm.spec.transport != "openrouter":
            continue
        directory = arm.spec.output / "attempts"
        for identifier in partial_attempts(arm.plan, directory):
            for path in sorted((directory / identifier).rglob("*")):
                if path.is_symlink():
                    raise ValueError("API checkpoint contains a symlink")
                if path.is_file():
                    files.append(FileBinding.capture(path))
    return tuple(files)


@contextmanager
def _locked(root: Path) -> Iterator[None]:
    with (root / "controller.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("Another controller owns the original study lock") from None
        yield


def prepare(
    study_path: Path,
    release_path: Path,
    root: Path,
    output: Path,
    project: Path,
) -> Operation:
    """Bind exact pristine selection and checkpoint context before separate operational approval."""
    with _locked(root.resolve()):
        return _load_operation(study_path, release_path, root, output, project, "reject")[4]


def _load_operation(
    study_path: Path,
    release_path: Path,
    root: Path,
    output: Path,
    project: Path,
    existing: Literal["reject", "resume"],
) -> tuple[
    frozen.Study,
    dict[str, frozen.LoadedArm],
    dict[str, frozen.LoadedArm],
    tuple[BoundAttempt, ...],
    Operation,
]:
    root, output, project = root.resolve(), output.resolve(), project.resolve()
    if not output.is_relative_to(root) or output == root:
        raise ValueError("Slice receipts must live in a separate directory beneath the study")
    study, arms = frozen.load_release(study_path, release_path, root)
    expected_frozen = study.catalog.resolve().parents[1]
    if Path(frozen.__file__).resolve().parents[1] != expected_frozen:
        raise ValueError("Launch this file with the original frozen project and src on PYTHONPATH")
    haiku = {label: arm for label, arm in arms.items() if arm.spec.transport == "haiku"}
    jobs = frozen.interleaved_jobs(haiku, "haiku", "resume")
    if not haiku or any(
        model.provider != "claude-cli"
        for arm in haiku.values()
        for model in arm.plan.config.models.values()
    ):
        raise ValueError("The operational slice accepts only original Claude CLI plans")
    output.mkdir(parents=True, exist_ok=True)
    manifest_path = output / "operation.json"
    if manifest_path.exists():
        if existing != "resume":
            raise ValueError("Existing operation requires explicit resume")
        operation = Operation.model_validate_json(manifest_path.read_bytes())
        for binding in (
            operation.study,
            operation.release,
            operation.parent_closure,
            operation.driver,
            operation.frozen_controller,
            *operation.plans.values(),
            *operation.api_checkpoint_files,
        ):
            binding.read()
        if (
            operation.study.path.resolve(),
            operation.release.path.resolve(),
            operation.project,
            operation.driver.path.resolve(),
        ) != (study_path.resolve(), release_path.resolve(), project, Path(__file__).resolve()):
            raise ValueError("Operational input paths differ from the bound slice")
        allowed = {item.attempt.id for item in operation.selection}
        if not {job.attempt.id for job in jobs} <= allowed:
            raise ValueError("Resume would admit identities outside the original slice")
    else:
        if existing != "reject":
            raise ValueError("A new operation requires reject mode")
        parent_path = root / "DRIVER-CLOSED.json"
        parent = frozen.Closure.model_validate_json(parent_path.read_bytes())
        if not parent.all_invocations_closed or (
            parent.study_sha256,
            parent.release_sha256,
            parent.controller_sha256,
        ) != (
            frozen.sha(study_path),
            frozen.sha(release_path),
            frozen.sha(Path(frozen.__file__)),
        ):
            raise ValueError("Original controller is not closed with these frozen bindings")
        arm_by_id = {a.id: label for label, arm in haiku.items() for a in arm.plan.attempts}
        operation = Operation(
            study=FileBinding.capture(study_path),
            release=FileBinding.capture(release_path),
            parent_closure=FileBinding.capture(parent_path),
            driver=FileBinding.capture(Path(__file__)),
            frozen_controller=FileBinding.capture(Path(frozen.__file__)),
            project=project,
            selection=tuple(
                Selected(arm=arm_by_id[job.attempt.id], attempt=job.attempt) for job in jobs
            ),
            plans={label: FileBinding.capture(arm.spec.plan) for label, arm in haiku.items()},
            api_checkpoint_files=_checkpoint_files(arms),
            retained_haiku_terminal_ids=tuple(
                sorted(
                    result.attempt.id
                    for arm in haiku.values()
                    for result in read_results(arm.plan, arm.spec.output / "attempts")
                )
            ),
        )
        manifest_path.write_text(operation.model_dump_json(indent=2) + "\n")
        (output / "source_control_slice.py").write_bytes(Path(__file__).read_bytes())
    return study, arms, haiku, jobs, operation


def run(
    study_path: Path,
    release_path: Path,
    root: Path,
    output: Path,
    project: Path,
    drain: Event,
    existing: Literal["reject", "resume"] = "resume",
) -> Closure:
    root, output, project = root.resolve(), output.resolve(), project.resolve()
    with _locked(root):
        manifest_path = output / "operation.json"
        if not manifest_path.is_file():
            raise ValueError("Prepare and approve the operation manifest before admission")
        study, arms, haiku, jobs, operation = _load_operation(
            study_path,
            release_path,
            root,
            output,
            project,
            existing,
        )
        identity = frozen.sha(manifest_path)
        starts = sorted(output.glob("slice-*-start.json"))
        for start in starts:
            prior = Started.model_validate_json(start.read_bytes())
            closed = Closure.model_validate_json(
                start.with_name(start.name.replace("-start", "-closed")).read_bytes()
            )
            if (
                prior.operation_sha256 != identity
                or closed.operation_sha256 != identity
                or not closed.all_invocations_closed
            ):
                raise ValueError(
                    "Prior slice invocation is unclosed or belongs to another operation"
                )
        if jobs:
            if any(check.state != "ready" for check in _access(jobs[0].plan)):
                raise ValueError("Pinned Claude CLI authentication or runtime preflight failed")
            check_runtime(RuntimeLease.model_validate_json(study.runtime.read_bytes()), output)
            if shutil.disk_usage(output).free < study.minimum_free_bytes:
                raise ValueError("Free disk is below the original study admission threshold")
        prefix = f"slice-{len(starts) + 1:03d}"
        (output / (prefix + "-start.json")).write_text(
            Started(
                operation_sha256=identity,
                started_at=datetime.now(UTC).isoformat(),
                selected_attempt_ids=tuple(job.attempt.id for job in jobs),
            ).model_dump_json(indent=2)
            + "\n"
        )
        control = BatchControl()
        control.open_admissions()
        errors: list[str] = []
        try:
            with ThreadPoolExecutor(max_workers=1) as pool:
                future = pool.submit(
                    run_bound_batch,
                    jobs,
                    8,
                    {},
                    lambda job, result: _archive(job, result, project),
                    control,
                )
                try:
                    while not future.done():
                        if (
                            drain.is_set()
                            or shutil.disk_usage(output).free < study.minimum_free_bytes
                        ):
                            control.drain()
                        wait((future,), timeout=0.25)
                    outcome = future.result()
                    if outcome.stopped_reason:
                        errors.append(outcome.stopped_reason)
                except BaseException:
                    control.cancel()
                    raise
        except Exception as error:
            errors.append(type(error).__name__ + ": " + str(error))
        finally:
            selected_ids = {item.attempt.id for item in operation.selection}
            selected_results = []
            progress = {}
            terminal_errors = []
            for label, arm in arms.items():
                directory = arm.spec.output / "attempts"
                results = read_results(arm.plan, directory)
                for result in results:
                    if result.status == "provider_error":
                        terminal_errors.append(result.attempt.id)
                    if result.attempt.id in selected_ids:
                        destination = directory / result.attempt.id
                        if not (destination / "nexus-record.json").is_file():
                            _archive(
                                BoundAttempt(arm.plan, result.attempt, arm.catalog, destination),
                                result,
                                project,
                            )
                        selected_results.append(result)
                progress[label] = frozen.Progress(
                    scheduled=len(arm.plan.attempts),
                    recorded=len(results),
                    pending=len(arm.plan.attempts) - len(results),
                    archived=sum(
                        (directory / r.attempt.id / "nexus-record.json").is_file() for r in results
                    ),
                    partial_attempts=partial_attempts(arm.plan, directory),
                    statuses=dict(Counter(r.status for r in results)),
                )
            selected_archived = sum(
                (
                    haiku[item.arm].spec.output / "attempts" / item.attempt.id / "nexus-record.json"
                ).is_file()
                for item in operation.selection
            )
            partial = tuple(
                identifier
                for p in progress.values()
                for identifier in p.partial_attempts
                if identifier in selected_ids
            )
            original_unchanged = True
            checkpoints_unchanged = True
            try:
                operation.parent_closure.read()
            except (OSError, ValueError):
                original_unchanged = False
            try:
                for binding in operation.api_checkpoint_files:
                    binding.read()
            except (OSError, ValueError):
                checkpoints_unchanged = False
            closure = Closure(
                operation_sha256=identity,
                finished_at=datetime.now(UTC).isoformat(),
                selected_scheduled=len(selected_ids),
                selected_recorded=len(selected_results),
                selected_pending=len(selected_ids) - len(selected_results),
                selected_archived=selected_archived,
                selected_statuses=dict(Counter(r.status for r in selected_results)),
                selected_partial_attempts=partial,
                overall_scheduled=sum(p.scheduled for p in progress.values()),
                overall_recorded=sum(p.recorded for p in progress.values()),
                overall_pending=sum(p.pending for p in progress.values()),
                overall_archived=sum(p.archived for p in progress.values()),
                arms=progress,
                api_checkpoint_files_unchanged=checkpoints_unchanged,
                original_closure_unchanged=original_unchanged,
                retained_terminal_provider_errors=tuple(sorted(terminal_errors)),
                drained=drain.is_set(),
                errors=tuple(errors),
                complete=len(selected_results) == selected_archived == len(selected_ids)
                and not partial
                and not errors
                and original_unchanged
                and checkpoints_unchanged,
            )
            (output / (prefix + "-closed.json")).write_text(
                closure.model_dump_json(indent=2) + "\n"
            )
            (output / "SLICE-CLOSED.json").write_text(closure.model_dump_json(indent=2) + "\n")
        return closure


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "run"))
    for name in ("study", "release", "root", "output", "project"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--existing", choices=("reject", "resume"), default="resume")
    args = parser.parse_args()
    if args.action == "prepare":
        prepared = prepare(args.study, args.release, args.root, args.output, args.project)
        print(prepared.model_dump_json(indent=2), flush=True)
        return
    drain = Event()
    signal.signal(signal.SIGUSR1, lambda *_: drain.set())
    value = run(
        args.study, args.release, args.root, args.output, args.project, drain, args.existing
    )
    print(value.model_dump_json(indent=2), flush=True)
    raise SystemExit(0 if value.complete else 2)


if __name__ == "__main__":
    main()
