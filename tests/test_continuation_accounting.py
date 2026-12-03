# @feature experiments
# @spec docs/features/experiments.md
"""Retained observations and continued prefixes are each charged once."""

import json
from decimal import Decimal
from pathlib import Path

from langbench.experiments.continuation import ContinuationManifest, ContinuedSlot, RetainedSlot
from scripts import domain_run


def trace(directory: Path, costs: list[str]) -> None:
    directory.mkdir(parents=True)
    (directory / "provider.json").write_text(
        json.dumps(
            [
                {"request": {"model": "test"}, "response": {"usage": {"cost": cost}}}
                for cost in costs
            ]
        )
    )


def test_continuation_counts_retained_and_cumulative_child_trace_once(tmp_path: Path) -> None:
    child = tmp_path / "child"
    retained = tmp_path / "parent" / "retained"
    old_checkpoint = tmp_path / "parent" / "continued-prefix"
    trace(retained, ["0.001"])
    trace(old_checkpoint, ["0.003"])
    trace(child / "continued", ["0.003", "0.004"])

    counted = domain_run.reported_accounting(child, retained_attempts=(retained,))

    assert counted.request_count_lower_bound == 3
    assert counted.reported_usd_subtotal == Decimal("0.008")
    assert counted.complete_reported_cost_total == Decimal("0.008")
    assert counted.unavailable_request_charges == 0


def test_pending_prefix_is_counted_until_child_cumulative_trace_takes_custody(
    tmp_path: Path,
) -> None:
    child = tmp_path / "child"
    parent = tmp_path / "parent"
    trace(parent / "attempts" / "old-retained", ["0.001"])
    trace(parent / "attempts" / "old-pending", ["0.003"])
    manifest = ContinuationManifest.model_construct(
        parent_directory=parent,
        slots=(
            RetainedSlot.model_construct(
                child_attempt_id="new-retained", parent_attempt_id="old-retained"
            ),
            ContinuedSlot.model_construct(
                child_attempt_id="new-pending", parent_attempt_id="old-pending"
            ),
        ),
    )
    before = domain_run.continuation_accounting(child, manifest)
    assert before.reported_usd_subtotal == Decimal("0.004")
    assert before.request_count_lower_bound == 2

    trace(child / "new-pending", ["0.003", "0.004"])
    after = domain_run.continuation_accounting(child, manifest)
    assert after.reported_usd_subtotal == Decimal("0.008")
    assert after.request_count_lower_bound == 3
