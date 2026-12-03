# @feature catalog
# @spec docs/features/catalog.md
"""Validated experiment specimens; serialized input stops here."""

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Language(StrEnum):
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    RUST = "rust"
    C = "c"


class Naming(StrEnum):
    DESCRIPTIVE = "descriptive"
    SHORT = "short"


class Case(Record):
    id: str
    kind: str = Field(pattern="^(regression|feature)$")
    requirement: str
    stdin: str
    stdout: str


class Task(Record):
    id: str = Field(pattern="^[a-z][a-z0-9-]*$")
    title: str
    cases: tuple[Case, ...]
    examples: tuple[Case, ...] = ()


class Variant(Record):
    task: str
    language: Language
    naming: Naming
    source: str = Field(pattern=r"^solution\.(py|mjs|rs|h)$")
    build: str
    run: str
    structure: str = "explicit-control-flow"

    @property
    def id(self) -> str:
        return f"{self.task}/{self.language}/{self.naming}"
