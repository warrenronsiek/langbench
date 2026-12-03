# @feature experiments
# @spec docs/features/experiments.md
# @boundary Synthetic catalog manifests exercise domain and representation decoding.
from collections import Counter
from pathlib import Path

import pytest
from pydantic import ValidationError

from langbench.catalog.models import Case, Task, Variant
from langbench.catalog.store import Catalog
from langbench.experiments.matrix import cells
from langbench.experiments.plan import ExperimentConfig, freeze
from langbench.providers.api import ModelConfig


def domain_catalog(root: Path) -> Catalog:
    for domain in ["cs", "business"]:
        task_id = domain + "-example"
        directory = root / task_id
        directory.mkdir(parents=True)
        task = Task.model_validate(
            {
                "id": task_id,
                "title": task_id,
                "domain": domain,
                "cases": [
                    Case(id="one", kind="feature", requirement="sample", stdin="", stdout="0")
                ],
            }
        )
        (directory / "task.json").write_text(task.model_dump_json())
        for language, suffix in [
            ("python", "py"),
            ("javascript", "mjs"),
            ("rust", "rs"),
            ("c", "h"),
        ]:
            for representation in ["plain", "golfed"]:
                variant = Variant.model_validate(
                    {
                        "task": task_id,
                        "language": language,
                        "representation": representation,
                        "source": "solution." + suffix,
                        "build": "",
                        "run": "program",
                    }
                )
                path = directory / "variants" / language / representation
                (path / "starter").mkdir(parents=True)
                (path / "variant.json").write_text(variant.model_dump_json(exclude_none=True))
                (path / "starter" / variant.source).write_text("public specimen")
                (directory / "contract.md").write_text("Public change request")
    return Catalog(root)


def test_domains_are_crossed_with_every_model_language_and_representation(tmp_path: Path) -> None:
    catalog = domain_catalog(tmp_path / "catalog")
    config = ExperimentConfig(
        name="crossed-domains",
        models={
            str(i): ModelConfig(provider="responses", model="instrument-" + str(i))
            for i in range(4)
        },
        repetitions=3,
    )
    plan = freeze(config, catalog, "sha256:" + "a" * 64)
    assert len(plan.attempts) == 192
    exported = cells(plan, catalog)
    populations = Counter(
        (cell.domain, cell.language, cell.representation, cell.model_label) for cell in exported
    )
    assert len(populations) == 64
    assert set(populations.values()) == {1}
    assert all(cell.attempts == 3 and cell.naming is None for cell in exported)
    assert {attempt.domain for attempt in plan.attempts} == {"cs", "business"}
    variant = catalog.variant("business-example/rust/golfed")
    assert variant.condition == "golfed"
    assert catalog.directory(variant).name == "golfed"


def test_legacy_naming_and_new_representation_are_not_silently_conflated() -> None:
    fields = dict(
        task="sample", language="python", source="solution.py", build="", run="python3 runner.py"
    )
    legacy = Variant.model_validate({**fields, "naming": "short"})
    assert legacy.condition == "short" and legacy.representation is None
    with pytest.raises(ValidationError, match="exactly one"):
        Variant.model_validate({**fields, "naming": "short", "representation": "golfed"})
    with pytest.raises(ValidationError, match="exactly one"):
        Variant.model_validate(fields)


def test_legacy_name_projection_stays_nonnullable_without_renaming_representation() -> None:
    fields = dict(task="sample", language="python", source="solution.py", build="", run="program")
    old = Variant.model_validate({**fields, "naming": "short"})
    new = Variant.model_validate({**fields, "representation": "golfed"})
    assert old.naming == "short" and old.model_dump()["naming"] == "short"
    assert (
        new.legacy_naming is None
        and new.model_dump(exclude_none=True)["representation"] == "golfed"
    )
    assert "naming" not in new.model_dump(exclude_none=True)
    with pytest.raises(ValueError, match="no naming treatment"):
        _ = new.naming


def test_compile_gated_completion_is_explicit_and_only_for_agentic_shell() -> None:
    model = ModelConfig(provider="responses", model="instrument")
    config = ExperimentConfig(
        name="compile-test", models={"one": model}, completion="compile-gated"
    )
    assert config.completion == "compile-gated"
    assert ExperimentConfig(name="legacy", models={"one": model}).completion == "model-stop"
    with pytest.raises(ValidationError, match="agentic-shell"):
        ExperimentConfig(
            name="invalid",
            models={"one": model},
            interaction="source-revision",
            completion="compile-gated",
        )
