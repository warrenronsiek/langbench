# @feature catalog
# @spec docs/features/catalog.md
# @boundary Retained CS specimens and generated representation fixtures are data.
import json
import runpy
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import pytest

ROOT = Path("catalogs/domain-cross-v1")
FAMILIES = (
    "cache",
    "configuration",
    "expressions",
    "intervals",
    "inventory",
    "ledger",
    "planner",
    "policy",
    "streaming",
    "workflow",
)
LANGUAGES = ("python", "javascript", "rust", "c")


def test_cs_domain_has_all_ten_tasks_and_both_real_code_representations() -> None:
    from langbench.catalog.store import Catalog

    catalog = Catalog(ROOT)
    selected = {task.id for task in catalog.tasks if task.id.startswith("cs-")}
    assert selected == {"cs-" + family for family in FAMILIES}
    for family in FAMILIES:
        folder = ROOT / ("cs-" + family)
        original = Path("tasks") / family
        task = json.loads((folder / "task.json").read_text())
        old = json.loads((original / "task.json").read_text())
        assert task["domain"] == "cs" and task["cases"] == old["cases"]
        assert task.get("examples", []) == old.get("examples", [])
        assert (folder / "contract.md").read_bytes() == (original / "contract.md").read_bytes()
        for language in LANGUAGES:
            plain = folder / "variants" / language / "plain"
            terse = folder / "variants" / language / "golfed"
            metadata = json.loads((plain / "variant.json").read_text())
            source = metadata["source"]
            assert metadata["representation"] == "plain" and "naming" not in metadata
            assert json.loads((terse / "variant.json").read_text())["representation"] == "golfed"
            for revision in ("starter", "reference"):
                p, g = (
                    (plain / revision / source).read_bytes(),
                    (terse / revision / source).read_bytes(),
                )
                assert (
                    p
                    == (
                        original / "variants" / language / "descriptive" / revision / source
                    ).read_bytes()
                )
                assert len(g) < len(p) and len(g.splitlines()) < len(p.splitlines())
            runners = [p for p in (plain / "starter").iterdir() if p.name != source]
            assert all(p.read_bytes() == (terse / "starter" / p.name).read_bytes() for p in runners)


def test_cs_authoring_preserves_lexical_boundaries_and_exact_regeneration() -> None:
    author: dict[str, Any] = runpy.run_path(str(ROOT / "author_cs.py"))
    compact = author["compact_native"]
    assert compact("#include <stdio.h>\nint f(int a,int b){return a- -b;}\n", "c").startswith(
        "#include <stdio.h>\n"
    )
    assert "a- -b" in compact("int f(int a,int b){return a- -b;}", "c")
    assert "&'a str" in compact("fn f<'a>(x: &'a str)->&'a str{x}", "rust")
    assert '"a b"' in compact('const x="a b"; // comment\nreturn x;', "javascript")
    assert "/\\s+/" in compact("const x=s.split(/\\s+/);", "javascript")
    result = subprocess.run(
        [sys.executable, str(ROOT / "author_cs.py"), "--check"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.integration
def test_cs_all_native_references_and_golfed_starters_are_behaviorally_matched() -> None:
    from langbench.catalog.store import Catalog
    from langbench.execution.grading import FixtureValidation, grade
    from langbench.execution.sandbox import DockerSandbox

    catalog = Catalog(ROOT)
    sandbox = DockerSandbox("langbench-runtime:pilot", output_limit=8192)
    variants = [v for v in catalog.variants() if v.task.startswith("cs-")]
    assert len(variants) == 80

    def check(variant: Any) -> tuple[str, str, str, tuple[str | None, ...]]:
        directory = catalog.directory(variant)
        source = (directory / "starter" / variant.source).read_text()
        reference = grade(catalog, variant, catalog.reference(variant), sandbox)
        baseline = grade(catalog, variant, source, sandbox)
        validation = FixtureValidation(variant=variant.id, reference=reference, starter=baseline)
        assert validation.valid, validation.model_dump_json()
        return (
            variant.task,
            str(variant.language),
            str(variant.condition),
            tuple(c.actual for c in baseline.cases),
        )

    with ThreadPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(check, variants))
    baseline: dict[tuple[str, str], tuple[str | None, ...]] = {}
    for task, language, condition, observed in results:
        key = (task, language)
        assert observed == baseline.setdefault(key, observed), (task, language, condition)
