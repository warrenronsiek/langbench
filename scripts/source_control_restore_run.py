# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint prepare
# @entrypoint run
# @boundary A sealed operational manifest gates original-ID recovery under the existing spend guard.
"""Prepare eight checkpoint copies, then explicitly recover them after credit and lock admission."""

import argparse
import fcntl
import json
import os
import signal
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from contextlib import contextmanager
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from shutil import copytree
from threading import Event

import httpx
from pydantic import BaseModel, Field

from langbench.catalog.models import Record
from langbench.cli import _access, _save_new
from langbench.experiments import runner
from langbench.experiments.batch import BatchControl, BoundAttempt, run_bound_batch
from langbench.experiments.continuation import FileBinding
from langbench.experiments.restoration import RestorationFile
from langbench.experiments.runner import AttemptResult
from langbench.history.registered import publish_registered_attempt
from langbench.providers.api import ModelConfig, ProviderResumeState, Purpose
from langbench.providers.session import Session, create_session
from scripts import source_control_restore
from scripts.domain_run import Baseline, KeyMonitor, RuntimeLease, check_runtime
from scripts.feedback_run import watch_spending
from scripts.source_control_restore import (
    CheckpointBinding,
    CheckpointManifest,
    WorkspaceRestoration,
    WorkspaceResumeSession,
    load_workspace_restoration,
)
from scripts.source_control_run import Closure, load_release, sha


class OriginalCheckpoint(Record):
    arm: str
    original_directory: Path
    retired_directory: Path
    binding: CheckpointBinding


class PreparedRecovery(Record):
    study: FileBinding
    release: FileBinding
    parent_closure: FileBinding
    checkpoint_manifest: FileBinding
    root: Path
    output: Path
    helper_sha256: str
    driver_sha256: str
    originals: tuple[OriginalCheckpoint, ...] = Field(min_length=8, max_length=8)


def inventory(directory: Path) -> tuple[RestorationFile, ...]:
    paths = tuple(sorted(directory.rglob("*")))
    if directory.is_symlink() or any(path.is_symlink() for path in paths):
        raise ValueError("Symlink checkpoint evidence is unsupported")
    return tuple(
        RestorationFile(
            path=str(path.relative_to(directory)), sha256=sha(path), bytes=path.stat().st_size
        )
        for path in paths
        if path.is_file()
    )


def verify_originals(prepared: PreparedRecovery) -> None:
    for original in prepared.originals:
        if (
            not original.original_directory.is_dir()
            or inventory(original.original_directory) != original.binding.files
            or original.retired_directory.exists()
            or (original.original_directory / "result.json").exists()
        ):
            raise ValueError("An original checkpoint changed or its retirement path already exists")


def reinstate_unstarted(prepared: PreparedRecovery) -> tuple[str, ...]:
    """Keep absent canonical slots checkpointed after admission stops; never replace new work."""
    reinstated = []
    for original in prepared.originals:
        if original.original_directory.exists():
            continue
        if inventory(original.retired_directory) != original.binding.files:
            raise ValueError("Retired checkpoint differs before canonical reinstatement")
        copytree(original.retired_directory, original.original_directory)
        if inventory(original.original_directory) != original.binding.files:
            raise ValueError("Reinstated canonical checkpoint differs from its exact original")
        reinstated.append(original.binding.attempt_id)
    return tuple(reinstated)


def prepare(study: Path, release: Path, parent_closure: Path, root: Path, output: Path) -> Path:
    root, output = root.resolve(), output.resolve()
    _, arms = load_release(study, release, root)
    closed = Closure.model_validate_json(parent_closure.read_bytes())
    if not closed.all_invocations_closed:
        raise ValueError("The source controller session is not closed")
    if (output / "api-prepared.json").exists() or (output / "api-checkpoints").exists():
        raise ValueError("Recovery preparation already exists; preserve it unchanged")
    selected = [
        (arm, identifier)
        for arm in arms.values()
        if arm.spec.transport == "openrouter"
        for identifier in closed.arms[arm.spec.label].partial_attempts
    ]
    if len(selected) != 8 or len({identifier for _, identifier in selected}) != 8:
        raise ValueError("Exactly eight distinct OpenRouter checkpoints are required")
    originals = []
    for arm, identifier in selected:
        source = arm.spec.output / "attempts" / identifier
        files = inventory(source)
        target = output / "api-checkpoints" / identifier
        copytree(source, target)
        if inventory(source) != files or inventory(target) != files:
            raise ValueError("Checkpoint changed during the sealed copy")
        binding = CheckpointBinding(
            plan=arm.spec.plan,
            plan_sha256=sha(arm.spec.plan),
            parent_directory=target,
            attempt_id=identifier,
            files=files,
        )
        originals.append(
            OriginalCheckpoint(
                arm=arm.spec.label,
                original_directory=source,
                retired_directory=output / "api-retired-originals" / identifier,
                binding=binding,
            )
        )
    manifest = CheckpointManifest(
        base_harness_digest=selected[0][0].plan.harness_digest,
        adapter_sha256=sha(Path(source_control_restore.__file__)),
        checkpoints=tuple(o.binding for o in originals),
    )
    manifest_path = output / "api-checkpoint-manifest.json"
    _save_new(manifest_path, manifest.model_dump_json(indent=2))
    manifest_binding = FileBinding.capture(manifest_path)
    for original in originals:
        load_workspace_restoration(original.binding, arms[original.arm].catalog, manifest_binding)
    prepared = PreparedRecovery(
        study=FileBinding.capture(study),
        release=FileBinding.capture(release),
        parent_closure=FileBinding.capture(parent_closure),
        checkpoint_manifest=manifest_binding,
        root=root,
        output=output,
        helper_sha256=manifest.adapter_sha256,
        driver_sha256=sha(Path(__file__)),
        originals=tuple(originals),
    )
    destination = output / "api-prepared.json"
    _save_new(destination, prepared.model_dump_json(indent=2))
    return destination


