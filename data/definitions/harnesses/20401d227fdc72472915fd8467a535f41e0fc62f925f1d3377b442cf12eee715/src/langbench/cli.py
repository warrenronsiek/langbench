# @feature architecture-tooling
# @spec docs/features/architecture-tooling.md
# @entrypoint main
# @boundary argparse, TOML configuration, and JSON artifacts enter through this CLI.
"""A small terminal interface for authoring, running, and inspecting experiments."""

import argparse
import csv
import io
import json
import os
import sys
import tomllib
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Literal

import httpx
from pydantic import ValidationError

from langbench.catalog.store import Catalog
from langbench.execution.grading import FixtureValidation, grade
from langbench.execution.sandbox import DockerSandbox
from langbench.experiments.batch import run_batch
from langbench.experiments.continuation import (
    ContinuationManifest,
    load_continuation,
    pending_continuation,
    restoration_starts,
    retained_results,
)
from langbench.experiments.judge import assess
from langbench.experiments.matrix import cells
from langbench.experiments.plan import (
    Attempt,
    Budget,
    ExperimentConfig,
    Plan,
    freeze,
    validate_plan,
)
from langbench.experiments.results import read_results
from langbench.experiments.runner import AttemptResult
from langbench.history.nexus import publish_attempt, publish_verification, register_plan
from langbench.providers.access import AccessCheck, check_access
from langbench.providers.api import ModelConfig
from langbench.reporting.edit_replay import audit_source_edits
from langbench.reporting.summary import Observation, summarize


