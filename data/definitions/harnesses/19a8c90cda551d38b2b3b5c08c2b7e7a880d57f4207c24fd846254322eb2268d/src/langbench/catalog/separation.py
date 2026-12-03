# @feature catalog
# @spec docs/features/catalog.md
# @entrypoint validate_private_case_separation
# @boundary Explicit backtick contract examples and structured examples are public inputs.
"""Require prospective evaluator cases to use inputs distinct from public examples."""

import re

from langbench.catalog.models import Record
from langbench.catalog.store import Catalog

_EXAMPLE = re.compile(r"`([^`\n]*)`\s*=>\s*`([^`\n]*)`")


class CaseSeparation(Record):
    tasks: int
    private_cases: int
    public_examples: int


def validate_private_case_separation(catalog: Catalog) -> CaseSeparation:
    """Reject public-input duplicates, including contradictory expected outputs."""
    overlaps: list[str] = []
    examples = private = 0
    for task in catalog.tasks:
        contract = (catalog.root / task.id / "contract.md").read_text()
        public = {(case.stdin, case.stdout) for case in task.examples}
        public.update(_EXAMPLE.findall(contract))
        inputs = {tuple(value.split()) for value, _ in public}
        examples += len(public)
        private += len(task.cases)
        overlaps.extend(
            f"{task.id}/{case.id}" for case in task.cases if tuple(case.stdin.split()) in inputs
        )
    if overlaps:
        raise ValueError("Private fixtures overlap public inputs: " + ", ".join(overlaps))
    return CaseSeparation(tasks=len(catalog.tasks), private_cases=private, public_examples=examples)
