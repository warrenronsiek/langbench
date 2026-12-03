# @feature catalog
# @spec docs/features/catalog.md
from pathlib import Path

import pytest

from langbench.catalog.store import Catalog

FAMILIES = {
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


def test_ten_families_have_balanced_language_and_naming_cells() -> None:
    catalog = Catalog(Path("tasks"))
    assert {task.id for task in catalog.tasks} == FAMILIES
    assert len(catalog.variants()) == 80
    for task in catalog.tasks:
        cells = {
            (variant.language, variant.naming)
            for variant in catalog.variants()
            if variant.task == task.id
        }
        assert len(cells) == 8
        assert len(task.cases) >= 40
        assert {case.kind for case in task.cases} == {"regression", "feature"}


def test_expansion_preserves_authoring_oracles_and_public_materialization(tmp_path: Path) -> None:
    catalog = Catalog(Path("tasks"))
    assert Path("tasks/author_expansion.py").is_file()
    for family in FAMILIES - {"ledger", "intervals", "policy"}:
        variant = catalog.variant(f"{family}/python/descriptive")
        workspace = tmp_path / family
        catalog.materialize(variant, workspace)
        assert {path.name for path in workspace.iterdir()} == {
            "TASK.md",
            "solution.py",
            "runner.py",
        }
        contract = (workspace / "TASK.md").read_text()
        assert "Visible examples:" in contract
        assert "author_expansion" not in contract


def test_retained_oracles_reproduce_fixtures_and_public_examples() -> None:
    import re
    import runpy
    from collections.abc import Callable
    from typing import cast

    authored = runpy.run_path("tasks/author_expansion.py")
    oracles = cast(dict[str, Callable[[str], str]], authored["ALL_ORACLES"])
    contracts = {family: (Path("tasks") / family / "contract.md").read_text() for family in oracles}
    files = cast(Callable[[], dict[Path, str]], authored["authored_files"])()
    for path, content in files.items():
        assert path.read_text() == content, path
    for family, oracle in oracles.items():
        for case in Catalog(Path("tasks")).task(family).cases:
            assert oracle(case.stdin) == case.stdout, (family, case.id)
        examples = re.findall(r"^- `([^`]+)` => `([^`]+)`$", contracts[family], re.MULTILINE)
        assert len(examples) >= 3, family
        for stdin, stdout in examples:
            assert oracle(stdin) == stdout, (family, stdin)


def test_new_starters_are_pre_feature_implementations_without_constant_branch_stubs() -> None:
    import re

    catalog = Catalog(Path("tasks"))
    for variant in catalog.variants():
        if variant.task in {"ledger", "intervals", "policy"}:
            continue
        source = (catalog.directory(variant) / "starter" / variant.source).read_text()
        assert not re.search(
            r"\b(?:if|elif)\s*(?:\(\s*)?(?:True|False|true|false|0|1)\s*[:{)]", source
        ), variant.id


@pytest.mark.integration
def test_naming_and_language_variants_preserve_the_same_baseline_behavior() -> None:
    from langbench.execution.grading import grade
    from langbench.execution.sandbox import DockerSandbox

    catalog = Catalog(Path("tasks"))
    sandbox = DockerSandbox("langbench-runtime:pilot")
    observed: dict[str, tuple[str | None, ...]] = {}
    for variant in catalog.variants():
        source = (catalog.directory(variant) / "starter" / variant.source).read_text()
        result = grade(catalog, variant, source, sandbox)
        assert result.build.exit_code == 0, (variant.id, result.build)
        assert result.execution is not None and result.execution.exit_code == 0
        outputs = tuple(case.actual for case in result.cases)
        if variant.task in observed:
            assert outputs == observed[variant.task], variant.id
        else:
            observed[variant.task] = outputs
