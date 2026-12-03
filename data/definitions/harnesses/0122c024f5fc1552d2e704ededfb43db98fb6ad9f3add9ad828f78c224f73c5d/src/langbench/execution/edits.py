# @feature execution
# @spec docs/features/execution.md
# @entrypoint apply_source_edits
"""Validate one ordered exact-edit revision completely before replacing its file."""

import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from langbench.providers.api import SourceEditsSubmission


def read_editable_source(path: Path) -> str:
    """Read the bounded regular UTF-8 source without newline normalization."""
    if path.is_symlink() or not path.is_file():
        raise ValueError("submission must be a regular source file")
    source = path.read_bytes()
    if len(source) > 262144:
        raise ValueError("submission source too large (maximum 256 KiB)")
    return source.decode("utf-8")


def apply_source_edits(path: Path, submission: SourceEditsSubmission) -> str:
    """Apply sequential unique anchors in memory, then atomically commit valid UTF-8."""
    original = read_editable_source(path)
    source = original
    for index, edit in enumerate(submission.edits, 1):
        edit.old.encode("utf-8")
        edit.new.encode("utf-8")
        start = source.find(edit.old)
        if start < 0 or source.find(edit.old, start + 1) >= 0:
            raise ValueError(f"edit {index} anchor must occur exactly once in the current source")
        source = source[:start] + edit.new + source[start + len(edit.old) :]
    encoded = source.encode("utf-8")
    if len(encoded) > 262144:
        raise ValueError("submission source too large (maximum 256 KiB)")
    if source == original:
        return source
    temporary = None
    try:
        with NamedTemporaryFile(dir=path.parent, prefix=".langbench-edit-", delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(encoded)
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return source
