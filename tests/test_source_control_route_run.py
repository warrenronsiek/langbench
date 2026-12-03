# @feature experiments
# @spec docs/features/experiments.md
# @boundary Synthetic route collectors never call providers or execute candidates.
from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event

import pytest

from langbench.catalog.store import Catalog
from langbench.experiments import batch as batch_module
from langbench.experiments.batch import BatchControl, BatchResult, BoundAttempt
from langbench.experiments.plan import ExperimentConfig, freeze
from langbench.experiments.runner import AttemptResult
from langbench.providers.api import ModelConfig, OpenRouterRouting, RecoveryPolicy
from scripts import source_control_run as controller


def jobs(root: Path) -> tuple[BoundAttempt, ...]:
    catalog = Catalog(Path("tasks"))
    models = {
        label: ModelConfig(
            provider="responses",
            model=label,
            endpoint="https://openrouter.ai/api/v1/responses",
            openrouter=OpenRouterRouting(only=(pin,)),
            recovery=RecoveryPolicy(),
        )
        for label, pin in (
            ("qwen14", "deepinfra/fp8"),
            ("qwen32", "deepinfra/fp8"),
            ("deepseek", "siliconflow/fp8"),
            ("mistral", "venice/fp8"),
        )
    }
    plan = freeze(
        ExperimentConfig(
            name="route-fixture",
            models=models,
            variants=("ledger/python/descriptive",),
            repetitions=2,
        ),
        catalog,
        "sha256:fixture",
    )
    return tuple(
        BoundAttempt(plan, attempt, catalog, root / attempt.id) for attempt in plan.attempts
    )


def result(job: BoundAttempt, status: str = "completed") -> AttemptResult:
    return AttemptResult.model_validate(
        dict(
            attempt=job.attempt,
            started_at="2026-11-25T00:00:00Z",
            image=job.plan.image,
            catalog_digest=job.plan.catalog_digest,
            harness_digest=job.plan.harness_digest,
            prompt_digest="fixture",
            source_digest=None,
            status=status,
            error=None,
            turns=(),
            tool_calls=0,
            implementation_seconds=0,
            grade=None,
            total_tokens=None,
            cost_usd=None,
        )
    )


