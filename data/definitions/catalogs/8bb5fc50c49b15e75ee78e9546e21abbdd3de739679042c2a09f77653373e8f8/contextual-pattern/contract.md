# Contextual pattern unification

Implement `unify(problem)` in the supplied term module. Return failure exactly
when the equations have no solution; otherwise return a principal substitution.
The operation supports incomplete terms in a typed language or proof assistant.

## Types, contexts, and unknowns

Types are a base type `o` and arrows `A -> B`. Type equality is structural.
`order(o)=0`; `order(A->B)=max(order(A)+1,order(B))`. All types have order at
most two. Constants have distinct integer identities and declared types; there
are no equations between constants.

A context lists variable types oldest first. Variable index zero denotes the
newest variable, so index `i` has type `context[len(context)-1-i]`. Extending a
context by `A` appends `A`. Local variables are rigid: unification cannot assign
to them. Each equation has its own context and two terms of the same type.

Each original unknown `M` declares an ordered parameter context `[A0,...,Ak-1]`
and has result type `o`. Its assignment is a term of type `o` in precisely that
context. Its only access to an equation's local variables is through the
parameters explicitly supplied at an occurrence.

## Terms and equality

There are four term constructors:

* `Lam(A, body)`: if the body has type `B` in the context extended by `A`,
  the term has type `A -> B`.
* `Bound(i, args)`: its head is local variable `i`.
* `Const(c, args)`: its head is constant `c`.
* `Meta(m, indices)`: its head is unknown `m`.

For a `Bound` or `Const` head of type `A0 -> ... -> An-1 -> o`, the argument
list has exactly `n` terms; term `j` has type `Aj`. Its result type is `o`.
For a `Meta` with parameter context `[A0,...,Ak-1]`, the list has exactly `k`
distinct in-scope variable indices. The variable at position `j` has type `Aj`.
Its result type is `o`. The indices can be permuted and need not include every
variable in the current context. Function-typed variables can be parameters.

All input terms are well typed and in this normal form. In particular, a term
of function type is a lambda; rigid heads are fully applied to return `o`.
The parameter indices of a `Meta` denote a contextual renaming and are not term
arguments requiring eta expansion.

To instantiate `Meta(M,[i0,...,ik-1])`, insert M's assigned term and simultaneously
replace its formal parameter at position `j` by the occurrence's local variable
`ij`. Formal parameter position zero is the oldest parameter, so its variable
index in an assignment with `k` parameters is `k-1`. A lambda inside the
assignment introduces a new variable and shifts the inserted ambient indices.
Instantiation must avoid capture, and applies recursively to nested unknowns.

Two terms are equal when their fully instantiated normal forms are structurally
equal. Lambda variable names have no meaning beyond the indices. Equivalently,
desugar each unknown into a function applied to its contextual parameters and
compare modulo alpha, beta, and eta equality in the simply typed lambda calculus.
Here assignments only rename formal variables; they do not replace a formal
variable by an arbitrary lambda. Explicit general beta reduction is unnecessary.

## Successful result

A success declares residual unknowns and gives one assignment for each original
unknown, in original declaration order. Each assignment has type `o` in that
original unknown's parameter context. It may contain constants, its context's
variables, nested lambdas, and declared residual unknowns. It contains no
original unknowns. Residual unknowns obey the same declaration and occurrence
rules as original unknowns, but have no assignments. Every declared residual
must occur in at least one returned assignment. Residual identities and parameter
orders have no externally significant meaning.

The assignments must make both sides of every equation equal. They must also be
principal: for every sound substitution `theta` of the original unknowns, there
must be a substitution `rho` of the returned residual unknowns such that
`theta(M) = rho(result(M))` for every original unknown `M`, using the equality
above. The other substitution may introduce its own fresh unknowns. Thus the
result preserves all freedom left by the equations. Choosing one arbitrary
constant is insufficient when other choices remain possible. An unconstrained
unknown must retain its freedom through a residual unknown.

