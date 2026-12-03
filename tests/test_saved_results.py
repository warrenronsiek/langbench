# @feature experiments
# @spec docs/features/experiments.md
from pathlib import Path

import pytest

from langbench.catalog.store import Catalog
from langbench.experiments.plan import ExperimentConfig, freeze
from langbench.experiments.runner import AttemptResult
from langbench.providers.api import ModelConfig


def test_saved_result_reader_reuses_exact_plan_binding_validation(tmp_path: Path) -> None:
    from langbench.experiments.results import read_results

    catalog = Catalog(Path("tasks"))
    plan = freeze(
        ExperimentConfig(
            name="saved",
            models={"one": ModelConfig(provider="responses", model="one")},
            variants=(catalog.variants()[0].id,),
            repetitions=1,
        ),
        catalog,
        "sha256:expected",
    )
    result = AttemptResult(
        attempt=plan.attempts[0],
        started_at="now",
        image=plan.image,
        catalog_digest=plan.catalog_digest,
        harness_digest=plan.harness_digest,
        prompt_digest="p",
        source_digest=None,
        status="budget_exhausted",
        error=None,
        turns=(),
        tool_calls=0,
        implementation_seconds=0,
        grade=None,
        total_tokens=None,
        cost_usd=None,
    )
    folder = tmp_path / result.attempt.id
    folder.mkdir()
    target = folder / "result.json"
    target.write_text(result.model_dump_json())
    assert read_results(plan, tmp_path) == (result,)
    target.write_text(result.model_copy(update={"image": "wrong"}).model_dump_json())
    with pytest.raises(ValueError, match="do not belong"):
        read_results(plan, tmp_path)
