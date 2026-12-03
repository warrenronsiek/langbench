# @feature execution
# @spec docs/features/execution.md
# @entrypoint WorkspaceEditor
# @boundary Typed file operations return JSON for the Responses tool transport.
"""Edit the materialized public solution without launching any process."""

import hashlib
import json
from pathlib import Path

from langbench.execution.edits import apply_source_edits, read_editable_source
from langbench.providers.api import SourceEdit, SourceEditsSubmission
from langbench.providers.workspace import ListFiles, ReadFile, WriteSolution, workspace_request


class WorkspaceEditor:
    def __init__(self, workspace: Path, editable_file: str, output_limit: int) -> None:
        self._files = {
            path.relative_to(workspace).as_posix(): path
            for path in workspace.rglob("*")
            if path.is_file()
        }
        self._editable_file = editable_file
        self._solution = self._files[editable_file]
        self._output_limit = output_limit

    def perform(self, name: str, arguments: str) -> str:
        try:
            operation = workspace_request(name, arguments)
            if isinstance(operation, ListFiles):
                return json.dumps(
                    {"files": sorted(self._files), "editable_file": self._editable_file}
                )
            if isinstance(operation, ReadFile):
                path = self._files.get(operation.path.removeprefix("/work/"))
                if path is None:
                    raise ValueError("not a public file")
                source = read_editable_source(path)
                remaining = source[operation.offset :]
                chunk = remaining.encode()[: self._output_limit].decode(errors="ignore")
                if remaining and not chunk:
                    return json.dumps({"error": "output limit is smaller than the next character"})
                return json.dumps(
                    {
                        "text": chunk,
                        "next_offset": operation.offset + len(chunk)
                        if len(chunk) < len(remaining)
                        else None,
                    }
                )
            if isinstance(operation, WriteSolution):
                read_editable_source(self._solution)
                encoded = operation.source.encode()
                if len(encoded) > 262144:
                    raise ValueError("submission source too large (maximum 256 KiB)")
                self._solution.write_bytes(encoded)
            else:
                source = apply_source_edits(
                    self._solution,
                    SourceEditsSubmission(
                        edits=(SourceEdit(old=operation.old, new=operation.new),)
                    ),
                )
                encoded = source.encode()
            return json.dumps({"applied_source_sha256": hashlib.sha256(encoded).hexdigest()})
        except (ValueError, UnicodeError) as failure:
            return json.dumps({"error": str(failure)[: self._output_limit]})
