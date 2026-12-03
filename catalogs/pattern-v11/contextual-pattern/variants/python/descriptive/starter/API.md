# Python module API

The fixed driver imports `solution.py` and calls `unify` once per problem. It
parses and renders the integer protocol. Implement the operation in that module;
preserve the following public immutable data types and their field meanings.

`TypeRecord` is `None` for the base type or a pair `(domain_type, codomain_type)`
of type indices. `types[0]` is `None`; later records are topological arrows.
All sequence fields below are tuples. Each class is a frozen dataclass.

```python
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
    ...
```

`None` means the equations are unsatisfiable. A `Success` must meet all soundness
and principality requirements. Neither raising an exception nor returning an
incomplete result is a mathematical failure verdict. The input objects belong
to the caller and must remain unchanged. Results own their structure, may share
immutable nodes, and must remain valid after later calls. Calls have independent
unknown namespaces and must not affect one another. Module-local helpers are
permitted; the implementation need not use any particular representation
internally. Only `unify` and the declared public data types form this interface.
