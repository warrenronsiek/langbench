# @feature catalog
# @spec docs/features/catalog.md
"""Validated experiment specimens; serialized input stops here."""

from enum import StrEnum
from typing import Literal, TypeAlias

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Language(StrEnum):
    """The four languages enumerated by the held domain-study producers."""

    PYTHON = "python"
    JAVASCRIPT = "javascript"
    RUST = "rust"
    C = "c"


SpecimenLanguage: TypeAlias = Language | Literal["java"]


class Naming(StrEnum):
    DESCRIPTIVE = "descriptive"
    SHORT = "short"


class ProblemDomain(StrEnum):
    CS = "cs"
    BUSINESS = "business"


class Representation(StrEnum):
    PLAIN = "plain"
    GOLFED = "golfed"
    NO_IMPLEMENTATION = "no-implementation"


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
    domain: ProblemDomain | None = None


class Variant(Record):
    model_config = ConfigDict(extra="forbid", frozen=True, serialize_by_alias=True)
    task: str
    language: SpecimenLanguage
    legacy_naming: Naming | None = Field(default=None, alias="naming")
    representation: Representation | None = None
    source: str = Field(pattern=r"^solution\.(py|mjs|rs|h|java)$")
    build: str
    run: str
    structure: str = "explicit-control-flow"

    @model_validator(mode="after")
    def validate_code_condition(self) -> "Variant":
        if (self.legacy_naming is None) == (self.representation is None):
            raise ValueError("exactly one of naming and representation is required")
        return self

    @property
    def condition(self) -> Naming | Representation:
        if self.representation is not None:
            return self.representation
        return self.naming

    @property
    def naming(self) -> Naming:
        """Historical naming is a separate treatment, never an alias for golfing."""
        if self.legacy_naming is None:
            raise ValueError("representation variants have no naming treatment")
        return self.legacy_naming

    @property
    def id(self) -> str:
        return f"{self.task}/{self.language}/{self.condition}"
