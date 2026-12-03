# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint configurations
# @boundary Prospective configurations reuse exact prior model and budget definitions.
"""Freeze the 6,000-attempt CS correction and implementation-source control matrix."""

import argparse
import json
import tomllib
from pathlib import Path
from typing import Literal

from langbench.catalog.models import ProblemDomain, Record, Representation
from langbench.catalog.store import Catalog
from langbench.cli import _save_new
from langbench.execution.sandbox import DockerSandbox
from langbench.experiments.plan import ExperimentConfig, freeze

Population = Literal["cs-existing", "no-implementation"]
Transport = Literal["openrouter", "haiku"]
POPULATIONS: tuple[Population, ...] = ("cs-existing", "no-implementation")
TRANSPORTS: tuple[Transport, ...] = ("openrouter", "haiku")
PROJECT = Path(__file__).resolve().parents[1]
PRIOR = {
    "openrouter": PROJECT / "experiments/check-feedback-v1/java-checked.toml",
    "haiku": PROJECT / "experiments/haiku-feedback-v1/raw.toml",
}


class ArmConfiguration(Record):
    label: str
    population: Population
    transport: Transport
    config: ExperimentConfig


def configurations(catalog: Catalog) -> tuple[ArmConfiguration, ...]:
    from langbench.catalog.separation import validate_private_case_separation

    validate_private_case_separation(catalog)
    domains = {task.id: task.domain for task in catalog.tasks}
    if (
        list(domains.values()).count(ProblemDomain.CS) != 10
        or list(domains.values()).count(ProblemDomain.BUSINESS) != 10
    ):
        raise ValueError("Expected exactly ten CS and ten business families")
    variants = {
        "cs-existing": tuple(
            sorted(
                v.id
                for v in catalog.variants()
                if domains[v.task] == "cs"
                and v.representation in (Representation.PLAIN, Representation.GOLFED)
            )
        ),
        "no-implementation": tuple(
            sorted(
                v.id
                for v in catalog.variants()
                if v.representation == Representation.NO_IMPLEMENTATION
            )
        ),
    }
    languages = ("python", "javascript", "rust", "c", "java")
    expected = {
        "cs-existing": {
            f"{task}/{language}/{representation}"
            for task, domain in domains.items()
            if domain == ProblemDomain.CS
            for language in languages
            for representation in ("plain", "golfed")
        },
        "no-implementation": {
            f"{task}/{language}/no-implementation" for task in domains for language in languages
        },
    }
    if any(set(variants[population]) != expected[population] for population in POPULATIONS):
        raise ValueError("Both populations require the complete task/language/source product")
    prior = {
        transport: ExperimentConfig.model_validate(tomllib.loads(path.read_text()))
        for transport, path in PRIOR.items()
    }
    if prior["openrouter"].budget != prior["haiku"].budget:
        raise ValueError("Prior instrument budgets differ")
    return tuple(
        ArmConfiguration(
            label=f"{population}-{completion}-{transport}",
            population=population,
            transport=transport,
            config=prior[transport].model_copy(
                update={
                    "name": f"source-control-{population}-{completion}-{transport}-v1",
                    "interaction": "workspace-edit",
                    "completion": "model-stop" if completion == "raw" else "compile-gated",
                    "variants": variants[population],
                    "parallelism": 8 if transport == "openrouter" else 1,
                }
            ),
        )
        for population in POPULATIONS
        for completion in ("raw", "checked")
        for transport in TRANSPORTS
    )


def prepare(catalog_path: Path, image: str, output: Path) -> Path:
    catalog = Catalog(catalog_path)
    runtime = DockerSandbox(image).image
    arms = configurations(catalog)
    paths = []
    for arm in arms:
        directory = output / arm.label
        config = arm.config
        header = "\n".join(
            (
                f"name = {json.dumps(config.name)}",
                'interaction = "workspace-edit"',
                f"completion = {json.dumps(config.completion)}",
                f"repetitions = {config.repetitions}",
                f"parallelism = {config.parallelism}",
                f"seed = {config.seed}",
                "variants = " + json.dumps(config.variants, indent=2),
                "\n[budget]",
                *(
                    f"{key} = {json.dumps(value)}"
                    for key, value in config.budget.model_dump().items()
                ),
            )
        )
        prior_text = PRIOR[arm.transport].read_text()
        text = header + "\n\n[models." + prior_text.split("[models.", 1)[1]
        if ExperimentConfig.model_validate(tomllib.loads(text)) != config:
            raise ValueError("Exported TOML differs from the configured instrument")
        _save_new(directory / "config.toml", text)
        _save_new(
            directory / "plan.json", freeze(config, catalog, runtime).model_dump_json(indent=2)
        )
        paths.append(
            {
                "label": arm.label,
                "population": arm.population,
                "transport": arm.transport,
                "plan": str((directory / "plan.json").resolve()),
                "output": str(directory.resolve()),
                "definition": str((directory / "attempts/_definition/nexus-plan.json").resolve()),
            }
        )
    template = output / "study-template.json"
    _save_new(template, json.dumps({"catalog": str(catalog.root), "arms": paths}, indent=2))
    return template


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--image", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(prepare(args.catalog, args.image, args.output))


if __name__ == "__main__":
    main()