class CreditData(BaseModel):
    total_credits: Decimal
    total_usage: Decimal


class CreditReply(BaseModel):
    data: CreditData


def verify_credit(client: httpx.Client, key: str, output: Path) -> Decimal:
    response = client.get(
        "https://openrouter.ai/api/v1/credits", headers={"Authorization": "Bearer " + key}
    )
    response.raise_for_status()
    data = CreditReply.model_validate_json(response.content).data
    remaining = data.total_credits - data.total_usage
    (output / "api-credit-admission.json").write_text(
        json.dumps(
            dict(
                checked_at=datetime.now(UTC).isoformat(),
                total_credits=str(data.total_credits),
                total_usage=str(data.total_usage),
                remaining_usd=str(remaining),
            ),
            indent=2,
        )
        + "\n"
    )
    if remaining <= 0:
        raise ValueError("Account credits are exhausted; no checkpoint was relocated")
    return remaining


@contextmanager
def session_adapter(jobs: tuple[BoundAttempt, ...]) -> Iterator[None]:
    frozen = create_session
    namespace = vars(runner)
    if namespace["create_session"] is not frozen:
        raise ValueError("An unexpected runtime session factory is already installed")
    approved = {str((job.destination / "provider.json").resolve()): job for job in jobs}

    def factory(
        config: ModelConfig,
        api_key: str,
        client: httpx.Client,
        purpose: Purpose = Purpose.IMPLEMENT,
        trace_path: Path | None = None,
        resume: ProviderResumeState | None = None,
    ) -> Session:
        if resume is None:
            return create_session(config, api_key, client, purpose, trace_path, resume)
        job = approved.get(str(trace_path.resolve())) if trace_path is not None else None
        saved = job.restoration if job is not None else None
        if (
            job is None
            or not isinstance(saved, WorkspaceRestoration)
            or purpose != Purpose.EDIT_WORKSPACE
            or resume != saved.provider
            or config != job.plan.config.models[job.attempt.model]
        ):
            raise ValueError("Unapproved workspace restoration factory request")
        return WorkspaceResumeSession(
            config,
            api_key,
            client,
            resume,
            trace_path,
            saved.rejected_call_ids,
            max_reported_tokens=job.plan.config.budget.max_reported_tokens,
            buffered_response_index=saved.buffered_response_index,
        )

    namespace["create_session"] = factory
    try:
        yield
    finally:
        namespace["create_session"] = frozen


def archive(job: BoundAttempt, result: AttemptResult, project: Path) -> None:
    try:
        identifier = publish_registered_attempt(job.plan, job.destination, job.catalog, project)
        (job.destination / "nexus-record.json").write_text(
            json.dumps(dict(run_id=identifier)) + "\n"
        )
    except (OSError, RuntimeError, ValueError) as failure:
        (job.destination / "nexus-error.txt").write_text(str(failure))


