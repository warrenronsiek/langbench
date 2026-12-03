# @feature providers
# @spec docs/features/providers.md
# @entrypoint workspace_request
# @boundary Native function schemas and JSON arguments cross the Responses boundary.
"""The file operations available to an editing-only Responses session."""

from pydantic import Field, JsonValue

from langbench.catalog.models import Record


class ListFiles(Record):
    pass


class ReadFile(Record):
    path: str
    offset: int = Field(ge=0, strict=True)


class WriteSolution(Record):
    source: str


class ReplaceText(Record):
    old: str = Field(min_length=1)
    new: str


WorkspaceRequest = ListFiles | ReadFile | WriteSolution | ReplaceText

_OPERATIONS: dict[str, tuple[type[WorkspaceRequest], str]] = {
    "list_files": (ListFiles, "List public files and identify the editable solution file."),
    "read_file": (
        ReadFile,
        "Read a public file. Start at character offset 0 and use next_offset to continue.",
    ),
    "write_solution": (WriteSolution, "Replace the designated solution file with complete source."),
    "replace_text": (
        ReplaceText,
        "Replace one exact, unique occurrence of old in the designated solution file with new.",
    ),
}


def workspace_request(name: str, arguments: str) -> WorkspaceRequest:
    if name not in _OPERATIONS:
        raise ValueError("unknown file operation")
    return _OPERATIONS[name][0].model_validate_json(arguments)


def workspace_tools() -> list[JsonValue]:
    tools: list[JsonValue] = []
    for name, (request, description) in _OPERATIONS.items():
        schema = request.model_json_schema()
        schema.setdefault("required", [])
        tools.append(
            {
                "type": "function",
                "name": name,
                "description": description,
                "strict": True,
                "parameters": schema,
            }
        )
    return tools
