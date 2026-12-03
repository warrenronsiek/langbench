# @feature execution
# @spec docs/features/execution.md
# @entrypoint source_packet
# @entrypoint public_feedback
"""Give source revisers complete public context and evaluator-free local feedback."""

from pathlib import Path

from langbench.catalog.models import Record, Variant
from langbench.catalog.store import Catalog
from langbench.execution.grading import Grade, grade_cases
from langbench.execution.sandbox import DockerSandbox


class PublicFile(Record):
    path: str
    content: str


class SourcePacket(Record):
    editable_file: str
    files: tuple[PublicFile, ...]


def source_packet(catalog: Catalog, variant: Variant, workspace: Path) -> str:
    """Read only the authored public inventory, never the evaluator's task record."""
    if not catalog.task(variant.task).examples:
        raise ValueError("source revision requires explicit public examples")
    starter = catalog.directory(variant) / "starter"
    names = {str(path.relative_to(starter)) for path in starter.rglob("*") if path.is_file()}
    names.update(("TASK.md", "public-tests.json"))
    return SourcePacket(
        editable_file=variant.source,
        files=tuple(
            PublicFile(path=name, content=(workspace / name).read_text()) for name in sorted(names)
        ),
    ).model_dump_json()


def public_feedback(
    catalog: Catalog, variant: Variant, source: str, sandbox: DockerSandbox
) -> Grade:
    """Compile and check only the cases explicitly supplied to the implementer."""
    examples = catalog.task(variant.task).examples
    if not examples:
        raise ValueError("source revision requires explicit public examples")
    return grade_cases(catalog, variant, source, sandbox, examples)
