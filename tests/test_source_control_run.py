# @feature experiments
# @spec docs/features/experiments.md
# @boundary Synthetic bound attempts exercise transport scheduling without provider calls.
from collections.abc import Callable, Mapping
from pathlib import Path
from threading import Event
from time import monotonic

import pytest

from langbench.catalog.store import Catalog
from langbench.experiments.batch import BatchControl, BatchResult, BoundAttempt
from langbench.experiments.plan import ExperimentConfig, Plan, freeze
from langbench.experiments.runner import AttemptResult
from langbench.providers.api import ModelConfig
from scripts import source_control_run as driver
from scripts.domain_run import RuntimeLease
from scripts.source_control_matrix import TRANSPORTS
from scripts.source_control_run import Arm, LoadedArm, interleaved_jobs


def test_transport_interleave_keeps_all_conditions_and_plan_order(tmp_path: Path) -> None:
    catalog = Catalog(Path("tasks"))
    arms = {}
    for label in ("cs-existing-raw-haiku", "cs-existing-checked-haiku"):
        plan = freeze(
            ExperimentConfig(
                name=label,
                models={"fake": ModelConfig(provider="responses", model="fake")},
                repetitions=2,
                variants=("ledger/python/descriptive",),
            ),
            catalog,
            "sha256:fixture",
        )
        spec = Arm(
            label=label,
            population="cs-existing",
            transport="haiku",
            plan=tmp_path / label / "plan.json",
            output=tmp_path / label,
            definition=tmp_path / label / "attempts/_definition/nexus-plan.json",
        )
        arms[label] = LoadedArm(spec, plan, catalog)
    jobs = interleaved_jobs(arms, "haiku", "resume")
    assert [job.plan.config.name for job in jobs] == list(arms) * 2
    assert len({job.attempt.id for job in jobs}) == 4


def test_drain_archives_admitted_work_then_resume_skips_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    catalog = Catalog(Path("tasks"))
    arms = {}
    for label in ("cs-existing-raw-haiku", "cs-existing-checked-haiku"):
        plan = freeze(
            ExperimentConfig(
                name=label,
                models={"fake": ModelConfig(provider="responses", model="fake")},
                repetitions=2,
                variants=("ledger/python/descriptive",),
            ),
            catalog,
            "sha256:fixture",
        )
        output = tmp_path / label
        spec = Arm(
            label=label,
            population="cs-existing",
            transport="haiku",
            plan=output / "plan.json",
            output=output,
            definition=output / "attempts/_definition/nexus-plan.json",
        )
        arms[label] = LoadedArm(spec, plan, catalog)
    runtime = tmp_path / "runtime.json"
    runtime.write_text(
        RuntimeLease(image="fixture", lease_name="test", lease_id="test").model_dump_json()
    )
    study = driver.Study(
        catalog=catalog.root,
        arms=tuple(a.spec for a in arms.values()),
        baseline=tmp_path / "baseline.json",
        runtime=runtime,
    )
    study_path, release_path = tmp_path / "study.json", tmp_path / "release.json"
    study_path.write_text(study.model_dump_json())
    release_path.write_text("{}")
    monkeypatch.setattr(driver, "load_release", lambda *_: (study, arms))
    monkeypatch.setattr(driver, "_access", lambda *_: ())
    monkeypatch.setattr(driver, "check_runtime", lambda *_: None)
    published = []

    def publish(plan: Plan, destination: Path, *_: object) -> str:
        published.append(destination.name)
        return "recorded-" + destination.name

    monkeypatch.setattr(driver, "publish_registered_attempt", publish)
    drain = Event()
    admitted = []
    first_session = True

    def batch(
        jobs: tuple[BoundAttempt, ...],
        workers: int,
        credentials: Mapping[str, str],
        on_result: Callable[[BoundAttempt, AttemptResult], None],
        control: BatchControl,
    ) -> BatchResult:
        assert workers == 8
        results = []
        for job in jobs:
            if control.stopped:
                break
            admitted.append(job.attempt.id)
            result = AttemptResult(
                attempt=job.attempt,
                started_at="2026-11-22T00:00:00Z",
                image=job.plan.image,
                catalog_digest=job.plan.catalog_digest,
                harness_digest=job.plan.harness_digest,
                prompt_digest="fixture",
                source_digest=None,
                status="completed",
                error=None,
                turns=(),
                tool_calls=0,
                implementation_seconds=0,
                grade=None,
                total_tokens=None,
                cost_usd=None,
            )
            job.destination.mkdir(parents=True)
            (job.destination / "result.json").write_text(result.model_dump_json())
            on_result(job, result)
            results.append(result)
            if first_session:
                drain.set()
                deadline = monotonic() + 5
                while not control.stopped and monotonic() < deadline:
                    drain.wait(0.001)
                assert control.stopped
        return BatchResult(
            results=tuple(results), pending=len(jobs) - len(results), stopped_reason=None
        )

    monkeypatch.setattr(driver, "run_bound_batch", batch)
    jobs = {
        transport: driver.interleaved_jobs(arms, transport, "reject") for transport in TRANSPORTS
    }
    first_id = jobs["haiku"][0].attempt.id
    selected = driver.select_jobs(jobs, arms, (first_id,))
    assert [job.attempt.id for job in selected["haiku"]] == [first_id]
    with pytest.raises(ValueError, match="duplicate or unknown"):
        driver.select_jobs(jobs, arms, (first_id, first_id))
    with pytest.raises(ValueError, match="duplicate or unknown"):
        driver.select_jobs(jobs, arms, ("unknown",))
    first = driver.run(study_path, release_path, tmp_path, "reject", drain)
    assert first.drained and first.recorded == first.archived == 1 and first.pending == 3
    assert first.all_invocations_closed and not first.complete
    first_session = False
    drain.clear()
    final = driver.run(study_path, release_path, tmp_path, "resume", drain)
    assert final.complete and final.recorded == final.archived == 4 and final.pending == 0
    assert len(admitted) == len(set(admitted)) == len(published) == 4
    assert (tmp_path / "controller-002-closed.json").is_file()
