# @feature experiments
# @spec docs/features/experiments.md
# @boundary Fake batches exercise the operational slice without model or Nexus calls.
import json
from collections.abc import Callable, Mapping
from pathlib import Path
from shutil import copytree
from threading import Event
from time import monotonic

import pytest

from langbench.catalog.store import Catalog
from langbench.experiments.batch import BatchControl, BatchResult, BoundAttempt
from langbench.experiments.plan import ExperimentConfig, freeze
from langbench.experiments.runner import AttemptResult
from langbench.providers.api import ModelConfig
from scripts import source_control_run as frozen
from scripts.domain_run import RuntimeLease


def test_slice_preserves_api_checkpoint_terminal_error_and_original_closure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from scripts import source_control_slice as driver

    catalog_root = tmp_path / "frozen/catalogs/fixture"
    copytree(Path("tasks/ledger"), catalog_root / "ledger")
    catalog = Catalog(catalog_root)
    module_path = tmp_path / "frozen/scripts/source_control_run.py"
    module_path.parent.mkdir(parents=True)
    module_path.write_text("frozen controller\n")
    monkeypatch.setattr(frozen, "__file__", str(module_path))
    root = tmp_path / "project/results/study"
    root.mkdir(parents=True)
    arms = {}
    for transport in ("haiku", "openrouter"):
        model = ModelConfig.model_validate(
            {
                "provider": "claude-cli",
                "model": "haiku",
                "reasoning_effort": "medium",
                "claude_cli": {"version": "test", "sha256": "a" * 64},
            }
            if transport == "haiku"
            else {"provider": "responses", "model": "api"}
        )
        plan = freeze(
            ExperimentConfig(
                name="slice-" + transport,
                interaction="workspace-edit",
                models={"model": model},
                repetitions=3,
                variants=("ledger/python/descriptive",),
            ),
            catalog,
            "sha256:fixture",
        )
        path = root / transport
        path.mkdir()
        plan_path = path / "plan.json"
        plan_path.write_text(plan.model_dump_json())
        arm = frozen.Arm(
            label=transport,
            population="cs-existing",
            transport=transport,
            plan=plan_path,
            output=path,
            definition=path / "attempts/_definition/nexus-plan.json",
        )
        arms[transport] = frozen.LoadedArm(arm, plan, catalog)
    runtime = root / "runtime.json"
    runtime.write_text(
        RuntimeLease(image="fixture", lease_name="test", lease_id="test").model_dump_json()
    )
    study = frozen.Study(
        catalog=catalog.root,
        arms=tuple(a.spec for a in arms.values()),
        baseline=root / "baseline.json",
        runtime=runtime,
    )
    study_path = root / "study.json"
    study_path.write_text(study.model_dump_json())
    release = root / "release.json"
    release.write_text("{}")
    monkeypatch.setattr(frozen, "load_release", lambda *_: (study, arms))
    monkeypatch.setattr(driver, "_access", lambda *_: ())
    monkeypatch.setattr(driver, "check_runtime", lambda *_: None)
    api = arms["openrouter"]
    checkpoint = api.spec.output / "attempts" / api.plan.attempts[0].id / "pending-state.json"
    checkpoint.parent.mkdir(parents=True)
    checkpoint.write_text("saved API context\n")
    haiku = arms["haiku"]
    terminal = haiku.plan.attempts[0]

    def result(job: BoundAttempt, status: str = "completed") -> AttemptResult:
        value = AttemptResult.model_validate(
            {
                "attempt": job.attempt.model_dump(),
                "started_at": "2026-11-24T00:00:00Z",
                "image": job.plan.image,
                "catalog_digest": job.plan.catalog_digest,
                "harness_digest": job.plan.harness_digest,
                "prompt_digest": "test",
                "source_digest": None,
                "status": status,
                "error": None,
                "turns": [],
                "tool_calls": 0,
                "implementation_seconds": 0,
                "grade": None,
                "total_tokens": None,
                "cost_usd": None,
            }
        )
        job.destination.mkdir(parents=True)
        (job.destination / "result.json").write_text(value.model_dump_json())
        return value

    old_job = BoundAttempt(
        haiku.plan, terminal, catalog, haiku.spec.output / "attempts" / terminal.id
    )
    result(old_job, "provider_error")
    (old_job.destination / "nexus-record.json").write_text('{"run_id":"old"}')
    original = root / "DRIVER-CLOSED.json"
    original.write_text(
        frozen.Closure(
            study_sha256=frozen.sha(study_path),
            release_sha256=frozen.sha(release),
            controller_sha256=frozen.sha(module_path),
            finished_at="2026-11-24T00:00:00Z",
            scheduled=6,
            recorded=1,
            pending=5,
            archived=1,
            drained=False,
            errors=("previous stop",),
            spend_stop=None,
            key_usage_delta_usd=None,
            arms={},
            complete=False,
        ).model_dump_json()
    )
    old_bytes = original.read_bytes()
    checkpoint_bytes = checkpoint.read_bytes()
    admitted = []
    published = []
    drain = Event()
    first = True

    def archive(job: BoundAttempt, value: AttemptResult, project: Path) -> None:
        assert project == tmp_path / "project"
        published.append(value.attempt.id)
        (job.destination / "nexus-record.json").write_text('{"run_id":"new"}')

    def batch(
        jobs: tuple[BoundAttempt, ...],
        workers: int,
        credentials: Mapping[str, str],
        callback: Callable[[BoundAttempt, AttemptResult], None],
        control: BatchControl,
    ) -> BatchResult:
        assert workers == 8 and credentials == {}
        accepted = []
        for job in jobs:
            if control.stopped:
                break
            assert (
                job.attempt.id != terminal.id
                and job.plan.config.models[job.attempt.model].provider == "claude-cli"
            )
            admitted.append(job.attempt.id)
            value = result(job)
            callback(job, value)
            accepted.append(value)
            if first:
                drain.set()
                deadline = monotonic() + 5
                while not control.stopped and monotonic() < deadline:
                    drain.wait(0.001)
                assert control.stopped
        return BatchResult(
            results=tuple(accepted), stopped_reason=None, pending=len(jobs) - len(accepted)
        )

    monkeypatch.setattr(driver, "_archive", archive)
    monkeypatch.setattr(driver, "run_bound_batch", batch)
    output = root / "recovery-001/haiku-pristine"
    prepared = driver.prepare(study_path, release, root, output, tmp_path / "project")
    assert len(prepared.selection) == 2 and not admitted and not published
    one = driver.run(study_path, release, root, output, tmp_path / "project", drain, "resume")
    assert one.selected_scheduled == 2 and one.selected_recorded == 1 and not one.complete
    first = False
    drain.clear()
    two = driver.run(study_path, release, root, output, tmp_path / "project", drain, "resume")
    assert two.complete and two.selected_recorded == two.selected_archived == 2
    assert len(admitted) == len(set(admitted)) == len(published) == 2
    assert terminal.id not in admitted
    assert original.read_bytes() == old_bytes and checkpoint.read_bytes() == checkpoint_bytes
    manifest = json.loads((output / "operation.json").read_text())
    assert len(manifest["selection"]) == 2 and len(manifest["api_checkpoint_files"]) == 1
    assert (output / "slice-002-closed.json").is_file()


def test_existing_controller_lock_blocks_before_release_or_preflight(tmp_path: Path) -> None:
    import fcntl

    from scripts import source_control_slice as driver

    root = tmp_path / "study"
    root.mkdir()
    with (root / "controller.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(ValueError, match="original study lock"):
            driver.prepare(
                root / "missing-study",
                root / "missing-release",
                root,
                root / "recovery/haiku",
                tmp_path,
            )
