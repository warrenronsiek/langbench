# @feature catalog
# @spec docs/features/catalog.md
# @boundary Control fixtures retain legacy specimen bytes and explicit visible examples.
import hashlib
import json
import tomllib
from pathlib import Path

from langbench.catalog.models import Naming
from langbench.catalog.store import Catalog
from langbench.experiments.plan import ExperimentConfig, freeze

CONTROL_ROOT = Path("catalogs/source-controls")
EXAMPLES = {
    "workflow": (
        ("1 2 4 0 0 2 0 0 0 1 0", "succeeded:2"),
        ("1 1 3 3 0 0 0 1 0", "cancelled:0"),
        ("2 1 0", "pending:0 pending:0"),
    ),
    "expressions": (("1+2*3", "7"), ("2*3^2+1", "19"), ("2^3^2", "512")),
}


def test_source_controls_preserve_legacy_specimens_and_only_publish_visible_examples() -> None:
    catalog = Catalog(CONTROL_ROOT)
    baseline = Catalog(Path("tasks"))
    assert len(catalog.variants()) == 16
    assert {task.id for task in catalog.tasks} == set(EXAMPLES)
    for task in catalog.tasks:
        assert task.cases == baseline.task(task.id).cases
        assert tuple((case.stdin, case.stdout) for case in task.examples) == EXAMPLES[task.id]
        contract = (CONTROL_ROOT / task.id / "contract.md").read_text()
        for case in task.examples:
            assert f"`{case.stdin}` => `{case.stdout}`" in contract
        original = Path("tasks") / task.id
        copied = CONTROL_ROOT / task.id
        expected = {
            str(path.relative_to(original)) for path in original.rglob("*") if path.is_file()
        }
        assert {
            str(path.relative_to(copied)) for path in copied.rglob("*") if path.is_file()
        } == expected
        for relative in expected - {"task.json"}:
            assert (copied / relative).read_bytes() == (original / relative).read_bytes()


def test_source_control_plan_has_sixteen_three_revision_subscription_attempts() -> None:
    config = ExperimentConfig.model_validate(
        tomllib.loads(Path("experiments/source-controls-v2/config.toml").read_text())
    )
    catalog = Catalog(CONTROL_ROOT)
    plan = freeze(config, catalog, "sha256:mock")
    assert config.interaction == "source-revision"
    assert len(config.variants) == 8 and len(plan.attempts) == 16
    assert config.repetitions == 1 and config.parallelism == 4
    assert all(
        catalog.variant(identifier).naming == Naming.DESCRIPTIVE for identifier in config.variants
    )
    assert {model.model for model in config.models.values()} == {"gpt-6.1-terra", "gpt-6-luna"}
    assert all(model.provider == "codex" for model in config.models.values())
    assert config.budget.max_turns == 3
    assert config.budget.max_output_tokens == "provider-default"
    assert config.budget.max_reported_tokens == 180000
    assert config.budget.max_seconds == 600


def test_source_control_provenance_pins_original_and_transformed_manifest_bytes() -> None:
    provenance = json.loads((CONTROL_ROOT / "provenance.json").read_text())
    assert provenance["purpose"] == "source-revision engineering controls; not a benchmark cohort"
    records = provenance["artifacts"]
    assert len(records) == sum(
        1 for family in EXAMPLES for path in (Path("tasks") / family).rglob("*") if path.is_file()
    )
    for record in records:
        source = Path(record["source_path"])
        control = Path(record["control_path"])
        assert record["source_sha256"] == hashlib.sha256(source.read_bytes()).hexdigest()
        assert record["control_sha256"] == hashlib.sha256(control.read_bytes()).hexdigest()
        if source.name == "task.json":
            assert (
                record["transformation"]
                == "add typed examples already visible in unchanged contract"
            )
        else:
            assert record["transformation"] == "byte-identical"
            assert record["source_sha256"] == record["control_sha256"]
