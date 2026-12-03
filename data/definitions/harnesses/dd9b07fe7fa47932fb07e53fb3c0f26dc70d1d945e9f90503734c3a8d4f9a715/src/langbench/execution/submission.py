# @feature execution
# @spec docs/features/execution.md
# @entrypoint source_packet
# @entrypoint public_feedback
# @boundary Serialized public context and source-edit instructions are explicit JSON packets.
"""Give source revisers complete public context and evaluator-free local feedback."""

import json
from pathlib import Path

from langbench.catalog.models import Record, Variant
from langbench.catalog.store import Catalog
from langbench.execution.edits import read_editable_source
from langbench.execution.grading import Grade, grade_cases
from langbench.execution.sandbox import DockerSandbox


class PublicFile(Record):
    path: str
    content: str


class SourcePacket(Record):
    editable_file: str
    files: tuple[PublicFile, ...]


class SourceEditsPacket(SourcePacket):
    edit_instructions: str


def source_edits_feedback(public: Grade, source_sha256: str) -> str:
    """Acknowledge the exact applied source and only the public grading population."""
    return json.dumps(
        {
            "public_feedback": public.model_dump(mode="json"),
            "applied_source_sha256": source_sha256,
            "instruction": (
                "Return ordered exact edits as JSON against the current source reconstructed "
                "from your successful edits. Empty edits keep the source unchanged. "
                "Public examples do not exhaust the contract."
            ),
        }
    )


def source_edits_packet(catalog: Catalog, variant: Variant, workspace: Path) -> str:
    """Supply complete public context and the new exact ordered edit protocol."""
    public = SourcePacket.model_validate_json(source_packet(catalog, variant, workspace))
    files = tuple(
        item.model_copy(update={"content": read_editable_source(workspace / variant.source)})
        if item.path == variant.source
        else item
        for item in public.files
    )
    return SourceEditsPacket(
        editable_file=variant.source,
        files=files,
        edit_instructions=(
            'Return only {"edits":[{"old":"exact nonempty text","new":"replacement text"},...]}. '
            "There are no tools. Edits affect only the designated editable file; its complete "
            "current source is supplied above. Apply edits in order to the in-memory result of "
            "earlier edits. Every old anchor must occur exactly once, including overlapping "
            "occurrences. Anchors and replacements preserve exact Unicode and line endings. "
            "The entire revision is validated before any file replacement. Any invalid edit "
            "ends the attempt ungraded; there is no fallback to a previous source. The final "
            "source must be valid UTF-8 and at most 262144 bytes. Empty edits are valid and "
            "leave the file unchanged. Later messages provide only public feedback and the "
            "applied source SHA-256; further edits target the source reconstructed by applying "
            "your previous successful edits to this original source."
        ),
    ).model_dump_json()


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
    catalog: Catalog,
    variant: Variant,
    source: str,
    sandbox: DockerSandbox,
    execution_seconds: float = 10,
) -> Grade:
    """Compile and check only the cases explicitly supplied to the implementer."""
    examples = catalog.task(variant.task).examples
    if not examples:
        raise ValueError("source revision requires explicit public examples")
    return grade_cases(catalog, variant, source, sandbox, examples, execution_seconds)
