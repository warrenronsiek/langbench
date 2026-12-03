# @feature catalog
# @spec docs/features/catalog.md
from pathlib import Path

import pytest


def test_catalog_has_matched_naming_variants_and_public_only_materialization(
    tmp_path: Path,
) -> None:
    from langbench.catalog.store import Catalog

    catalog = Catalog(Path("tasks"))
    assert {task.id for task in catalog.tasks} == {
        "ledger",
        "intervals",
        "policy",
        "configuration",
        "planner",
        "streaming",
        "expressions",
        "inventory",
        "cache",
        "workflow",
    }
    variants = catalog.variants()
    assert len(variants) == 80
    for task in catalog.tasks:
        assert {case.kind for case in task.cases} == {"regression", "feature"}
        assert len(task.cases) >= 20
    variant = catalog.variant("ledger/python/descriptive")
    workspace = tmp_path / "solver"
    catalog.materialize(variant, workspace)
    assert (workspace / "TASK.md").exists()
    assert (workspace / "solution.py").exists()
    assert not any(
        "reference" in str(path) or "hidden" in str(path) for path in workspace.rglob("*")
    )
    assert "@feature" not in (workspace / "solution.py").read_text()
    assert catalog.variant("ledger/python/short").run == variant.run


def test_catalog_rejects_path_traversal(tmp_path: Path) -> None:
    from langbench.catalog.store import Catalog

    with pytest.raises(ValueError, match="unknown variant"):
        Catalog(Path("tasks")).variant("../../secret")
