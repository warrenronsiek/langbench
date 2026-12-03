# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint read_results
# @boundary Saved attempt JSON is validated against the exact frozen plan.
"""Read durable outcomes without restarting or regrading an implementation."""

from pathlib import Path

from langbench.experiments.plan import Plan
from langbench.experiments.runner import AttemptResult


def read_results(plan: Plan, directory: Path) -> tuple[AttemptResult, ...]:
    results = tuple(
        AttemptResult.model_validate_json(path.read_text())
        for path in sorted(directory.glob("*/result.json"))
    )
    ids: set[str] = set()
    for result in results:
        if (
            result.attempt not in plan.attempts
            or result.attempt.id in ids
            or result.catalog_digest != plan.catalog_digest
            or result.harness_digest != plan.harness_digest
            or result.image != plan.image
        ):
            raise ValueError("results are duplicated or do not belong to this plan")
        ids.add(result.attempt.id)
        if not (directory / result.attempt.id / "result.json").is_file():
            raise ValueError("result directory name must match its attempt ID")
    return results