def run(prepared_path: Path, project: Path, drain: Event) -> Path:
    prepared = PreparedRecovery.model_validate_json(prepared_path.read_bytes())
    if project.resolve() != prepared.root.parents[1]:
        raise ValueError("Nexus publication must use the original main project")
    with (prepared.root / "controller.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError(
                "Another controller owns the study; no checkpoint was relocated"
            ) from None
        if (prepared.output / "api-start.json").exists():
            raise ValueError(
                "This recovery invocation already started; preserve its outcomes and pending prefix"
            )
        for binding in (
            prepared.study,
            prepared.release,
            prepared.parent_closure,
            prepared.checkpoint_manifest,
        ):
            binding.read()
        if prepared.driver_sha256 != sha(Path(__file__)) or prepared.helper_sha256 != sha(
            Path(source_control_restore.__file__)
        ):
            raise ValueError("The approved operational source changed")
        study, arms = load_release(prepared.study.path, prepared.release.path, prepared.root)
        verify_originals(prepared)
        jobs = tuple(
            BoundAttempt(
                arms[o.arm].plan,
                next(a for a in arms[o.arm].plan.attempts if a.id == o.binding.attempt_id),
                arms[o.arm].catalog,
                o.original_directory,
                load_workspace_restoration(
                    o.binding, arms[o.arm].catalog, prepared.checkpoint_manifest
                ),
            )
            for o in prepared.originals
        )
        key = os.environ.get("OPENROUTER_API_KEY", "")
        if not key:
            raise ValueError("OpenRouter credential is unavailable")
        if any(check.state != "ready" for check in _access(jobs[0].plan)):
            raise ValueError("Provider metadata preflight failed before relocation")
        check_runtime(RuntimeLease.model_validate_json(study.runtime.read_bytes()), prepared.root)
        with httpx.Client(timeout=30) as client:
            verify_credit(client, key, prepared.output)
            baseline = Baseline.model_validate_json(study.baseline.read_bytes())
            monitor = KeyMonitor(baseline.key_usage_usd, client, key, prepared.root)
            delta = monitor.observe()
            if delta is None or delta >= study.spend_limit_usd:
                raise ValueError("Original spend guard has no verified admission room")
            verify_originals(prepared)
            _save_new(
                prepared.output / "api-start.json",
                json.dumps(
                    dict(
                        started_at=datetime.now(UTC).isoformat(),
                        prepared_sha256=sha(prepared_path),
                        manifest_sha256=prepared.checkpoint_manifest.sha256,
                        helper_sha256=prepared.helper_sha256,
                        driver_sha256=prepared.driver_sha256,
                        attempt_ids=[job.attempt.id for job in jobs],
                        spend_limit_usd=str(study.spend_limit_usd),
                    ),
                    indent=2,
                ),
            )
            moves = []
            failures: list[str] = []
            spend_stop = None
            control = BatchControl()
            control.open_admissions()
            done, interrupted = Event(), Event()
            try:
                for original in prepared.originals:
                    original.retired_directory.parent.mkdir(parents=True, exist_ok=True)
                    original.original_directory.rename(original.retired_directory)
                    moves.append(
                        dict(
                            original=str(original.original_directory),
                            retired=str(original.retired_directory),
                        )
                    )
                    (prepared.output / "api-moves.json").write_text(
                        json.dumps(moves, indent=2) + "\n"
                    )
                with session_adapter(jobs), ThreadPoolExecutor(max_workers=2) as pool:
                    spending = pool.submit(
                        watch_spending, monitor, control, study.spend_limit_usd, done, interrupted
                    )
                    future = pool.submit(
                        run_bound_batch,
                        jobs,
                        8,
                        {"OPENROUTER_API_KEY": key},
                        lambda job, result: archive(job, result, project),
                        control,
                    )
                    try:
                        while True:
                            if drain.is_set():
                                control.drain()
                            try:
                                outcome = future.result(timeout=0.5)
                                break
                            except TimeoutError:
                                continue
                        if outcome.stopped_reason:
                            failures.append(outcome.stopped_reason)
                    except BaseException as failure:
                        control.cancel()
                        interrupted.set()
                        failures.append(type(failure).__name__ + ": " + str(failure))
                    finally:
                        done.set()
                        spend_stop = spending.result()
            except Exception as failure:
                failures.append(type(failure).__name__ + ": " + str(failure))
            finally:
                reinstated = reinstate_unstarted(prepared)
                rows = []
                for job in jobs:
                    path = job.destination / "result.json"
                    if path.exists():
                        result = AttemptResult.model_validate_json(path.read_bytes())
                        if not (job.destination / "nexus-record.json").exists():
                            archive(job, result, project)
                        rows.append(result)
                archived = sum((job.destination / "nexus-record.json").exists() for job in jobs)
                partial = [
                    job.attempt.id
                    for job in jobs
                    if (job.destination / "pending-state.json").exists()
                ]
                closure = prepared.output / "api-closed.json"
                _save_new(
                    closure,
                    json.dumps(
                        dict(
                            finished_at=datetime.now(UTC).isoformat(),
                            scheduled=8,
                            recorded=len(rows),
                            pending=8 - len(rows),
                            archived=archived,
                            partial_attempts=partial,
                            reinstated_attempt_ids=reinstated,
                            errors=failures,
                            spend_stop=spend_stop,
                            all_invocations_closed=True,
                            complete=len(rows) == archived == 8
                            and not partial
                            and not failures
                            and spend_stop is None,
                            prepared_sha256=sha(prepared_path),
                            manifest_sha256=prepared.checkpoint_manifest.sha256,
                        ),
                        indent=2,
                    ),
                )
            return closure


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="operation", required=True)
    preparation = commands.add_parser("prepare")
    for name in ("study", "release", "parent-closure", "root", "output"):
        preparation.add_argument("--" + name, type=Path, required=True)
    launch = commands.add_parser("run")
    launch.add_argument("--prepared", type=Path, required=True)
    launch.add_argument("--project", type=Path, required=True)
    args = parser.parse_args()
    if args.operation == "prepare":
        print(prepare(args.study, args.release, args.parent_closure, args.root, args.output))
    else:
        drain = Event()
        signal.signal(signal.SIGUSR1, lambda *_: drain.set())
        print(run(args.prepared, args.project, drain))


if __name__ == "__main__":
    main()