def test_unaffected_route_finishes_while_other_route_is_held(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from scripts import source_control_route_run as route

    selected = jobs(tmp_path)
    held, release, unaffected = Event(), Event(), Event()
    gate = BatchControl()
    gate.open_admissions()
    seen: list[tuple[str, ...]] = []
    callbacks: list[str] = []

    def batch(
        queue: tuple[BoundAttempt, ...],
        workers: int,
        credentials: Mapping[str, str],
        callback: Callable[[BoundAttempt, AttemptResult], None],
        control: BatchControl | None = None,
    ) -> BatchResult:
        assert workers == 2 and control is gate
        assert credentials == {"OPENROUTER_API_KEY": "fixture"}
        seen.append(tuple(job.attempt.id for job in queue))
        if queue[0].attempt.model.startswith("qwen"):
            held.set()
            assert release.wait(3)
        else:
            assert held.wait(3)
        for job in queue:
            callback(job, result(job))
        return BatchResult(
            results=tuple(result(job) for job in queue), stopped_reason=None, pending=0
        )

    def collect(job: BoundAttempt, _: AttemptResult) -> None:
        callbacks.append(job.attempt.id)
        if job.attempt.model == "mistral":
            unaffected.set()

    monkeypatch.setattr(route, "_base_batch", batch)
    with ThreadPoolExecutor(max_workers=1) as pool:
        running = pool.submit(
            route.route_batch, selected, 8, {"OPENROUTER_API_KEY": "fixture"}, collect, gate
        )
        try:
            assert unaffected.wait(2), "unaffected provider was blocked behind held route"
            assert not running.done()
        finally:
            release.set()
        outcome = running.result(timeout=3)
    expected = route.route_queues(selected)
    assert set(seen) == {tuple(job.attempt.id for job in queue) for queue in expected.values()}
    assert len(expected) == 3
    assert len(callbacks) == len(selected) == len(set(callbacks))
    assert tuple(r.attempt.id for r in outcome.results) == tuple(j.attempt.id for j in selected)
    assert outcome.pending == 0 and outcome.stopped_reason is None


def test_terminal_route_error_drains_all_queues_and_keeps_callbacks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from scripts import source_control_route_run as route

    selected = jobs(tmp_path)
    gate = BatchControl()
    gate.open_admissions()
    callbacks = []

    def batch(
        queue: tuple[BoundAttempt, ...],
        workers: int,
        credentials: Mapping[str, str],
        callback: Callable[[BoundAttempt, AttemptResult], None],
        control: BatchControl | None = None,
    ) -> BatchResult:
        assert control is gate
        if queue[0].attempt.model.startswith("qwen"):
            failed = result(queue[0], "provider_error")
            callback(queue[0], failed)
            assert gate.stopped
            return BatchResult(
                results=(failed,), stopped_reason="provider_error", pending=len(queue) - 1
            )
        assert gate._stopped.wait(3)
        return BatchResult(results=(), stopped_reason=None, pending=len(queue))

    monkeypatch.setattr(route, "_base_batch", batch)
    outcome = route.route_batch(
        selected, 8, {}, lambda job, _: callbacks.append(job.attempt.id), gate
    )
    assert gate.stopped
    assert len(callbacks) == 1
    assert outcome.pending == len(selected) - 1
    assert outcome.stopped_reason == "provider_error"


def test_exception_still_collects_other_admitted_route_results(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from scripts import source_control_route_run as route

    selected = jobs(tmp_path)
    gate = BatchControl()
    gate.open_admissions()
    callbacks = []

    def batch(
        queue: tuple[BoundAttempt, ...],
        workers: int,
        credentials: Mapping[str, str],
        callback: Callable[[BoundAttempt, AttemptResult], None],
        control: BatchControl | None = None,
    ) -> BatchResult:
        if queue[0].attempt.model.startswith("qwen"):
            raise RuntimeError("fixture failure")
        for job in queue:
            callback(job, result(job))
        return BatchResult(
            results=tuple(result(job) for job in queue), stopped_reason=None, pending=0
        )

    monkeypatch.setattr(route, "_base_batch", batch)
    with pytest.raises(RuntimeError, match="fixture failure"):
        route.route_batch(selected, 8, {}, lambda job, _: callbacks.append(job.attempt.id), gate)
    assert gate.stopped
    assert set(callbacks) == {
        j.attempt.id for j in selected if not j.attempt.model.startswith("qwen")
    }


def test_prepare_preserves_old_failed_closure_but_requires_clean_latest_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from scripts import source_control_route_run as route

    selected = jobs(tmp_path / "attempts")
    study, release = tmp_path / "study.json", tmp_path / "release.json"
    study.write_text("{}")
    release.write_text("{}")
    monkeypatch.setattr(controller, "load_release", lambda *_: (None, {}))
    monkeypatch.setattr(
        controller,
        "interleaved_jobs",
        lambda _, transport, __: selected if transport == "openrouter" else (),
    )
    for number, errors in ((1, ("historical provider interruption",)), (2, ())):
        (tmp_path / f"controller-{number:03}-start.json").write_text("{}")
        closure = controller.Closure(
            study_sha256="a" * 64,
            release_sha256="b" * 64,
            controller_sha256="c" * 64,
            finished_at="2026-11-25T00:00:00Z",
            scheduled=0,
            recorded=0,
            pending=0,
            archived=0,
            drained=True,
            errors=errors,
            spend_stop=None,
            key_usage_delta_usd=None,
            arms={},
            complete=False,
        )
        (tmp_path / f"controller-{number:03}-closed.json").write_text(closure.model_dump_json())
    operation = route.prepare(study, release, tmp_path, tmp_path / "schedule")
    assert len(operation.predecessors) == 4
    assert operation.queues == route.queue_records(selected)
    assert operation.maximum_case_workers == 6
    assert operation.selection.path.read_text().count('"') == len(selected) * 2


def test_run_binds_admission_and_restores_original_controller_after_exception(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from scripts import source_control_route_run as route

    selected = jobs(tmp_path / "attempts")
    study, release = tmp_path / "study.json", tmp_path / "release.json"
    selection, proof = tmp_path / "selection.json", tmp_path / "publication.json"
    for path in (study, release, selection, proof):
        path.write_text("{}")
    operation = route.Operation(
        prepared_at="2026-11-25T00:00:00Z",
        study=route.Binding.capture(study),
        release=route.Binding.capture(release),
        controller=route.Binding.capture(Path(controller.__file__)),
        base_batch=route.Binding.capture(Path(batch_module.__file__)),
        wrapper=route.Binding.capture(Path(route.__file__)),
        predecessors=(),
        selection=route.Binding.capture(selection),
        output=tmp_path,
        queues=route.queue_records(selected),
    )
    operation_path, admission_path = tmp_path / "operation.json", tmp_path / "admission.json"
    operation_path.write_text(operation.model_dump_json())
    admission = route.Admission(
        passed=True,
        operation_sha256=controller.sha(operation_path),
        nexus_verification=route.Binding.capture(proof),
    )
    admission_path.write_text(admission.model_dump_json())
    original = controller.run_bound_batch  # type: ignore[attr-defined]
    calls = []

    def run(*_: object) -> None:
        calls.append("run")
        assert controller.run_bound_batch is not original  # type: ignore[attr-defined]
        raise RuntimeError("synthetic closure failure")

    monkeypatch.setattr(controller, "load_release", lambda *_: (None, {}))
    monkeypatch.setattr(controller, "run", run)
    proof.write_text("changed")
    with pytest.raises(ValueError, match="Scheduling input changed"):
        route.run(operation_path, admission_path, Event())
    assert calls == []
    proof.write_text("{}")
    with pytest.raises(RuntimeError, match="synthetic closure failure"):
        route.run(operation_path, admission_path, Event())
    assert calls == ["run"]
    assert controller.run_bound_batch is original  # type: ignore[attr-defined]
    closure = route.SchedulingClosure.model_validate_json(
        (tmp_path / "scheduling-closed.json").read_bytes()
    )
    assert closure.error == "RuntimeError: synthetic closure failure"