At most as many residuals as original unknowns may be declared. A residual may
have at most the maximum original unknown arity, or zero when there are no
original unknowns. Returned assignments contain at most 4,096 total term nodes.
When a problem is solvable, a principal result within these representation bounds
is promised to exist. No particular solving algorithm, equation-processing
order, residual naming, or parameter order is required.

Failure returns no assignments or residual declarations. There is no timeout,
partial, approximate, or unknown mathematical result.

## Input bounds

There are at most sixteen types, eight constants, eight original unknowns, and
eight equations. Each original parameter context and each equation's ambient
context has at most six variables. There are at most 192 total input term nodes
and at most eight nested lambdas. Type indices and arrow structure satisfy the
schema; every input type has order at most two. Counts and indices are
nonnegative. All supplied problems satisfy the typing and normal-form promises.

The API and wire representations are specified in API.md and SCHEMA.md.


---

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


---

# Integer protocol

The fixed driver reads one complete problem from each nonempty input line and
writes one complete result line. Tokens are base-ten integers separated by ASCII
spaces or tabs. Lines use LF or CRLF; the last input line may omit its newline.
All integers are nonnegative and have at most eight decimal digits. Leading zeros
are permitted. There is no other text. Input lines are at most 16,384 bytes before
their line ending. Output uses space-separated integers and one trailing LF.
The benchmark supplies only valid problems within CONTRACT.md's bounds.

Lists below are concatenations of tokens. A `term` is recursively encoded.

## Problem

`1 T type1 ... type(T-1) C constant_types M meta_declarations E equations`

The first token is protocol version 1. `1 <= T <= 16`. Type zero is `o` and has
no record. Type `i`, for `1 <= i < T`, is a pair `domain codomain`, both less
than `i`, denoting that arrow type. No pair is repeated; thus type identities are
unique for their structural types. All type orders are at most two.
The table contains the computed type of every input term and subterm, including
each lambda's complete result arrow type and every type's component types.

`0 <= C <= 8`; `constant_types` is exactly `C` type indices, declaring constants
numbered `0,...,C-1`.

`0 <= M <= 8`; each meta declaration is `K p0 ... p(K-1)`, where `0 <= K <= 6`
and each `pj` is a type index. These are original unknowns numbered `0,...,M-1`.
Parameter type order is oldest first and may contain repetitions.

`0 <= E <= 8`; each equation is
`K context_type0 ... context_type(K-1) left_term right_term`, where `0 <= K <= 6`
and the context is oldest first. Its two terms have the same type.

## Terms

* `0 A body`: a lambda with parameter type index `A` and term `body`.
* `1 I N arg0 ... arg(N-1)`: bound-variable head index `I` with `N` term arguments.
* `2 C N arg0 ... arg(N-1)`: constant head identity `C` with `N` term arguments.
* `3 M K i0 ... i(K-1)`: unknown identity `M` with `K` variable indices. `K`
  matches the declaration's arity. These are integers, not recursive term nodes.

The node count includes each lambda, rigid-head occurrence, and unknown
occurrence, and all recursively encoded term arguments. Parameter indices and
types do not add term nodes. A bound index is relative to the whole current
context, including lambdas surrounding that occurrence.

## Result

Failure is exactly `0`.

Success is `1 R residual_declarations M image0 ... image(M-1)`.

`0 <= R <= M`. Each residual declaration has the same `K type0 ... type(K-1)`
shape as an input unknown declaration. Each arity is at most the maximum original
arity, or zero if `M=0`. The repeated `M` must equal the input count. Image `j`
is a term of type `o` in original unknown `j`'s parameter context.

In result terms, the unknown constructor's identity refers only to residuals
`0,...,R-1`. This is a separate namespace from the input original unknowns. There
are no assignments for residuals and no original-unknown occurrences in images.
All output terms follow the same typing and normal-form rules. All residuals
occur in the images. The combined image-node count is at most 4,096.

Correct principal results can differ in bytes. Residual declaration order,
identity, and parameter order can vary when corresponding occurrences vary
consistently. Any principal result satisfying CONTRACT.md is accepted.
