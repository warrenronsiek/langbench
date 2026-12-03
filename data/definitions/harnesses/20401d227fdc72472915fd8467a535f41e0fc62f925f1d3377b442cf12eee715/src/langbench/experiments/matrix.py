# @feature experiments
# @spec docs/features/experiments.md
# @entrypoint cells
from collections import defaultdict

from langbench.catalog.models import ProblemDomain, Record, Representation
from langbench.catalog.store import Catalog
from langbench.experiments.plan import Plan


class MatrixCell(Record):
    task: str
    language: str
    naming: str | None
    representation: Representation | None = None
    domain: ProblemDomain | None = None
    structure: str
    model_label: str
    provider: str
    requested_model: str
    reasoning_effort: str | None
    repetitions: tuple[int, ...]
    attempts: int
    interaction: str
    context: str = "complete-public-module"
    feedback: str = "compile-and-execute"


def cells(plan: Plan, catalog: Catalog) -> tuple[MatrixCell, ...]:
    groups: dict[tuple[str, str], list[int]] = defaultdict(list)
    for attempt in plan.attempts:
        groups[(attempt.variant, attempt.model)].append(attempt.repetition)
    output: list[MatrixCell] = []
    for (variant_id, label), repetitions in sorted(groups.items()):
        variant = catalog.variant(variant_id)
        model = plan.config.models[label]
        output.append(
            MatrixCell(
                task=variant.task,
                language=variant.language,
                naming=variant.legacy_naming,
                representation=variant.representation,
                domain=catalog.task(variant.task).domain,
                structure=variant.structure,
                model_label=label,
                provider=model.provider,
                requested_model=model.model,
                reasoning_effort=model.reasoning_effort,
                repetitions=tuple(sorted(repetitions)),
                attempts=len(repetitions),
                interaction=plan.config.interaction,
                feedback=(
                    "compiler-only-completion-gate"
                    if plan.config.completion == "compile-gated"
                    else "compiler-and-public-examples"
                    if plan.config.interaction in ("source-revision", "source-edits")
                    else "file-operations-only"
                    if plan.config.interaction == "workspace-edit"
                    else "compile-and-execute"
                ),
            )
        )
    return tuple(output)