def _save_new(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        stream.write(text + "\n")


def pending_attempts(
    plan: Plan,
    directory: Path,
    existing: Literal["reject", "resume"],
) -> tuple[Attempt, ...]:
    results = read_results(plan, directory)
    completed = {result.attempt.id for result in results}
    for attempt in plan.attempts:
        if (directory / attempt.id).exists():
            if existing == "reject":
                raise ValueError(
                    "attempt output already exists; select --existing resume or a fresh directory"
                )
            if attempt.id not in completed:
                if (directory / attempt.id / "pending-state.json").exists():
                    raise ValueError(
                        "provider recovery is paused; inspect pending-state.json before "
                        f"continuing this conversation: {attempt.id}"
                    )
                raise ValueError(f"incomplete attempt directory requires inspection: {attempt.id}")
    return tuple(attempt for attempt in plan.attempts if attempt.id not in completed)


def _report(
    plan: Plan,
    directory: Path,
    format: Literal["text", "json"],
    continuation: ContinuationManifest | None = None,
) -> None:
    results = read_results(plan, directory)
    if continuation is not None:
        results = retained_results(continuation) + results
    groups = summarize(tuple(Observation.from_result(result) for result in results))
    if format == "json":
        print(
            json.dumps(
                {
                    "planned": len(plan.attempts),
                    "recorded": len(results),
                    "pending": len(plan.attempts) - len(results),
                    "groups": [group.model_dump(mode="json") for group in groups],
                    "interpretation": "Exploratory; task families are independent sampling units.",
                },
                indent=2,
            )
        )
        return
    print(
        f"Planned: {len(plan.attempts)} | recorded: {len(results)} | "
        f"pending: {len(plan.attempts) - len(results)}"
    )
    for row in groups:
        cost_per_success = row.cost_per_success_usd
        cost_display = (
            str(cost_per_success) if cost_per_success is not None else "unknown/undefined"
        )
        print(
            f"{row.group}: {row.successes}/{row.attempts} observed successes; "
            f"{row.graded} graded; {row.distinct_tasks} tasks; "
            f"{row.known_tokens} known tokens ({row.unknown_usage} unknown); "
            f"known cost ${row.known_cost_usd} ({row.unknown_cost} unknown); "
            f"cost/success: {cost_display}"
            f"; outcomes={dict(row.outcomes)}"
        )
    print(
        "Exploratory observations; repetitions are not independent task families. "
        "Judge costs are separate."
    )


def _access(plan: Plan) -> tuple[AccessCheck, ...]:
    credentials = {
        key: os.getenv(key, "")
        for model in plan.config.models.values()
        if (key := model.key_env) is not None
    }
    with httpx.Client() as client:
        return check_access(plan.config.models, credentials, client)


def _access_json(checks: tuple[AccessCheck, ...]) -> str:
    return "[" + ",".join(check.model_dump_json() for check in checks) + "]"


def _archive_result(plan: Plan, catalog: Catalog, directory: Path, result: AttemptResult) -> None:
    success = result.grade is not None and result.grade.success
    print(
        f"{result.attempt.id} {result.attempt.variant} {result.status} success={success}",
        flush=True,
    )
    attempt_directory = directory / result.attempt.id
    try:
        run_id = publish_attempt(plan, attempt_directory, catalog, Path.cwd())
        (attempt_directory / "nexus-record.json").write_text(json.dumps({"run_id": run_id}))
        print(f"Nexus: {run_id}", flush=True)
    except (RuntimeError, ValueError) as failure:
        (attempt_directory / "nexus-error.txt").write_text(str(failure))
        print(f"Nexus archival pending: {failure}", file=sys.stderr, flush=True)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="langbench", description=__doc__)
    parser.add_argument("--tasks", type=Path, default=Path("tasks"))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("catalog", help="list available task variants")
    verify = commands.add_parser("verify", help="check references and starters in Docker")
    verify.add_argument("--image", default="langbench-runtime:pilot")
    verify.add_argument("--runtime-output-bytes", type=int, default=131072)
    verify.add_argument("--program-seconds", type=float, default=10)
    verify.add_argument("--output", type=Path, required=True)
    freezing = commands.add_parser("freeze", help="freeze and randomize a configured experiment")
    freezing.add_argument("config", type=Path)
    freezing.add_argument("--image", default="langbench-runtime:pilot")
    freezing.add_argument("--output", type=Path, required=True)
    run = commands.add_parser("run", help="execute paid model calls from a frozen plan")
    run.add_argument("plan", type=Path)
    run.add_argument("--output", type=Path, required=True)
    run.add_argument("--limit", type=int)
    run.add_argument("--existing", choices=("reject", "resume"), default="reject")
    run.add_argument("--continuation", type=Path, help="verified source-epoch slot mapping")
    report = commands.add_parser("report", help="summarize results against a frozen plan")
    report.add_argument("plan", type=Path)
    report.add_argument("results", type=Path)
    report.add_argument("--format", choices=("text", "json"), default="text")
    report.add_argument("--continuation", type=Path, help="include retained actual observations")
    replay = commands.add_parser(
        "audit-edits", help="independently replay saved exact-edit applications"
    )
    replay.add_argument("plan", type=Path)
    replay.add_argument("results", type=Path)
    replay.add_argument("--output", type=Path, required=True)
    matrix = commands.add_parser("matrix", help="export all matched matrix cells")
    matrix.add_argument("plan", type=Path)
    matrix.add_argument("--format", choices=("json", "csv"), default="json")
    registration = commands.add_parser(
        "register", help="record frozen definitions in Nexus before execution"
    )
    registration.add_argument("plan", type=Path)
    registration.add_argument("--output", type=Path, required=True)
    preflight = commands.add_parser(
        "preflight", help="read-only authentication and model access check"
    )
    preflight.add_argument("plan", type=Path)
    preflight.add_argument("--output", type=Path, required=True)
    judge = commands.add_parser("judge", help="save a separate paid, secondary assessment")
    judge.add_argument("plan", type=Path)
    judge.add_argument("attempt", type=Path)
    judge.add_argument("config", type=Path, help="TOML containing a [judge] ModelConfig")
    judge.add_argument("--output", type=Path, required=True)
    publish = commands.add_parser("publish", help="retry Nexus archival of a local attempt")
    publish.add_argument("plan", type=Path)
    publish.add_argument("attempt", type=Path)
    fixtures = commands.add_parser("publish-verification", help="archive fixture checks in Nexus")
    fixtures.add_argument("evidence", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "report":
            plan = Plan.model_validate_json(args.plan.read_text())
            continuation = (
                load_continuation(args.continuation, plan, Catalog(args.tasks))
                if args.continuation is not None
                else None
            )
            _report(plan, args.results, args.format, continuation)
            return 0
        if args.command == "publish-verification":
            run_id = publish_verification(args.evidence, Path.cwd())
            args.evidence.with_suffix(".nexus.json").write_text(json.dumps({"run_id": run_id}))
            print(run_id)
            return 0
        catalog = Catalog(args.tasks)
        if args.command == "catalog":
            print(f"{len(catalog.tasks)} task families | {len(catalog.variants())} variants")
            for variant in catalog.variants():
                print(variant.id)
        elif args.command == "audit-edits":
            plan = Plan.model_validate_json(args.plan.read_bytes())
            audit = audit_source_edits(plan, catalog, args.results)
            _save_new(args.output, audit.model_dump_json(indent=2))
            print(
                f"Edit replay: {audit.recorded}/{audit.scheduled} recorded; passed={audit.passed}"
            )
            return 0 if audit.passed else 1
        elif args.command == "verify":
            program_seconds = Budget(program_seconds=args.program_seconds).program_seconds
            if args.output.exists():
                raise ValueError(f"output already exists: {args.output}")
            sandbox = DockerSandbox(args.image, output_limit=args.runtime_output_bytes)
            validations = []
            for variant in catalog.variants():
                validation = FixtureValidation(
                    variant=variant.id,
                    reference=grade(
                        catalog, variant, catalog.reference(variant), sandbox, program_seconds
                    ),
                    starter=grade(
                        catalog,
                        variant,
                        (catalog.directory(variant) / "starter" / variant.source).read_text(),
                        sandbox,
                        program_seconds,
                    ),
                )
                validations.append(validation)
                print(f"{'PASS' if validation.valid else 'FAIL'} {variant.id}", flush=True)
            _save_new(
                args.output,
                json.dumps(
                    {
                        "image": sandbox.image,
                        "runtime_output_bytes": sandbox.output_limit,
                        "program_seconds": program_seconds,
                        "fixtures": [item.model_dump(mode="json") for item in validations],
                    },
                    indent=2,
                ),
            )
            return 0 if all(item.valid for item in validations) else 1
        elif args.command == "freeze":
            config = ExperimentConfig.model_validate(tomllib.loads(args.config.read_text()))
            plan = freeze(config, catalog, DockerSandbox(args.image).image)
            _save_new(args.output, plan.model_dump_json(indent=2))
            print(f"Frozen {len(plan.attempts)} attempts in {args.output}; no model calls made.")
        elif args.command in ("matrix", "register", "preflight"):
            plan = Plan.model_validate_json(args.plan.read_text())
            validate_plan(plan, catalog)
            if args.command == "matrix":
                rows = cells(plan, catalog)
                if args.format == "json":
                    print("[" + ",".join(row.model_dump_json() for row in rows) + "]")
                else:
                    stream = io.StringIO()
                    writer = csv.writer(stream)
                    writer.writerow(type(rows[0]).model_fields if rows else ())
                    for row in rows:
                        writer.writerow(row.model_dump().values())
                    print(stream.getvalue(), end="")
            elif args.command == "register":
                print(
                    register_plan(
                        plan,
                        catalog,
                        Path.cwd(),
                        args.output,
                        datetime.fromtimestamp(args.plan.stat().st_mtime, UTC).isoformat(),
                    )
                )
            else:
                checks = _access(plan)
                _save_new(args.output, _access_json(checks))
                for check in checks:
                    print(
                        f"{check.label} {check.requested_model}: "
                        f"{check.state}"
                        + (f" HTTP={check.status_code}" if check.status_code is not None else "")
                    )
                return 0 if all(check.state == "ready" for check in checks) else 1
        elif args.command == "run":
            plan = Plan.model_validate_json(args.plan.read_text())
            validate_plan(plan, catalog)
            if any(model.model.startswith("SET_") for model in plan.config.models.values()):
                raise ValueError(
                    "replace template model IDs with exact API model IDs before running"
                )
            if args.limit is not None and args.limit < 1:
                raise ValueError("--limit must be positive")
            continuation = (
                load_continuation(args.continuation, plan, catalog)
                if args.continuation is not None
                else None
            )
            attempts = (
                pending_continuation(continuation, plan, args.output, args.existing)
                if continuation is not None
                else pending_attempts(plan, args.output, args.existing)
            )
            attempts = attempts[: args.limit] if args.limit else attempts
            if not attempts:
                print("No pending attempts; existing outcomes were retained without retries.")
                return 0
            checks = _access(plan)
            args.output.mkdir(parents=True, exist_ok=True)
            access_report = _access_json(checks)
            stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
            _save_new(args.output / f"preflight-{stamp}.json", access_report)
            (args.output / "preflight.json").write_text(access_report)
            if not all(check.state == "ready" for check in checks):
                raise ValueError(
                    "model-access preflight failed; no implementing attempt was started"
                )
            try:
                run_id = register_plan(
                    plan,
                    catalog,
                    Path.cwd(),
                    args.output / "_definition",
                    datetime.fromtimestamp(args.plan.stat().st_mtime, UTC).isoformat(),
                )
                print(f"Nexus frozen matrix: {run_id}", flush=True)
            except (RuntimeError, ValueError) as failure:
                (args.output / "nexus-definition-error.txt").write_text(str(failure))
                print(
                    f"Nexus registration pending; local frozen inputs retained: {failure}",
                    file=sys.stderr,
                )
            credentials = {
                key: os.environ[key]
                for model in plan.config.models.values()
                if (key := model.key_env) is not None
            }
            if continuation is None:
                outcome = run_batch(
                    plan,
                    attempts,
                    catalog,
                    args.output,
                    credentials,
                    lambda result: _archive_result(plan, catalog, args.output, result),
                )
            else:
                outcome = run_batch(
                    plan,
                    attempts,
                    catalog,
                    args.output,
                    credentials,
                    lambda result: _archive_result(plan, catalog, args.output, result),
                    restorations=restoration_starts(continuation, attempts),
                )
            (args.output / f"batch-{stamp}.json").write_text(outcome.model_dump_json(indent=2))
            print(
                f"Batch: {len(outcome.results)} completed; {outcome.pending} unadmitted; "
                f"stop={outcome.stopped_reason}"
            )
            return 1 if outcome.stopped_reason else 0
        elif args.command == "publish":
            plan = Plan.model_validate_json(args.plan.read_text())
            run_id = publish_attempt(plan, args.attempt, catalog, Path.cwd())
            (args.attempt / "nexus-record.json").write_text(json.dumps({"run_id": run_id}))
            print(run_id)
        elif args.command == "judge":
            plan = Plan.model_validate_json(args.plan.read_text())
            validate_plan(plan, catalog)
            result = AttemptResult.model_validate_json((args.attempt / "result.json").read_text())
            if result.attempt not in plan.attempts or result.catalog_digest != plan.catalog_digest:
                raise ValueError("attempt does not belong to this plan")
            if result.grade is None:
                raise ValueError("attempt has no executable evidence to assess")
            if args.output.exists():
                raise ValueError(f"output already exists: {args.output}")
            model = ModelConfig.model_validate(tomllib.loads(args.config.read_text())["judge"])
            key = os.getenv(model.key_env) if model.key_env is not None else ""
            if model.key_env is not None and not key:
                raise ValueError(f"missing API credential: {model.key_env}")
            variant = catalog.variant(result.attempt.variant)
            _save_new(
                args.output,
                json.dumps(
                    {
                        "status": "assessment_in_progress",
                        "attempt": result.attempt.id,
                        "message": "Assessment reserved; a call may have incurred expenditure. "
                        "Inspect this reservation before retrying.",
                    }
                ),
            )
            with TemporaryDirectory(
                prefix=".langbench-judge-", dir=args.output.parent
            ) as temporary:
                with httpx.Client() as client:
                    assessment = assess(
                        model,
                        key or "",
                        client,
                        (catalog.root / variant.task / "contract.md").read_text(),
                        catalog.reference(variant),
                        (args.attempt / "submission.txt").read_text(),
                        result.grade.model_dump_json(),
                    )
                completed = Path(temporary) / "assessment.json"
                _save_new(completed, assessment.model_dump_json(indent=2))
                os.replace(completed, args.output)
            print(assessment.status)
            return 0 if assessment.status == "assessed" else 1
        return 0
    except KeyboardInterrupt:
        print("langbench: interrupted; existing attempt artifacts were retained", file=sys.stderr)
        return 130
    except (OSError, ValueError, RuntimeError, ValidationError, KeyError) as error:
        print(f"langbench: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
