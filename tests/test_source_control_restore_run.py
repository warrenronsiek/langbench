# @feature experiments
# @spec docs/features/experiments.md
# @boundary Sealed synthetic checkpoints exercise the operational driver without model calls.
import json
from collections.abc import Callable, Mapping
from decimal import Decimal
from pathlib import Path
from shutil import copytree
from threading import Event

import httpx
import pytest
from source_control_restore_fixture import sealed_checkpoint

from langbench.cli import pending_attempts
from langbench.experiments import runner
from langbench.experiments.batch import BatchControl, BatchResult, BoundAttempt
from langbench.experiments.plan import Plan
from langbench.experiments.runner import AttemptResult
from langbench.providers.api import Purpose
from scripts import source_control_restore_run as driver
from scripts.source_control_restore import CheckpointManifest
from scripts.source_control_restore_run import PreparedRecovery, verify_originals
from scripts.source_control_run import Arm, Closure, LoadedArm, Progress, Study


@pytest.mark.parametrize("checked,empty", ((False, False), (True, False), (True, True)))
def test_originals_are_verified_before_any_relocation(
    tmp_path: Path, checked: bool, empty: bool
) -> None:
    binding, catalog, manifest = sealed_checkpoint(tmp_path, checked, empty)
    approved = CheckpointManifest.model_validate_json(manifest.read())
    prepared = PreparedRecovery.model_validate(
        dict(
            study=manifest,
            release=manifest,
            parent_closure=manifest,
            checkpoint_manifest=manifest,
            root=tmp_path,
            output=tmp_path / "recovery",
            helper_sha256=approved.adapter_sha256,
            driver_sha256="c" * 64,
            originals=[
                dict(
                    arm="test",
                    original_directory=b.parent_directory,
                    retired_directory=tmp_path / "retired" / b.attempt_id,
                    binding=b,
                )
                for b in approved.checkpoints
            ],
        )
    )
    before = {
        p: p.read_bytes()
        for b in approved.checkpoints
        for p in b.parent_directory.rglob("*")
        if p.is_file()
    }
    verify_originals(prepared)
    assert all(path.read_bytes() == contents for path, contents in before.items())
    (binding.parent_directory / "turns.json").write_text("[ ]")
    with pytest.raises(ValueError, match="original checkpoint"):
        verify_originals(prepared)


