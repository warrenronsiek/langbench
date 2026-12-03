# @feature catalog
# @spec docs/features/catalog.md
# @boundary Trusted evaluator authoring exports and generated business specimens are data.
import json
import runpy
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

ROOT = Path("catalogs/domain-cross-v1")
FAMILIES = (
    "purchase-approvals",
    "loyalty-redemptions",
    "warranty-eligibility",
    "order-release",
    "hotel-stay-charges",
)


def author() -> dict[str, Any]:
    return runpy.run_path(str(ROOT / "author_business_b.py"))


def test_business_b_oracles_obey_independently_hand_checked_domain_rules() -> None:
    oracle = author()["oracle"]
    assert (
        oracle(
            "purchase-approvals", [100000, 10000, 5000, 1000, 10000, 50000, 80000, 60000, 120000]
        )
        == "95000 9500 54500 0 1 0"
    )
    assert (
        oracle("loyalty-redemptions", [1000, 500, 200, 900, 10000, 2000, 1000, 10, 1000, 1000])
        == "800 80 10920 0 500"
    )
    assert (
        oracle("loyalty-redemptions", [100000, 0, 0, 100000, 1000, 9000, 0, 10, 1000, 0])
        == "1000 100 9900 99000 0"
    )
    assert (
        oracle(
            "warranty-eligibility",
            [100, 200, 500, 365, 30, 10000, 20000, 30000, 20000, 5000, 1, 100000, 10000],
        )
        == "0 0 5000 0"
    )
    assert (
        oracle(
            "warranty-eligibility",
            [100, 200, 495, 365, 30, 10000, 20000, 35000, 20000, 5000, 1, 100000, 10000],
        )
        == "1 0 0 90000"
    )
    assert (
        oracle(
            "order-release",
            [50000, 10000, 5000, 5000, 30000, 60000, 40000, 4000, 1000, 10000, 0, 0, 0],
        )
        == "30000 30000 35000 0 5000"
    )
    assert (
        oracle("hotel-stay-charges", [10, 15, 12, 10000, 3, 1000, 1000, 2000, 50000])
        == "5 3 27000 2700 31700 0 18300"
    )
    assert (
        oracle("hotel-stay-charges", [10, 15, 17, 10000, 3, 1000, 1000, 2000, 50000])
        == "5 7 63000 6300 71300 21300 0"
    )


def test_business_b_has_business_context_matched_conditions_and_exact_regeneration() -> None:
    for family in FAMILIES:
        folder = ROOT / ("business-" + family)
        task = json.loads((folder / "task.json").read_text())
        assert task["domain"] == "business"
        assert len(task["cases"]) == 65
        assert {case["kind"] for case in task["cases"]} == {"regression", "feature"}
        assert len({case["stdin"] for case in task["cases"]}) == 65
        assert not {c["stdin"] for c in task["cases"]} & {c["stdin"] for c in task["examples"]}
        assert len((folder / "contract.md").read_text()) < 700
        for language, extension in [
            ("python", "py"),
            ("javascript", "mjs"),
            ("rust", "rs"),
            ("c", "h"),
        ]:
            base = folder / "variants" / language
            readable = base / "plain/starter" / ("solution." + extension)
            terse = base / "golfed/starter" / ("solution." + extension)
            assert len(terse.read_text()) < 0.68 * len(readable.read_text())
            assert len(terse.read_text().splitlines()) < 0.6 * len(
                readable.read_text().splitlines()
            )
            assert (base / "plain/starter/README.md").read_bytes() == (
                base / "golfed/starter/README.md"
            ).read_bytes()
            assert len((base / "plain/starter/README.md").read_text()) > 1000
            for condition in ["plain", "golfed"]:
                metadata = json.loads((base / condition / "variant.json").read_text())
                assert metadata["representation"] == condition and "naming" not in metadata
                assert (base / condition / "reference" / ("solution." + extension)).exists()
    result = subprocess.run(
        [sys.executable, str(ROOT / "author_business_b.py"), "--check"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_warranty_fixtures_keep_odometer_history_physically_ordered() -> None:
    task = json.loads((ROOT / "business-warranty-eligibility/task.json").read_text())
    for case in task["cases"] + task["examples"]:
        values = [int(value) for value in case["stdin"].split()]
        assert values[7] >= values[5]
        if values[1] > 0:
            assert values[7] >= values[6]


@pytest.mark.integration
@pytest.mark.parametrize("family", FAMILIES)
def test_business_b_native_gold_legacy_and_golf_equivalence(family: str) -> None:
    from langbench.catalog.store import Catalog
    from langbench.execution.grading import FixtureValidation, grade, grade_cases
    from langbench.execution.sandbox import DockerSandbox

    catalog = Catalog(ROOT)
    sandbox = DockerSandbox("langbench-runtime:pilot", output_limit=8192)
    baselines: dict[str, list[str | None]] = {}
    for variant in catalog.variants():
        if variant.task != "business-" + family:
            continue
        starter = (catalog.directory(variant) / "starter" / variant.source).read_text()
        reference = grade(catalog, variant, catalog.reference(variant), sandbox, 10)
        baseline = grade(catalog, variant, starter, sandbox, 10)
        validation = FixtureValidation(variant=variant.id, reference=reference, starter=baseline)
        assert validation.valid, validation.model_dump_json()
        public = grade_cases(
            catalog,
            variant,
            catalog.reference(variant),
            sandbox,
            catalog.task(variant.task).examples,
            10,
        )
        assert public.success, public.model_dump_json()
        observed = [case.actual for case in baseline.cases]
        assert observed == baselines.setdefault(variant.task, observed)
