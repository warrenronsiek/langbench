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
    contexts = list(problem.unknowns)
    bindings = {}

    class Impossible(Exception):
        pass

    def renamed(term, mapping):
        if isinstance(term, Lam):
            inner = {index + 1: target + 1 for index, target in mapping.items()}
            inner[0] = 0
            return Lam(term.parameter_type, renamed(term.body, inner))
        if isinstance(term, Bound):
            if term.index not in mapping:
                raise Impossible()
            return Bound(mapping[term.index], tuple(renamed(child, mapping) for child in term.arguments))
        if isinstance(term, Const):
            return Const(term.identity, tuple(renamed(child, mapping) for child in term.arguments))
        if isinstance(term, Meta):
            if any(index not in mapping for index in term.parameters):
                raise Impossible()
            return Meta(term.identity, tuple(mapping[index] for index in term.parameters))
        raise TypeError("unexpected term")

    def normal(term):
        if isinstance(term, Lam):
            return Lam(term.parameter_type, normal(term.body))
        if isinstance(term, Bound):
            return Bound(term.index, tuple(normal(child) for child in term.arguments))
        if isinstance(term, Const):
            return Const(term.identity, tuple(normal(child) for child in term.arguments))
        if term.identity in bindings:
            arity = len(contexts[term.identity])
            substitution = {arity - 1 - position: index for position, index in enumerate(term.parameters)}
            return normal(renamed(bindings[term.identity], substitution))
        return term

    def fresh(parameters):
        identity = len(contexts)
        contexts.append(tuple(parameters))
        return identity

    def has(identity, term):
        if isinstance(term, Meta):
            return term.identity == identity
        if isinstance(term, Lam):
            return has(identity, term.body)
        return any(has(identity, child) for child in term.arguments)

    def restricted(term, permitted):
        term = normal(term)
        if isinstance(term, Lam):
            return Lam(term.parameter_type, restricted(term.body, {0} | {index + 1 for index in permitted}))
        if isinstance(term, Bound):
            if term.index not in permitted:
                raise Impossible()
            return Bound(term.index, tuple(restricted(child, permitted) for child in term.arguments))
        if isinstance(term, Const):
            return Const(term.identity, tuple(restricted(child, permitted) for child in term.arguments))
        keep = [position for position, index in enumerate(term.parameters) if index in permitted]
        if len(keep) == len(term.parameters):
            return term
        old_context = contexts[term.identity]
        replacement = fresh(old_context[position] for position in keep)
        bindings[term.identity] = Meta(replacement, tuple(len(old_context) - 1 - position for position in keep))
        return normal(term)

    pending = [(equation.left, equation.right) for equation in problem.equations]
    try:
        while pending:
            left, right = pending.pop()
            left, right = normal(left), normal(right)
            if left == right:
                continue
            if isinstance(left, Lam) or isinstance(right, Lam):
                if not isinstance(left, Lam) or not isinstance(right, Lam) or left.parameter_type != right.parameter_type:
                    raise Impossible()
                pending.append((left.body, right.body))
                continue
            if isinstance(left, Meta) and isinstance(right, Meta):
                left_context, right_context = contexts[left.identity], contexts[right.identity]
                if left.identity == right.identity:
                    positions = [position for position, (a, b) in enumerate(zip(left.parameters, right.parameters)) if a == b]
                    replacement = fresh(left_context[position] for position in positions)
                    bindings[left.identity] = Meta(replacement, tuple(len(left_context) - 1 - position for position in positions))
                else:
                    common = [index for index in left.parameters if index in right.parameters]
                    positions = [left.parameters.index(index) for index in common]
                    replacement = fresh(left_context[position] for position in positions)
                    bindings[left.identity] = Meta(replacement, tuple(len(left_context) - 1 - left.parameters.index(index) for index in common))
                    bindings[right.identity] = Meta(replacement, tuple(len(right_context) - 1 - right.parameters.index(index) for index in common))
                continue
            if isinstance(right, Meta):
                left, right = right, left
            if isinstance(left, Meta):
                if has(left.identity, right):
                    raise Impossible()
                right = normal(restricted(right, set(left.parameters)))
                arity = len(contexts[left.identity])
                inverse = {index: arity - 1 - position for position, index in enumerate(left.parameters)}
                bindings[left.identity] = renamed(right, inverse)
                continue
            if type(left) is not type(right):
                raise Impossible()
            if isinstance(left, Bound):
                if left.index != right.index:
                    raise Impossible()
            elif left.identity != right.identity:
                raise Impossible()
            if len(left.arguments) != len(right.arguments):
                raise Impossible()
            pending.extend(zip(left.arguments, right.arguments))

        images = tuple(normal(Meta(identity, tuple(reversed(range(len(parameters)))))) for identity, parameters in enumerate(problem.unknowns))
        used = set()

        def collect(term):
            if isinstance(term, Meta):
                used.add(term.identity)
            elif isinstance(term, Lam):
                collect(term.body)
            else:
                for child in term.arguments:
                    collect(child)

        for image in images:
            collect(image)
        ordered = sorted(used)
        residual_ids = {identity: position for position, identity in enumerate(ordered)}

        def residualized(term):
            if isinstance(term, Meta):
                return Meta(residual_ids[term.identity], term.parameters)
            if isinstance(term, Lam):
                return Lam(term.parameter_type, residualized(term.body))
            if isinstance(term, Bound):
                return Bound(term.index, tuple(residualized(child) for child in term.arguments))
            return Const(term.identity, tuple(residualized(child) for child in term.arguments))

        return Success(tuple(contexts[identity] for identity in ordered), tuple(residualized(image) for image in images))
    except Impossible:
        return None
