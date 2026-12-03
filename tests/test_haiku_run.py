# @feature experiments
# @spec docs/features/experiments.md
"""The companion controller preserves origins and drains after active attempts."""

import hashlib
import json
from collections.abc import Callable, Mapping
from pathlib import Path
from threading import Barrier, Event, Lock
from typing import Literal

import pytest

from langbench.catalog.store import Catalog
from langbench.experiments.batch import BatchResult
from langbench.experiments.plan import Attempt, ExperimentConfig, Plan, freeze
from langbench.experiments.runner import AttemptResult
from scripts import haiku_run


def _save(plan: Plan, attempt: Attempt, directory: Path) -> AttemptResult:
    directory.mkdir(parents=True)
    result = AttemptResult(
        attempt=attempt,
        started_at="2026-11-22T00:00:00Z",
        image=plan.image,
        catalog_digest=plan.catalog_digest,
        harness_digest=plan.harness_digest,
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
    (directory / "result.json").write_text(result.model_dump_json())
    (directory / "nexus-record.json").write_text("{}")
    return result


def _inputs(
    tmp_path: Path,
    origin: Literal["primary", "override", "graded", "limit"],
    repetitions: int = 4,
) -> tuple[Catalog, dict[str, Path], Path]:
    catalog = Catalog(Path("tasks"))
    plans = {}
    arms: dict[str, object] = {}
    for arm, completion in (("raw", "model-stop"), ("checked", "compile-gated")):
        config = ExperimentConfig.model_validate(
            {
                "name": f"fixture-{arm}",
                "interaction": "workspace-edit",
                "completion": completion,
                "repetitions": repetitions,
                "parallelism": 1,
                "variants": ["ledger/python/descriptive"],
                "models": {
                    "fixture": {
                        "provider": "claude-cli",
                        "model": "fixture",
                        "reasoning_effort": "medium",
                        "claude_cli": {"version": "fixture", "sha256": "a" * 64},
                    }
                },
            }
        )
        plan = freeze(config, catalog, "sha256:fixture")
        path = tmp_path / arm / "plan.json"
        path.parent.mkdir()
        path.write_text(plan.model_dump_json())
        plans[arm] = path
        held = tmp_path / f"held-{arm}.json"
        parent = plan.model_copy(
            update={
                "attempts": tuple(
                    attempt.model_copy(update={"id": "parent-" + arm}) if index == 0 else attempt
                    for index, attempt in enumerate(plan.attempts)
                )
            }
        )
        parent_path = tmp_path / f"parent-{arm}-plan.json"
        parent_path.write_text(parent.model_dump_json())
        held.write_text(json.dumps({"attempt": parent.attempts[0].model_dump()}))
        archive = tmp_path / f"held-{arm}.zip"
        archive.write_bytes(b"saved immutable archive")
        retained = {
            "child_attempt_id": plan.attempts[0].id,
            "parent_attempt_id": "parent-" + arm,
            "result_path": str(held),
            "result_sha256": hashlib.sha256(held.read_bytes()).hexdigest(),
            "archive_path": str(archive),
            "archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
        }
        primary = parent_path
        if origin == "override":
            primary = path
            retained.update(
                parent_plan_path=str(parent_path),
                parent_plan_sha256=hashlib.sha256(parent_path.read_bytes()).hexdigest(),
            )
        if origin in ("graded", "limit"):
            grade_path = tmp_path / f"supplemental-{arm}.json"
            source_path = tmp_path / f"supplemental-{arm}.txt"
            grade_path.write_text('{"private_grade":"saved"}')
            source_path.write_text("accepted source before transport failure")
            retained.update(
                grade_path=str(grade_path),
                grade_sha256=hashlib.sha256(grade_path.read_bytes()).hexdigest(),
                source_path=str(source_path),
                source_sha256=hashlib.sha256(source_path.read_bytes()).hexdigest(),
            )
        if origin == "limit":
            retained["supplemental_termination"] = "cli-output-token-limit"
        arms[arm] = {
            "parent_plan_path": str(primary),
            "parent_plan_sha256": hashlib.sha256(primary.read_bytes()).hexdigest(),
            "child_plan_path": str(path),
            "child_plan_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "retained": [retained],
            "diagnostic_parent_attempts": [],
        }
        terminal = plan.attempts[1]
        _save(plan, terminal, path.parent / "attempts" / terminal.id)
    lineage = tmp_path / "lineage.json"
    lineage.write_text(json.dumps({"arms": arms}))
    return catalog, plans, lineage


@pytest.mark.parametrize("origin", ["primary", "override", "graded", "limit"])
def test_two_arms_skip_retained_and_terminal_attempts(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    origin: Literal["primary", "override", "graded", "limit"],
) -> None:
    catalog, plans, lineage = _inputs(tmp_path, origin)
    selected: list[str] = []

    def run_batch(
        plan: Plan,
        attempts: tuple[Attempt, ...],
        catalog: Catalog,
        destination: Path,
        credentials: Mapping[str, str],
        callback: Callable[[AttemptResult], None],
    ) -> BatchResult:
        selected.extend(attempt.id for attempt in attempts)
        return BatchResult(results=(), stopped_reason=None, pending=len(attempts))

    monkeypatch.setattr(haiku_run, "run_batch", run_batch)
    monkeypatch.setattr(haiku_run, "DockerSandbox", lambda *args, **kwargs: object())
    monkeypatch.setattr(haiku_run, "_access", lambda plan: ())
    closure = haiku_run.run(
        plans["raw"], plans["checked"], catalog.root, tmp_path, Path.cwd(), lineage
    )
    assert len(selected) == 4 and len(set(selected)) == 4
    assert closure["scheduled"] == 8 and closure["retained"] == 2
    assert closure["recorded"] == 4 and closure["pending"] == 4
    assert (tmp_path / "controller-001-start.json").is_file()
    assert (tmp_path / "controller-001-closed.json").is_file()


def test_drain_finishes_active_attempts_and_admits_no_following_pair(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    catalog, plans, lineage = _inputs(tmp_path, "primary")
    drain, active = Event(), Barrier(2, timeout=5)
    calls: list[str] = []

    def run_batch(
        plan: Plan,
        attempts: tuple[Attempt, ...],
        catalog: Catalog,
        destination: Path,
        credentials: Mapping[str, str],
        callback: Callable[[AttemptResult], None],
    ) -> BatchResult:
        assert len(attempts) == 1
        calls.append(attempts[0].id)
        active.wait()
        drain.set()
        result = _save(plan, attempts[0], destination / attempts[0].id)
        return BatchResult(results=(result,), stopped_reason=None, pending=0)

    monkeypatch.setattr(haiku_run, "run_batch", run_batch)
    monkeypatch.setattr(haiku_run, "DockerSandbox", lambda *args, **kwargs: object())
    monkeypatch.setattr(haiku_run, "_access", lambda plan: ())
    closure = haiku_run.run(
        plans["raw"], plans["checked"], catalog.root, tmp_path, Path.cwd(), lineage, drain
    )
    assert len(calls) == 2
    assert closure["recorded"] == 6 and closure["pending"] == 2
    assert closure["drained"] is True and closure["all_invocations_closed"] is True
    assert closure["errors"] == [] and closure["complete"] is False


def test_output_limit_label_requires_a_supplemental_grade(tmp_path: Path) -> None:
    _, _, lineage_path = _inputs(tmp_path, "primary")
    value = json.loads(lineage_path.read_bytes())["arms"]["raw"]["retained"][0]
    value["supplemental_termination"] = "cli-output-token-limit"
    with pytest.raises(ValueError, match="termination requires a supplemental grade"):
        haiku_run.Retained.model_validate(value)


@pytest.mark.parametrize("mode", ["complete", "drain"])
def test_four_streams_per_arm_cover_once_and_drain_active_work(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    mode: Literal["complete", "drain"],
) -> None:
    catalog, plans, lineage = _inputs(tmp_path, "primary", repetitions=10)
    drain, barrier, lock = Event(), Barrier(8, timeout=5), Lock()
    active = {"raw": 0, "checked": 0}
    peak = {"raw": 0, "checked": 0}
    calls: list[str] = []

    def run_batch(
        plan: Plan,
        attempts: tuple[Attempt, ...],
        catalog: Catalog,
        destination: Path,
        credentials: Mapping[str, str],
        callback: Callable[[AttemptResult], None],
    ) -> BatchResult:
        assert len(attempts) == 1
        arm = "raw" if plan.config.completion == "model-stop" else "checked"
        with lock:
            active[arm] += 1
            peak[arm] = max(peak[arm], active[arm])
            calls.append(attempts[0].id)
        barrier.wait()
        if mode == "drain":
            drain.set()
        result = _save(plan, attempts[0], destination / attempts[0].id)
        barrier.wait()
        with lock:
            active[arm] -= 1
        return BatchResult(results=(result,), stopped_reason=None, pending=0)

    monkeypatch.setattr(haiku_run, "run_batch", run_batch)
    monkeypatch.setattr(haiku_run, "DockerSandbox", lambda *args, **kwargs: object())
    monkeypatch.setattr(haiku_run, "_access", lambda plan: ())
    closure = haiku_run.run(
        plans["raw"],
        plans["checked"],
        catalog.root,
        tmp_path,
        Path.cwd(),
        lineage,
        drain,
        workers_per_arm=4,
    )
    assert peak == {"raw": 4, "checked": 4}
    assert len(calls) == len(set(calls)) == (16 if mode == "complete" else 8)
    assert closure["recorded"] == (20 if mode == "complete" else 12)
    assert closure["pending"] == (0 if mode == "complete" else 8)
    assert closure["workers_per_arm"] == 4 and closure["worker_limit"] == 8
    assert closure["complete"] is (mode == "complete")
    start = json.loads((tmp_path / "controller-001-start.json").read_bytes())
    assert start["workers_per_arm"] == 4 and start["worker_limit"] == 8


@pytest.mark.parametrize("workers", [0, 5])
def test_worker_limit_rejects_values_outside_authorized_range(tmp_path: Path, workers: int) -> None:
    with pytest.raises(ValueError, match="workers per arm"):
        haiku_run.run(
            tmp_path / "raw",
            tmp_path / "checked",
            tmp_path,
            tmp_path,
            Path.cwd(),
            tmp_path / "lineage",
            workers_per_arm=workers,
        )
