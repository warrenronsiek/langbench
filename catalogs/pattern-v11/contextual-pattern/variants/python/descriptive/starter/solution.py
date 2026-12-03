from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Lam:
    parameter_type: int
    body: Term


@dataclass(frozen=True)
class Bound:
    index: int
    arguments: tuple[Term, ...]


@dataclass(frozen=True)
class Const:
    identity: int
    arguments: tuple[Term, ...]


@dataclass(frozen=True)
class Meta:
    identity: int
    parameters: tuple[int, ...]


Term = Lam | Bound | Const | Meta


@dataclass(frozen=True)
class Equation:
    context: tuple[int, ...]
    left: Term
    right: Term


@dataclass(frozen=True)
class Problem:
    types: tuple[None | tuple[int, int], ...]
    constants: tuple[int, ...]
    unknowns: tuple[tuple[int, ...], ...]
    equations: tuple[Equation, ...]


@dataclass(frozen=True)
class Success:
    residuals: tuple[tuple[int, ...], ...]
    images: tuple[Term, ...]


def unify(problem: Problem) -> Success | None:
    return None
