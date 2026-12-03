# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint freeze
# @boundary Experiment TOML and frozen plan JSON are validated at entry.
import hashlib
import itertools
import random
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, model_validator

from langbench.catalog.models import ProblemDomain, Record
from langbench.catalog.store import Catalog
from langbench.providers.api import ModelConfig


class Budget(Record):
    max_turns: int = Field(default=12, ge=1, le=100)
    max_output_tokens: Annotated[int, Field(ge=1)] | Literal["provider-default"] = 4096
    max_reported_tokens: int = Field(default=60000, ge=1)
    max_seconds: float = Field(default=240, gt=0)
    tool_seconds: float = Field(default=20, gt=0)
    runtime_output_bytes: int = Field(default=131072, ge=1, le=1048576)
    program_seconds: float = Field(default=10, gt=0, le=60)


class ExperimentConfig(Record):
    name: str = Field(pattern="^[a-z][a-z0-9-]*$")
    interaction: Literal["agentic-shell", "source-revision", "source-edits", "workspace-edit"] = (
        "agentic-shell"
    )
    completion: Literal["model-stop", "compile-gated"] = "model-stop"
    models: dict[str, ModelConfig] = Field(min_length=1)
    repetitions: int = Field(default=3, ge=1, le=100)
    parallelism: int = Field(default=4, ge=1, le=8)
    seed: int = 20261031
    variants: tuple[str, ...] = ()
    budget: Budget = Budget()

    @model_validator(mode="after")
    def validate_transport_budget(self) -> "ExperimentConfig":
        if self.completion == "compile-gated" and self.interaction not in (
            "agentic-shell",
            "workspace-edit",
        ):
            raise ValueError("compile-gated completion requires agentic-shell or workspace-edit")
        if self.interaction == "workspace-edit" and any(
            model.provider not in ("responses", "claude-cli") for model in self.models.values()
        ):
            raise ValueError("workspace-edit requires Responses or Claude CLI models")
        transports = {
            model.provider if model.provider in ("codex", "claude-cli") else "api"
            for model in self.models.values()
        }
        if len(transports) > 1:
            raise ValueError("Different transport families require separate plans")
        if "claude-cli" in transports and self.interaction != "workspace-edit":
            raise ValueError("Claude CLI requires workspace-edit interaction")
        if "codex" in transports:
            if self.budget.max_output_tokens != "provider-default":
                raise ValueError("Codex requires explicit max_output_tokens = 'provider-default'")
        elif self.budget.max_output_tokens == "provider-default":
            raise ValueError("API and Claude CLI instruments require an explicit output-token cap")
        return self


class Attempt(Record):
    id: str
    variant: str
    model: str
    repetition: int
    domain: ProblemDomain | None = None


class Plan(Record):
    schema_version: int = 1
    config: ExperimentConfig
    image: str
    catalog_digest: str
    harness_digest: str
    attempts: tuple[Attempt, ...]


def tree_digest(root: Path) -> str:
    return _evidence_digest(
        {
            str(path.relative_to(root)): path.read_bytes()
            for path in sorted(root.rglob("*"))
            if path.is_file() and "__pycache__" not in path.parts
        }
    )


def harness_evidence_files() -> dict[str, bytes]:
    """One inventory binds execution source and dependency/runtime definitions to its archive."""
    source = Path(__file__).resolve().parents[1]
    project = source.parents[1]
    files = {
        "harness/" + str(path.relative_to(source)): path.read_bytes()
        for path in sorted(source.rglob("*"))
        if path.is_file() and "__pycache__" not in path.parts
    }
    for filename in (
        "uv.lock",
        "pyproject.toml",
        "containers/Dockerfile",
        "containers/Dockerfile.java",
    ):
        files[filename] = (project / filename).read_bytes()
    return files


def _evidence_digest(files: dict[str, bytes]) -> str:
    digest = hashlib.sha256()
    for filename, contents in sorted(files.items()):
        digest.update(filename.encode() + b"\0")
        digest.update(contents + b"\0")
    return digest.hexdigest()


def freeze(config: ExperimentConfig, catalog: Catalog, image: str) -> Plan:
    identifiers = config.variants or tuple(variant.id for variant in catalog.variants())
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("duplicate variants in experiment")
    for identifier in identifiers:
        catalog.variant(identifier)
    catalog_digest = tree_digest(catalog.root)
    harness_digest = _evidence_digest(harness_evidence_files())
    identity = config.model_dump_json() + image + catalog_digest + harness_digest
    attempts = [
        Attempt(
            id=hashlib.sha256(f"{identity}:{variant}:{model}:{repetition}".encode()).hexdigest()[
                :20
            ],
            variant=variant,
            model=model,
            repetition=repetition,
            domain=catalog.task(catalog.variant(variant).task).domain,
        )
        for variant, model, repetition in itertools.product(
            identifiers,
            sorted(config.models),
            range(config.repetitions),
        )
    ]
    random.Random(config.seed).shuffle(attempts)
    return Plan(
        config=config,
        image=image,
        catalog_digest=catalog_digest,
        harness_digest=harness_digest,
        attempts=tuple(attempts),
    )


def validate_plan(plan: Plan, catalog: Catalog) -> None:
    if tree_digest(catalog.root) != plan.catalog_digest:
        raise ValueError("catalog changed after plan freeze; create a new plan")
    if freeze(plan.config, catalog, plan.image) != plan:
        raise ValueError("harness or plan changed after freeze; create a new plan")
