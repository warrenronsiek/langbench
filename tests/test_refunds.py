# @feature catalog
# @spec docs/features/catalog.md
# @boundary Maintenance refund fixtures and independent evaluator oracles are not solver context.
import json
import runpy
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pytest

from langbench.catalog.store import Catalog

AUTHOR = Path("catalogs/maintenance-v3/author_refunds.py")
ROOT = Path("catalogs/maintenance-v3")


def test_partial_refund_oracle_matches_hand_computed_original_charge_and_residuals() -> None:
    module = runpy.run_path(str(AUTHOR))
    oracle = cast(Callable[[str], str], module["oracle"])
    line = "1 3 11 5 1000 5000 150 7 100 3 101 1000 1000 6 0 0 0 10 1 0 1 8 2 0 0"
    expected = (
        "3 1 1 303 0 100 203 0 0 303 303 3 262 26 3 3 262 26 "
        "1 1 303 97 100 203 97 0 206 303 3 262 26 3 2 175 18 "
        "1 3 303 100 100 203 100 203 0 303 3 262 26 3 0 0 0"
    )
    assert oracle(line) == expected


def test_refund_oracle_hand_witnesses_tax_ties_coupon_ties_and_last_unit_conservation() -> None:
    module = runpy.run_path(str(AUTHOR))
    oracle = cast(Callable[[str], str], module["oracle"])
    tax = list(map(int, oracle("2 1 0 0 0 0 0 0 0 1 15 0 1000 1 25 0 1000 5 77 0 0").split()))
    assert tax[3] == 44  # 1.5 -> 2 and 2.5 -> 2, both half-even.
    assert [tax[13], tax[20]] == [2, 2]
    coupon = list(map(int, oracle("3 1 1 0 0 0 0 0 0 1 1 0 0 1 1 0 0 1 1 0 0 5 78 0 0").split()))
    assert [coupon[12 + 7 * item] for item in range(3)] == [0, 1, 1]
    result = list(
        map(
            int,
            oracle(
                "1 4 11 5 1000 5000 150 7 100 3 101 1000 1000 "
                "6 81 0 0 10 82 0 1 10 83 0 1 10 84 0 1"
            ).split(),
        )
    )
    receipts = [result[1 + index * 17 : 1 + (index + 1) * 17] for index in range(4)]
    assert [receipt[8] for receipt in receipts] == [303, 206, 108, 0]
    assert [receipt[6] + receipt[7] for receipt in receipts] == [0, 97, 195, 303]
    assert receipts[-1][1] == 3 and receipts[-1][6:8] == [100, 203]


def test_refund_family_retains_balanced_cases_public_legacy_and_exact_authoring() -> None:
    catalog = Catalog(ROOT)
    task = catalog.task("partial-refunds")
    assert len(task.cases) == 100 and len(task.examples) == 3
    assert sum(case.kind == "regression" for case in task.cases) == 50
    assert len({case.stdin for case in task.cases}) == 100
    assert sum(len(case.stdout.encode()) + 1 for case in task.cases) < 125000
    assert not {case.stdin for case in task.examples} & {case.stdin for case in task.cases}
    variants = [variant for variant in catalog.variants() if variant.task == task.id]
    assert len(variants) == 8
    for variant in variants:
        source = catalog.directory(variant) / "starter" / variant.source
        assert source.stat().st_size < 262144
        if variant.language == "python":
            assert 200 <= len(source.read_text().splitlines()) <= 350
    result = subprocess.run(
        [sys.executable, str(AUTHOR), "--check"], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.integration
def test_refund_native_gold_baseline_public_and_fault_mutations() -> None:
    from langbench.execution.grading import FixtureValidation, grade, grade_cases
    from langbench.execution.sandbox import DockerSandbox

    catalog = Catalog(ROOT)
    sandbox = DockerSandbox("langbench-runtime:pilot")
    baseline_outputs = None
    for variant in catalog.variants():
        if variant.task != "partial-refunds":
            continue
        starter = (catalog.directory(variant) / "starter" / variant.source).read_text()
        validation = FixtureValidation(
            variant=variant.id,
            reference=grade(catalog, variant, catalog.reference(variant), sandbox),
            starter=grade(catalog, variant, starter, sandbox),
        )
        assert validation.valid, validation.model_dump_json()
        actual = [case.actual for case in validation.starter.cases]
        if baseline_outputs is None:
            baseline_outputs = actual
        assert actual == baseline_outputs
        public = grade_cases(
            catalog,
            variant,
            catalog.reference(variant),
            sandbox,
            catalog.task(variant.task).examples,
        )
        assert public.success, public.model_dump_json()
    variant = catalog.variant("partial-refunds/python/descriptive")
    reference = catalog.reference(variant)
    for mutation in json.loads((ROOT / "partial-refunds" / "mutations.json").read_text()):
        assert reference.count(mutation["old"]) == 1
        mutant = reference.replace(mutation["old"], mutation["new"])
        grade_result = grade(catalog, variant, mutant, sandbox)
        assert grade_result.build.exit_code == 0
        assert grade_result.execution is not None and grade_result.execution.exit_code == 0
        assert not grade_result.success, mutation["id"]
