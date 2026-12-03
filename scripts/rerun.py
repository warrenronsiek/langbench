# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint main
# @boundary CLI selection is decoded before Docker, credentials or paid execution.
"""Prepare fresh, local source-control runs without historical Nexus state."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tomllib
from collections import Counter
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from typing import Literal
from uuid import uuid4

import httpx
from pydantic import Field, TypeAdapter, ValidationError

from langbench.catalog.models import Language, Record, SpecimenLanguage
from langbench.catalog.store import Catalog
from langbench.cli import _save_new
from langbench.execution.grading import Grade, grade
from langbench.execution.sandbox import CommandResult, DockerSandbox
from langbench.experiments.batch import BatchControl, BoundAttempt, run_bound_batch
from langbench.experiments.plan import Budget, ExperimentConfig, Plan, freeze
from langbench.experiments.results import read_results
from langbench.providers.access import AccessCheck, check_access
from langbench.providers.api import ModelConfig
from langbench.providers.claude_cli import inspect_claude_cli
from langbench.providers.codex import runtime_identity
from scripts.domain_run import KeyMonitor, KeyResponse
from scripts.feedback_run import StopReason, watch_spending
from scripts.source_control_matrix import configurations

PROJECT = Path(__file__).resolve().parents[1]
CATALOG = PROJECT / "catalogs/source-control-v1"


class Selection(Record):
    models: tuple[str, ...] = ()
    tasks: tuple[str, ...] = ()
    languages: tuple[SpecimenLanguage, ...] = ()
    repetitions: int | None = Field(default=None, ge=1, le=100)


class ArmPreview(Record):
    label: str
    population: str | None
    transport: str
    variants: int
    models: tuple[str, ...]
    repetitions: int
    scheduled: int
    interaction: str
    completion: str
    budget: Budget


class RecipeArm(Record):
    label: str
    population: str | None = None
    transport: Literal["openrouter", "haiku", "codex", "api"]
    config: ExperimentConfig


class Preview(Record):
    recipe: str = "source-control-v1"
    execution: str = "offline-preview"
    scheduled: int
    arms: tuple[ArmPreview, ...]


class Settings(Record):
    output: Path
    measurements_output: Path | None = None
    image: str = "langbench-runtime:java-v1"
    image_preparation: Literal["existing", "build"] = "existing"
    subscription_runtime: Literal["pinned", "installed"] = "pinned"
    workers: int = Field(default=4, ge=1, le=8)
    api_spend_limit: Decimal | None = Field(default=None, gt=0, allow_inf_nan=False)


class LocalArm(Record):
    label: str
    plan: str
    scheduled: int


class LocalRun(Record):
    schema_version: int = 1
    run_id: str
    recipe: str = "source-control-v1"
    publication: Literal["local"] = "local"
    started_at: str
    catalog: str
    image: str
    selection: Selection
    subscription_runtime: Literal["pinned", "installed"]
    workers: int
    api_spend_limit: Decimal | None
    runner_sha256: str
    historical_instruments: dict[str, ModelConfig]
    arms: tuple[LocalArm, ...]
    measurements: str
    interpretation: str = (
        "Fresh parameterized execution using this checkout, resolved Docker image and recorded "
        "CLI identities; not a bit-for-bit replay or attestation of historical provider weights."
    )


class LocalClosure(Record):
    run_id: str
    finished_at: str
    state: Literal["completed", "stopped", "failed", "interrupted"]
    scheduled: int
    recorded: int
    pending: int
    statuses: dict[str, int]
    stop: StopReason | None
    failure_type: str | None
    key_usage_delta_usd: Decimal | None


class ReferenceCheck(Record):
    variant: str
    reference_sha256: str
    runtime_output_bytes: int
    program_seconds: float
    grade: Grade


class ReferenceValidation(Record):
    image: str
    checked_at: str
    validation_id: str
    model_calls: Literal[0] = 0
    passed: bool
    toolchain: dict[SpecimenLanguage, CommandResult]
    references: tuple[ReferenceCheck, ...]


def fresh_raw_output(path: Path) -> Path:
    output = path.resolve()
    if output.exists():
        raise ValueError("Raw output already exists; choose a fresh --output")
    if output.is_relative_to(PROJECT) and not output.is_relative_to(PROJECT / "results"):
        raise ValueError("Raw runtime output inside the project must use ignored results/ storage")
    return output


def validate_references(
    catalog: Catalog, arms: tuple[RecipeArm, ...], image: str, output: Path
) -> ReferenceValidation:
    candidates = {
        (variant_id, arm.config.budget.runtime_output_bytes, arm.config.budget.program_seconds)
        for arm in arms
        for variant_id in arm.config.variants
    }
    languages = sorted({catalog.variant(identifier).language for identifier, _, _ in candidates})
    commands: dict[SpecimenLanguage, str] = {
        Language.PYTHON: "python3 --version",
        Language.JAVASCRIPT: "node --version",
        Language.RUST: "rustc --version",
        Language.C: "gcc --version",
        "java": "javac -version",
    }
    sandbox = DockerSandbox(image, output_limit=8192)
    with TemporaryDirectory(prefix="langbench-toolchain-") as directory:
        versions = {
            language: sandbox.run(Path(directory), commands[language], timeout=10)
            for language in languages
        }
    checks: list[ReferenceCheck] = []
    validation_id = "validation-" + uuid4().hex

    def save() -> ReferenceValidation:
        proof = ReferenceValidation(
            image=image,
            checked_at=datetime.now(UTC).isoformat(),
            validation_id=validation_id,
            passed=len(checks) == len(candidates)
            and all(c.grade.success for c in checks)
            and all(r.status == "exited" and r.exit_code == 0 for r in versions.values()),
            toolchain=versions,
            references=tuple(checks),
        )
        (output / "reference-validation.json").write_text(proof.model_dump_json(indent=2) + "\n")
        return proof

    if any(result.status != "exited" or result.exit_code != 0 for result in versions.values()):
        save()
        raise ValueError("Required Docker language toolchain is unavailable; no model calls made")
    for identifier, capture, seconds in sorted(candidates):
        variant = catalog.variant(identifier)
        source = catalog.reference(variant)
        result = grade(
            catalog, variant, source, DockerSandbox(image, output_limit=capture), seconds
        )
        checks.append(
            ReferenceCheck(
                variant=identifier,
                reference_sha256=hashlib.sha256(source.encode()).hexdigest(),
                runtime_output_bytes=capture,
                program_seconds=seconds,
                grade=result,
            )
        )
        proof = save()
        if not result.success:
            raise ValueError(
                "Reference validation failed for " + identifier + "; no model calls made"
            )
    return proof


def selected_arms(
    catalog: Catalog,
    selection: Selection,
    panel: dict[str, ModelConfig] | None = None,
    config: ExperimentConfig | None = None,
) -> tuple[RecipeArm, ...]:
    arms = (
        tuple(RecipeArm.model_validate(arm.model_dump()) for arm in configurations(catalog))
        if config is None
        else (
            RecipeArm(
                label=config.name,
                transport=(
                    "codex"
                    if any(m.provider == "codex" for m in config.models.values())
                    else "haiku"
                    if any(m.provider == "claude-cli" for m in config.models.values())
                    else "openrouter"
                    if all(m.openrouter is not None for m in config.models.values())
                    else "api"
                ),
                config=config,
            ),
        )
    )
    models = (
        set(panel) if panel is not None else {label for arm in arms for label in arm.config.models}
    )
    if unknown := set(selection.models) - models:
        raise ValueError("Unknown model: " + ", ".join(sorted(unknown)))
    if unknown := set(selection.tasks) - {task.id for task in catalog.tasks}:
        raise ValueError("Unknown task: " + ", ".join(sorted(unknown)))
    selected = []
    for arm in arms:
        variants = tuple(
            variant_id
            for variant_id in (arm.config.variants or tuple(v.id for v in catalog.variants()))
            if (not selection.tasks or catalog.variant(variant_id).task in selection.tasks)
            and (
                not selection.languages
                or catalog.variant(variant_id).language in selection.languages
            )
        )
        candidates = panel if panel is not None else arm.config.models
        instruments = {
            label: model
            for label, model in candidates.items()
            if not selection.models or label in selection.models
            if (
                (model.provider == "claude-cli") == (arm.transport == "haiku")
                and (model.provider == "codex") == (arm.transport == "codex")
            )
        }
        if variants and instruments:
            selected.append(
                arm.model_copy(
                    update={
                        "config": ExperimentConfig.model_validate(
                            arm.config.model_dump()
                            | {
                                "variants": variants,
                                "models": instruments,
                                "repetitions": selection.repetitions or arm.config.repetitions,
                            }
                        )
                    }
                )
            )
    if not selected:
        raise ValueError("Selection contains no attempts")
    return tuple(selected)


def instrument_panel(path: Path | None) -> dict[str, ModelConfig] | None:
    if path is None:
        return None
    decoded = tomllib.loads(path.read_text())
    if set(decoded) != {"models"}:
        raise ValueError("--model-config must contain only a [models] instrument panel")
    panel = TypeAdapter(dict[str, ModelConfig]).validate_python(decoded["models"])
    if not panel:
        raise ValueError("--model-config must contain at least one instrument")
    for model in panel.values():
        if model.provider != "claude-cli" and model.openrouter is None:
            raise ValueError("Local reruns support OpenRouter and Claude CLI instruments")
    return panel


def resolve_image(settings: Settings) -> str:
    if settings.image_preparation == "build":
        if settings.image.startswith("sha256:"):
            raise ValueError("--build-image requires a tag rather than an immutable image ID")
        subprocess.run(
            ["docker", "build", "-t", "langbench-runtime:pilot", str(PROJECT / "containers")],
            check=True,
        )
        subprocess.run(
            [
                "docker",
                "build",
                "-f",
                str(PROJECT / "containers/Dockerfile.java"),
                "-t",
                settings.image,
                str(PROJECT / "containers"),
            ],
            check=True,
        )
    return DockerSandbox(settings.image).image


def prepare_runtime(
    settings: Settings, arms: tuple[RecipeArm, ...]
) -> tuple[str, tuple[RecipeArm, ...]]:
    image = resolve_image(settings)
    if not any(arm.transport in ("haiku", "codex") for arm in arms):
        return image, arms
    installed = inspect_claude_cli()[1] if any(arm.transport == "haiku" for arm in arms) else None
    codex = runtime_identity() if any(arm.transport == "codex" for arm in arms) else None
    if settings.subscription_runtime == "pinned":
        if any(
            model.claude_cli != installed
            if model.provider == "claude-cli"
            else model.codex != codex
            for arm in arms
            for model in arm.config.models.values()
            if model.provider in ("claude-cli", "codex")
        ):
            raise ValueError(
                "Pinned subscription CLI differs; install that runtime or explicitly select "
                "--subscription-runtime installed"
            )
        return image, arms
    return image, tuple(
        arm.model_copy(
            update={
                "config": arm.config.model_copy(
                    update={
                        "models": {
                            label: model.model_copy(update={"claude_cli": installed})
                            if model.provider == "claude-cli"
                            else model.model_copy(update={"codex": codex})
                            if model.provider == "codex"
                            else model
                            for label, model in arm.config.models.items()
                        },
                    }
                )
            }
        )
        for arm in arms
    )


def execute(
    arms: tuple[RecipeArm, ...],
    catalog: Catalog,
    selection: Selection,
    settings: Settings,
    recipe: str = "source-control-v1",
) -> LocalClosure:
    output = fresh_raw_output(settings.output)
    instruments = {label: model for arm in arms for label, model in arm.config.models.items()}
    if any(
        m.provider in ("responses", "anthropic") and m.openrouter is None
        for m in instruments.values()
    ):
        raise ValueError(
            "The API spending guard supports OpenRouter; use an explicit OpenRouter "
            "instrument configuration"
        )
    historical_instruments = instruments
    api_keys = {model.key_env for model in instruments.values() if model.openrouter is not None}
    if api_keys and settings.api_spend_limit is None:
        raise ValueError("OpenRouter execution requires an explicit positive --api-spend-limit")
    if len(api_keys) > 1:
        raise ValueError(
            "The shared API guard requires one OpenRouter credential environment variable"
        )
    if any(not os.getenv(key or "") for key in api_keys):
        raise ValueError("OpenRouter credential environment variable is unavailable")
    run_id = "rerun-" + uuid4().hex
    measurements = (settings.measurements_output or PROJECT / "data/runs" / run_id).resolve()
    if measurements.exists():
        raise ValueError("Measurement output already exists; choose a fresh --measurements-output")
    image, arms = prepare_runtime(settings, arms)
    instruments = {label: model for arm in arms for label, model in arm.config.models.items()}
    output.mkdir(parents=True)
    plans: list[tuple[RecipeArm, Plan]] = []
    for arm in arms:
        config = arm.config.model_copy(update={"name": arm.config.name + "-" + run_id})
        plan = freeze(config, catalog, image)
        plans.append((arm, plan))
        _save_new(output / arm.label / "plan.json", plan.model_dump_json(indent=2))
    _save_new(
        output / "run.json",
        LocalRun(
            run_id=run_id,
            recipe=recipe,
            started_at=datetime.now(UTC).isoformat(),
            catalog=str(catalog.root),
            image=image,
            selection=selection,
            subscription_runtime=settings.subscription_runtime,
            workers=settings.workers,
            api_spend_limit=settings.api_spend_limit,
            runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            historical_instruments=historical_instruments,
            arms=tuple(
                LocalArm(
                    label=arm.label, plan=f"{arm.label}/plan.json", scheduled=len(plan.attempts)
                )
                for arm, plan in plans
            ),
            measurements=str(measurements),
        ).model_dump_json(indent=2),
    )
    jobs = tuple(
        BoundAttempt(plan, attempt, catalog, output / arm.label / "attempts" / attempt.id)
        for arm, plan in plans
        for attempt in plan.attempts
    )
    credentials = {
        key: os.environ[key] for model in instruments.values() if (key := model.key_env) is not None
    }
    control, done, interrupted = BatchControl(), Event(), Event()
    state: Literal["completed", "stopped", "failed", "interrupted"] = "failed"
    failure: BaseException | None = None
    monitor: KeyMonitor | None = None
    stop: StopReason | None = None
    try:
        validate_references(catalog, arms, image, output)
        with httpx.Client() as client, ThreadPoolExecutor(max_workers=1) as watchers:
            checks = check_access(instruments, credentials, client)
            _save_new(
                output / "preflight.json",
                TypeAdapter(tuple[AccessCheck, ...]).dump_json(checks).decode(),
            )
            if not all(check.state == "ready" for check in checks):
                raise ValueError(
                    "Model access preflight failed; no implementing attempt was started"
                )
            if api_keys:
                key = credentials[next(iter(api_keys)) or ""]
                response = client.get(
                    "https://openrouter.ai/api/v1/key",
                    headers={"Authorization": "Bearer " + key},
                    timeout=10,
                )
                response.raise_for_status()
                baseline = KeyResponse.model_validate(response.json(parse_float=Decimal)).data.usage
                _save_new(
                    output / "spend-baseline.json",
                    json.dumps({"key_usage_usd": str(baseline), "scope": "fresh key-wide counter"}),
                )
                monitor = KeyMonitor(baseline, client, key, output)
                assert settings.api_spend_limit is not None
                watcher = watchers.submit(
                    watch_spending, monitor, control, settings.api_spend_limit, done, interrupted
                )
            else:
                control.open_admissions()
                watcher = None
            try:
                batch = run_bound_batch(
                    jobs,
                    settings.workers,
                    credentials,
                    lambda job, result: print(f"{job.attempt.id} {result.status}", flush=True),
                    control,
                )
                state = (
                    "completed" if not batch.pending and batch.stopped_reason is None else "stopped"
                )
            finally:
                done.set()
                if watcher is not None:
                    stop = watcher.result()
                    if stop is not None:
                        state = "stopped"
    except BaseException as error:
        failure = error
        state = "interrupted" if isinstance(error, KeyboardInterrupt) else "failed"
        interrupted.set()
        control.cancel()
        done.set()
    results = tuple(
        result
        for arm, plan in plans
        for result in read_results(plan, output / arm.label / "attempts")
    )
    closure = LocalClosure(
        run_id=run_id,
        finished_at=datetime.now(UTC).isoformat(),
        state=state,
        scheduled=len(jobs),
        recorded=len(results),
        pending=len(jobs) - len(results),
        statuses=dict(Counter(result.status for result in results)),
        stop=stop,
        failure_type=type(failure).__name__ if failure is not None else None,
        key_usage_delta_usd=monitor.delta if monitor is not None else None,
    )
    _save_new(output / "closure.json", closure.model_dump_json(indent=2))
    from langbench.history.dataset import export_dataset

    export_dataset(output, measurements)
    print(f"Measurements: {measurements}", flush=True)
    if isinstance(failure, KeyboardInterrupt):
        raise failure
    if failure is not None:
        raise RuntimeError(
            f"Execution stopped ({type(failure).__name__}); local evidence retained at {output}"
        )
    return closure


def preview(arms: tuple[RecipeArm, ...], recipe: str = "source-control-v1") -> Preview:
    rows = tuple(
        ArmPreview(
            label=arm.label,
            population=arm.population,
            transport=arm.transport,
            variants=len(arm.config.variants),
            models=tuple(arm.config.models),
            repetitions=arm.config.repetitions,
            scheduled=len(arm.config.variants) * len(arm.config.models) * arm.config.repetitions,
            interaction=arm.config.interaction,
            completion=arm.config.completion,
            budget=arm.config.budget,
        )
        for arm in arms
    )
    return Preview(recipe=recipe, scheduled=sum(row.scheduled for row in rows), arms=rows)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", dest="operation", action="store_const", const="preview")
    mode.add_argument("--execute", dest="operation", action="store_const", const="execute")
    mode.add_argument("--validate-only", dest="operation", action="store_const", const="validate")
    parser.add_argument("--model", action="append", default=[])
    parser.add_argument("--task", action="append", default=[])
    parser.add_argument(
        "--language",
        action="append",
        default=[],
        choices=("c", "rust", "java", "javascript", "python"),
    )
    parser.add_argument("--repetitions", type=int)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--measurements-output", type=Path)
    parser.add_argument("--image", default="langbench-runtime:java-v1")
    parser.add_argument(
        "--build-image",
        dest="image_preparation",
        action="store_const",
        const="build",
        default="existing",
    )
    parser.add_argument(
        "--subscription-runtime",
        "--claude-runtime",
        dest="subscription_runtime",
        choices=("pinned", "installed"),
        default="pinned",
    )
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--api-spend-limit")
    parser.add_argument(
        "--model-config", type=Path, help="TOML [models] replaces the instrument panel"
    )
    parser.add_argument(
        "--config",
        type=Path,
        help="Run one existing experiment TOML instead of the source-control recipe",
    )
    parser.add_argument(
        "--catalog", type=Path, help="Puzzle catalog for --config; required for that mode"
    )
    args = parser.parse_args(argv)
    try:
        selection = Selection(
            models=tuple(args.model),
            tasks=tuple(args.task),
            languages=tuple(args.language),
            repetitions=args.repetitions,
        )
        if (args.config is None) != (args.catalog is None):
            raise ValueError("--config and --catalog must be supplied together")
        catalog = Catalog(args.catalog or CATALOG)
        config = (
            ExperimentConfig.model_validate(tomllib.loads(args.config.read_text()))
            if args.config
            else None
        )
        recipe = config.name if config else "source-control-v1"
        arms = selected_arms(catalog, selection, instrument_panel(args.model_config), config)
        if args.operation == "preview":
            print(preview(arms, recipe).model_dump_json(indent=2))
            return 0
        if args.output is None:
            raise ValueError("Execution requires a fresh --output directory")
        settings = Settings(
            output=args.output,
            measurements_output=args.measurements_output,
            image=args.image,
            image_preparation=args.image_preparation,
            subscription_runtime=args.subscription_runtime,
            workers=args.workers,
            api_spend_limit=args.api_spend_limit,
        )
        if args.operation == "validate":
            output = fresh_raw_output(settings.output)
            image = resolve_image(settings)
            output.mkdir(parents=True)
            proof = validate_references(catalog, arms, image, output)
            print(f"Validated {len(proof.references)} references; no model calls made")
            return 0
        closure = execute(arms, catalog, selection, settings, recipe)
        return 0 if closure.state == "completed" else 1
    except ValidationError as failure:
        print(
            "Invalid rerun configuration: "
            + ", ".join(
                str(item["loc"]) + " " + item["type"]
                for item in failure.errors(include_input=False)
            ),
            file=sys.stderr,
        )
        return 2
    except (ValueError, RuntimeError) as failure:
        print(str(failure), file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("Interrupted; local evidence and measurements retained", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