@pytest.mark.parametrize("checked,empty", ((False, False), (True, False), (True, True)))
@pytest.mark.parametrize("admitted", (0, 3, 8))
def test_prepare_copy_then_locked_scoped_run_retains_originals(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, checked: bool, empty: bool, admitted: int
) -> None:
    fixture = tmp_path / "fixture"
    fixture.mkdir()
    binding, catalog, approval = sealed_checkpoint(fixture, checked, empty)
    manifest = CheckpointManifest.model_validate_json(approval.read())
    plan = Plan.model_validate_json(binding.plan.read_bytes())
    project = tmp_path / "project"
    root = project / "results/run"
    root.mkdir(parents=True)
    arm_output = root / "arm"
    for saved in manifest.checkpoints:
        copytree(saved.parent_directory, arm_output / "attempts" / saved.attempt_id)
    spec = Arm(
        label="arm",
        population="cs-existing",
        transport="openrouter",
        plan=binding.plan,
        output=arm_output,
        definition=arm_output / "attempts/_definition/nexus-plan.json",
    )
    baseline = root / "baseline.json"
    baseline.write_text('{"key_usage_usd":"0.01301093"}')
    runtime = root / "runtime.json"
    runtime.write_text('{"image":"fixture","lease_name":"x","lease_id":"x"}')
    study = Study(catalog=catalog.root, arms=(spec,), baseline=baseline, runtime=runtime)
    study_path, release_path = root / "study.json", root / "release.json"
    study_path.write_text(study.model_dump_json())
    release_path.write_text("{}")
    old = root / "parent-closed.json"
    old.write_text(
        Closure(
            study_sha256="a" * 64,
            release_sha256="a" * 64,
            controller_sha256="a" * 64,
            finished_at="2026-11-24T00:00:00Z",
            scheduled=8,
            recorded=0,
            pending=8,
            archived=0,
            drained=False,
            errors=(),
            spend_stop=None,
            key_usage_delta_usd=None,
            complete=False,
            arms={
                "arm": Progress(
                    scheduled=8,
                    recorded=0,
                    pending=8,
                    archived=0,
                    partial_attempts=tuple(b.attempt_id for b in manifest.checkpoints),
                    statuses={},
                )
            },
        ).model_dump_json()
    )
    monkeypatch.setattr(
        driver, "load_release", lambda *_: (study, {"arm": LoadedArm(spec, plan, catalog)})
    )
    output = root / "recovery"
    prepared_path = driver.prepare(study_path, release_path, old, root, output)
    prepared = PreparedRecovery.model_validate_json(prepared_path.read_bytes())
    verify_originals(prepared)
    before = {
        p: p.read_bytes()
        for original in prepared.originals
        for p in original.original_directory.rglob("*")
        if p.is_file()
    }
    import fcntl

    with (root / "controller.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(ValueError, match="Another controller"):
            driver.run(prepared_path, project, Event())
    assert all(p.read_bytes() == data for p, data in before.items())
    monkeypatch.setenv("OPENROUTER_API_KEY", "synthetic-test-token")
    monkeypatch.setattr(driver, "_access", lambda *_: ())
    monkeypatch.setattr(driver, "check_runtime", lambda *_: None)

    def unfunded(*args: object) -> Decimal:
        raise ValueError("Account credits are exhausted")

    monkeypatch.setattr(driver, "verify_credit", unfunded)
    with pytest.raises(ValueError, match="credits are exhausted"):
        driver.run(prepared_path, project, Event())
    verify_originals(prepared)
    assert not (output / "api-start.json").exists()
    monkeypatch.setattr(driver, "verify_credit", lambda *_: Decimal("10"))

    class Monitor:
        def __init__(self, *args: object) -> None:
            pass

        def observe(self) -> Decimal:
            return Decimal("0")

    monkeypatch.setattr(driver, "KeyMonitor", Monitor)

    def watch(_m: object, _c: object, _limit: object, done: Event, _interrupted: Event) -> None:
        done.wait(10)

    monkeypatch.setattr(driver, "watch_spending", watch)
    archived = []

    def publish(_p: Plan, directory: Path, _c: object, scope: Path) -> str:
        assert scope == project
        archived.append(directory.name)
        return "stored-" + directory.name

    monkeypatch.setattr(driver, "publish_registered_attempt", publish)
    frozen = vars(runner)["create_session"]

    def batch(
        jobs: tuple[BoundAttempt, ...],
        workers: int,
        credentials: Mapping[str, str],
        callback: Callable[[BoundAttempt, AttemptResult], None],
        control: BatchControl,
    ) -> BatchResult:
        assert workers == 8 and len(jobs) == 8 and control.admitting
        results = []
        for job in jobs[:admitted]:
            assert job.restoration is not None and job.restoration.child_attempt == job.attempt
            assert not job.destination.exists()
            job.destination.mkdir()
            with httpx.Client(
                transport=httpx.MockTransport(lambda request: httpx.Response(500))
            ) as client:
                with pytest.raises(ValueError, match="Unapproved"):
                    vars(runner)["create_session"](
                        job.plan.config.models[job.attempt.model],
                        "",
                        client,
                        Purpose.EDIT_WORKSPACE,
                        trace_path=job.destination / "wrong.json",
                        resume=job.restoration.provider,
                    )
                session = vars(runner)["create_session"](
                    job.plan.config.models[job.attempt.model],
                    "",
                    client,
                    Purpose.EDIT_WORKSPACE,
                    trace_path=job.destination / "provider.json",
                    resume=job.restoration.provider,
                )
                session.close()
            if 0 < admitted < 8 and job is jobs[admitted - 1]:
                original = next(
                    o for o in prepared.originals if o.binding.attempt_id == job.attempt.id
                )
                checkpoint = json.loads(
                    (original.binding.parent_directory / "pending-state.json").read_bytes()
                )
                checkpoint["reason"] = "newer-live-checkpoint-must-survive"
                (job.destination / "pending-state.json").write_text(json.dumps(checkpoint))
                (job.destination / "newer-evidence.txt").write_text("preserve this new directory")
                continue
            result = AttemptResult(
                attempt=job.attempt,
                started_at="2026-11-24T01:00:00Z",
                image=job.plan.image,
                catalog_digest=job.plan.catalog_digest,
                harness_digest=job.plan.harness_digest,
                prompt_digest="test",
                source_digest=None,
                status="completed",
                error=None,
                turns=job.restoration.turns,
                tool_calls=len(job.restoration.tools),
                implementation_seconds=12,
                infrastructure_seconds=30,
                grade=None,
                total_tokens=None,
                cost_usd=None,
            )
            (job.destination / "result.json").write_text(result.model_dump_json())
            callback(job, result)
            results.append(result)
        if admitted < 8:
            control.drain()
        return BatchResult(results=tuple(results), stopped_reason=None, pending=8 - admitted)

    monkeypatch.setattr(driver, "run_bound_batch", batch)
    closure = json.loads(driver.run(prepared_path, project, Event()).read_bytes())
    completed = admitted - int(0 < admitted < 8)
    assert closure["complete"] == (admitted == 8)
    assert closure["recorded"] == closure["archived"] == completed
    assert len(archived) == len(set(archived)) == completed
    assert vars(runner)["create_session"] is frozen
    assert all(original.retired_directory.is_dir() for original in prepared.originals)
    assert all(original.original_directory.is_dir() for original in prepared.originals)
    reinstated = prepared.originals[admitted:]
    assert closure["reinstated_attempt_ids"] == [o.binding.attempt_id for o in reinstated]
    for original in reinstated:
        assert driver.inventory(original.original_directory) == original.binding.files
    if admitted < 8:
        with pytest.raises(ValueError, match="provider recovery is paused"):
            pending_attempts(plan, arm_output / "attempts", "resume")
    for original in prepared.originals[:completed]:
        assert (original.original_directory / "result.json").exists()
        assert not (original.original_directory / "pending-state.json").exists()
    if 0 < admitted < 8:
        newest = prepared.originals[admitted - 1].original_directory
        assert (
            json.loads((newest / "pending-state.json").read_bytes())["reason"]
            == "newer-live-checkpoint-must-survive"
        )
        assert (newest / "newer-evidence.txt").read_text() == "preserve this new directory"
    assert not (root / "DRIVER-CLOSED.json").exists()
    with pytest.raises(ValueError, match="already started"):
        driver.run(prepared_path, project, Event())
