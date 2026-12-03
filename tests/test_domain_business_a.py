# @feature catalog
# @spec docs/features/catalog.md
# @boundary Model-authored business fixtures and retained evaluator authoring are data.
import json
import runpy
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

ROOT = Path("catalogs/domain-cross-v1")
FAMILIES = (
    "vehicle-quotes",
    "subscription-invoices",
    "return-refunds",
    "freight-billing",
    "inventory-promises",
)


def author() -> dict[str, Any]:
    return runpy.run_path(str(ROOT / "author_business_a.py"))


def test_business_a_has_real_public_context_and_balanced_equivalent_conditions() -> None:
    for family in FAMILIES:
        folder = ROOT / ("business-" + family)
        task = json.loads((folder / "task.json").read_text())
        assert task["domain"] == "business"
        assert len(task["cases"]) >= 50
        assert {c["kind"] for c in task["cases"]} == {"regression", "feature"}
        assert len({c["stdin"] for c in task["cases"]}) == len(task["cases"])
        assert not {c["stdin"] for c in task["examples"]} & {c["stdin"] for c in task["cases"]}
        for language, extension in [
            ("python", "py"),
            ("javascript", "mjs"),
            ("rust", "rs"),
            ("c", "h"),
        ]:
            plain = folder / "variants" / language / "plain"
            golfed = folder / "variants" / language / "golfed"
            for condition in (plain, golfed):
                meta = json.loads((condition / "variant.json").read_text())
                assert meta["representation"] == condition.name and "naming" not in meta
                public = condition / "starter"
                assert (public / "README.md").read_text() == (
                    plain / "starter/README.md"
                ).read_text()
                assert len((public / "README.md").read_text()) > 700
                assert (condition / "reference" / ("solution." + extension)).exists()
            full = (plain / "starter" / ("solution." + extension)).read_text()
            terse = (golfed / "starter" / ("solution." + extension)).read_text()
            assert len(terse) < len(full) * 0.68
            assert len(terse.splitlines()) < len(full.splitlines()) * 0.60
            assert "v0" not in full


def test_business_a_oracles_have_independently_hand_checked_domain_witnesses() -> None:
    oracle = author()["oracle"]
    assert (
        oracle("vehicle-quotes", [2000000, 100000, 50000, 600000, 800000, 100000, 1000, 20000, 1])
        == "200000 1300000 130000 2100000 0"
    )
    assert (
        oracle("subscription-invoices", [0, 30, 0, 20, 10, 3000, 3, 1, 600, 1000, 500])
        == "20 2000 800 280 500 2580 0"
    )
    assert oracle("return-refunds", [3, 2, 1, 100, 11, 1000, 1, 25]) == "1 34 4 0 25 63"
    assert (
        oracle("freight-billing", [2, 100, 250, 1000, 40, 50, 1500, 10, 10, 10, 500, 30, 30, 30])
        == "8 800 80 920 870 0"
    )
    assert oracle("inventory-promises", [20, 5, 8, 10, 99, 15, 1, 6, 5]) == "7 7 8 0"
    result = subprocess.run(
        [sys.executable, str(ROOT / "author_business_a.py"), "--check"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.integration
@pytest.mark.parametrize("family", FAMILIES)
def test_business_a_all_native_references_starters_and_golf_equivalence(family: str) -> None:
    from langbench.catalog.store import Catalog
    from langbench.execution.grading import FixtureValidation, grade, grade_cases
    from langbench.execution.sandbox import DockerSandbox

    catalog = Catalog(ROOT)
    sandbox = DockerSandbox("langbench-runtime:pilot", output_limit=8192)
    outputs: dict[tuple[str, str], list[str | None]] = {}
    for variant in catalog.variants():
        if variant.task != "business-" + family:
            continue
        source = (catalog.directory(variant) / "starter" / variant.source).read_text()
        reference = grade(catalog, variant, catalog.reference(variant), sandbox)
        baseline = grade(catalog, variant, source, sandbox)
        validation = FixtureValidation(variant=variant.id, reference=reference, starter=baseline)
        assert validation.valid, validation.model_dump_json()
        examples = grade_cases(
            catalog,
            variant,
            catalog.reference(variant),
            sandbox,
            catalog.task(variant.task).examples,
        )
        assert examples.success, examples.model_dump_json()
        key = (variant.task, "baseline")
        observed = [c.actual for c in baseline.cases]
        assert observed == outputs.setdefault(key, observed)
