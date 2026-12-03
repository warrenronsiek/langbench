# @feature experiments
# @spec docs/features/experiments.md
# @boundary Frozen-model configuration fixtures validate the prospective cross product.
from pathlib import Path

from langbench.catalog.store import Catalog
from scripts.source_control_matrix import configurations


def test_source_control_schedules_all_6000_new_coordinates() -> None:
    catalog = Catalog(Path("catalogs/source-control-v1"))
    arms = configurations(catalog)
    assert len(arms) == 8
    assert sum(len(arm.config.variants) * len(arm.config.models) * 3 for arm in arms) == 6000
    assert {arm.population for arm in arms} == {"cs-existing", "no-implementation"}
    assert all(arm.config.interaction == "workspace-edit" for arm in arms)
    assert {arm.config.completion for arm in arms} == {"model-stop", "compile-gated"}
    assert {len(arm.config.variants) for arm in arms} == {100}
    assert {len(arm.config.models) for arm in arms} == {1, 4}
    assert all(arm.config.repetitions == 3 for arm in arms)
