# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint run
# @boundary Frozen plans and explicit retained-observation lineage enter through JSON files.
"""Finish matched Haiku plans through disjoint single-attempt streams and retain pilot results."""

import argparse
import fcntl
import hashlib
import json
import signal
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from threading import Event
from typing import Literal, TypedDict

from pydantic import BaseModel, ConfigDict, Field, model_validator

from langbench.catalog.store import Catalog
from langbench.cli import _access, _archive_result, _save_new, pending_attempts
from langbench.execution.sandbox import DockerSandbox
from langbench.experiments.batch import run_batch
from langbench.experiments.plan import Plan, validate_plan
from langbench.experiments.results import read_results

Arm = Literal["raw", "checked"]


class Progress(TypedDict):
    scheduled: int
    retained: int
    recorded: int
    pending: int
    archived: int
    statuses: dict[str, int]


class Retained(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    child_attempt_id: str
    parent_attempt_id: str
    result_path: Path
    result_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    archive_path: Path
    archive_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    parent_plan_path: Path | None = None
    parent_plan_sha256: str | None = Field(default=None, pattern="^[0-9a-f]{64}$")
    grade_path: Path | None = None
    grade_sha256: str | None = Field(default=None, pattern="^[0-9a-f]{64}$")
    source_path: Path | None = None
    source_sha256: str | None = Field(default=None, pattern="^[0-9a-f]{64}$")
    supplemental_termination: Literal["cli-output-token-limit"] | None = None

    @model_validator(mode="after")
    def paired_origin(self) -> "Retained":
        if (self.parent_plan_path is None) != (self.parent_plan_sha256 is None):
            raise ValueError("An origin override requires both parent plan path and hash")
        supplemental = (self.grade_path, self.grade_sha256, self.source_path, self.source_sha256)
        if any(value is not None for value in supplemental) and any(
            value is None for value in supplemental
        ):
            raise ValueError("A supplemental grade requires all four source and grade bindings")
        if self.supplemental_termination is not None and self.grade_path is None:
            raise ValueError("A supplemental termination requires a supplemental grade")
        return self


class ArmLineage(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    parent_plan_path: Path
    parent_plan_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    child_plan_path: Path
    child_plan_sha256: str = Field(pattern="^[0-9a-f]{64}$")
    retained: tuple[Retained, ...]
    diagnostic_parent_attempts: tuple[Retained, ...] = ()


class Lineage(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)
    arms: dict[Arm, ArmLineage]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _plans(raw: Path, checked: Path, catalog: Catalog) -> dict[Arm, Plan]:
    paths: tuple[tuple[Arm, Path], ...] = (("raw", raw), ("checked", checked))
    plans = {label: Plan.model_validate_json(path.read_bytes()) for label, path in paths}
    for plan in plans.values():
        validate_plan(plan, catalog)
        if (
            plan.config.interaction != "workspace-edit"
            or plan.config.parallelism != 1
            or any(model.provider != "claude-cli" for model in plan.config.models.values())
        ):
            raise ValueError("Haiku plans require workspace editing with parallelism one")
    left, right = plans["raw"], plans["checked"]
    if (
        left.config.completion != "model-stop"
        or right.config.completion != "compile-gated"
        or left.config.model_dump(exclude={"name", "completion"})
        != right.config.model_dump(exclude={"name", "completion"})
        or left.image != right.image
        or left.harness_digest != right.harness_digest
        or [(a.variant, a.model, a.repetition) for a in left.attempts]
        != [(a.variant, a.model, a.repetition) for a in right.attempts]
    ):
        raise ValueError("Haiku arms differ beyond their completion policy")
    return plans


def run(
    raw: Path,
    checked: Path,
    catalog_path: Path,
    output: Path,
    project: Path,
    lineage_path: Path,
    drain: Event | None = None,
    workers_per_arm: int = 1,
) -> dict[str, object]:
    if not 1 <= workers_per_arm <= 4:
        raise ValueError("Authorized workers per arm must be between one and four")
    drain_requested = drain if drain is not None else Event()
    if Path.cwd().resolve() != project.resolve():
        raise ValueError("Run from the declared Nexus project directory")
    output.mkdir(parents=True, exist_ok=True)
    with (output / "controller.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("A Haiku completion controller already owns this output") from None
        catalog = Catalog(catalog_path)
        plans = _plans(raw, checked, catalog)
        lineage = Lineage.model_validate_json(lineage_path.read_bytes())
        if lineage.arms.keys() != {"raw", "checked"}:
            raise ValueError("Lineage must declare both Haiku arms")
        retained = {}
        plan_paths = {"raw": raw, "checked": checked}
        for arm, plan in plans.items():
            branch = lineage.arms[arm]
            if (
                not branch.parent_plan_path.is_absolute()
                or sha(branch.parent_plan_path) != branch.parent_plan_sha256
                or branch.child_plan_path.resolve() != plan_paths[arm].resolve()
                or sha(plan_paths[arm]) != branch.child_plan_sha256
            ):
                raise ValueError("Lineage plan binding differs")
            parent = Plan.model_validate_json(branch.parent_plan_path.read_bytes())
            children = {a.id: a for a in plan.attempts}
            retained[arm] = {entry.child_attempt_id for entry in lineage.arms[arm].retained}
            if len(retained[arm]) != len(lineage.arms[arm].retained) or not retained[arm] <= {
                attempt.id for attempt in plan.attempts
            }:
                raise ValueError("Retained child attempts differ from the frozen plan")
            coordinates = set()
            for entry in lineage.arms[arm].retained:
                for supplemental_path, expected_hash in (
                    (entry.grade_path, entry.grade_sha256),
                    (entry.source_path, entry.source_sha256),
                ):
                    if supplemental_path is not None and (
                        not supplemental_path.is_absolute()
                        or sha(supplemental_path) != expected_hash
                    ):
                        raise ValueError("Supplemental source or grade differs from its binding")
                origin = parent
                if entry.parent_plan_path is not None:
                    if (
                        not entry.parent_plan_path.is_absolute()
                        or sha(entry.parent_plan_path) != entry.parent_plan_sha256
                    ):
                        raise ValueError("Retained origin plan differs from its binding")
                    origin = Plan.model_validate_json(entry.parent_plan_path.read_bytes())
                if (
                    origin.image != plan.image
                    or origin.catalog_digest != plan.catalog_digest
                    or origin.config.model_dump(exclude={"name"})
                    != plan.config.model_dump(exclude={"name"})
                ):
                    raise ValueError("Retained origin instrument differs from child plan")
                before = next((a for a in origin.attempts if a.id == entry.parent_attempt_id), None)
                after = children[entry.child_attempt_id]
                coordinate = after.variant, after.model, after.repetition
                if before is None or coordinate != (
                    before.variant,
                    before.model,
                    before.repetition,
                ):
                    raise ValueError("Retained parent and child coordinates differ")
                if coordinate in coordinates:
                    raise ValueError("Retained coordinate is duplicated")
                coordinates.add(coordinate)
                if (
                    not entry.result_path.is_absolute()
                    or not entry.archive_path.is_absolute()
                    or sha(entry.result_path) != entry.result_sha256
                    or sha(entry.archive_path) != entry.archive_sha256
                    or json.loads(entry.result_path.read_bytes())["attempt"]["id"]
                    != entry.parent_attempt_id
                    or any(
                        json.loads(entry.result_path.read_bytes())["attempt"][key]
                        != getattr(before, key)
                        for key in ("variant", "model", "repetition")
                    )
                ):
                    raise ValueError("Retained observation or archive differs from its binding")
            DockerSandbox(plan.image, output_limit=plan.config.budget.runtime_output_bytes)
            if any(check.state != "ready" for check in _access(plan)):
                raise ValueError("Subscription preflight failed before admission")
        selected = {
            arm: tuple(
                a
                for a in pending_attempts(plan, output / arm / "attempts", "resume")
                if a.id not in retained[arm]
            )
            for arm, plan in plans.items()
        }
        starts = list(output.glob("controller-*-start.json"))
        if any(
            not path.with_name(path.name.replace("-start", "-closed")).is_file() for path in starts
        ):
            raise ValueError("A previous controller session requires closure inspection")
        number = len(starts) + 1
        prefix = f"controller-{number:03d}"
        identity = {
            "session": number,
            "controller_sha256": sha(Path(__file__)),
            "raw_plan_sha256": sha(raw),
            "checked_plan_sha256": sha(checked),
            "lineage_sha256": sha(lineage_path),
            "workers_per_arm": workers_per_arm,
            "worker_limit": 2 * workers_per_arm,
        }
        _save_new(
            output / (prefix + "-start.json"),
            json.dumps(
                {
                    **identity,
                    "started_at": datetime.now(UTC).isoformat(),
                    "selected": {arm: len(attempts) for arm, attempts in selected.items()},
                },
                indent=2,
            ),
        )
        failures = []

        def execute(arm: Arm, lane: int) -> str | None:
            plan = plans[arm]
            directory = output / arm / "attempts"
            for attempt in selected[arm][lane::workers_per_arm]:
                if drain_requested.is_set():
                    break
                outcome = run_batch(
                    plan,
                    (attempt,),
                    catalog,
                    directory,
                    {},
                    lambda result: _archive_result(plan, catalog, directory, result),
                )
                if outcome.stopped_reason is not None:
                    return outcome.stopped_reason
            return None

        try:
            with ThreadPoolExecutor(max_workers=2 * workers_per_arm) as pool:
                futures = {
                    (arm, lane): pool.submit(execute, arm, lane)
                    for arm in plans
                    for lane in range(workers_per_arm)
                }
                for (arm, lane), future in futures.items():
                    try:
                        reason = future.result()
                        if reason is not None:
                            failures.append(f"{arm} lane {lane}: {reason}")
                    except Exception as error:
                        failures.append(f"{arm} lane {lane}: {type(error).__name__}: {error}")
        finally:
            progress: dict[Arm, Progress] = {}
            for arm, plan in plans.items():
                directory = output / arm / "attempts"
                results = read_results(plan, directory)
                progress[arm] = {
                    "scheduled": len(plan.attempts),
                    "retained": len(retained[arm]),
                    "recorded": len(results) + len(retained[arm]),
                    "pending": len(plan.attempts) - len(results) - len(retained[arm]),
                    "archived": sum(
                        (directory / r.attempt.id / "nexus-record.json").is_file() for r in results
                    ),
                    "statuses": dict(Counter(result.status for result in results)),
                }
            closure: dict[str, object] = {
                **identity,
                "finished_at": datetime.now(UTC).isoformat(),
                "scheduled": sum(v["scheduled"] for v in progress.values()),
                "retained": sum(v["retained"] for v in progress.values()),
                "recorded": sum(v["recorded"] for v in progress.values()),
                "pending": sum(v["pending"] for v in progress.values()),
                "archived": sum(v["archived"] for v in progress.values()),
                "all_invocations_closed": True,
                "drained": drain_requested.is_set(),
                "arms": progress,
                "errors": failures,
                "complete": all(
                    v["pending"] == 0 and v["archived"] + v["retained"] == v["recorded"]
                    for v in progress.values()
                )
                and not failures,
            }
            _save_new(output / (prefix + "-closed.json"), json.dumps(closure, indent=2))
            (output / "DRIVER-CLOSED.json").write_text(json.dumps(closure, indent=2) + "\n")
        return closure


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-plan", type=Path, required=True)
    parser.add_argument("--checked-plan", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--lineage", type=Path, required=True)
    parser.add_argument("--workers-per-arm", type=int, choices=range(1, 5), default=1)
    args = parser.parse_args()
    drain = Event()
    previous = signal.signal(signal.SIGUSR1, lambda *_: drain.set())
    try:
        closure = run(
            args.raw_plan,
            args.checked_plan,
            args.catalog,
            args.output,
            args.project,
            args.lineage,
            drain,
            args.workers_per_arm,
        )
    finally:
        signal.signal(signal.SIGUSR1, previous)
    print(json.dumps(closure, indent=2), flush=True)
    raise SystemExit(0 if closure["complete"] else 2)


if __name__ == "__main__":
    main()
