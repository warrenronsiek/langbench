"""Independent bounded principal-substitution observer (trusted evaluator only).

No unification algorithm or native/candidate execution is used here. The supplied
oracle answer's principality remains an external, independently held obligation.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
from typing import Mapping

# Node = (constructor, head/type, children-or-contextual-variable-spine).
Node = tuple[int, int, tuple]
Context = tuple[int, ...]


class RepresentationError(ValueError):
    """Not a complete result in the public, typed representation."""


class ScopeError(ValueError):
    """A one-way matching binding requires a variable outside its spine."""


@dataclass(frozen=True)
class Problem:
    types: tuple[tuple[int, int] | None, ...]
    constants: Context
    metas: tuple[Context, ...]
    equations: tuple[tuple[Context, Node, Node], ...]


@dataclass(frozen=True)
class Result:
    residuals: tuple[Context, ...] | None
    images: tuple[Node, ...]


@dataclass(frozen=True)
class Assessment:
    behavioral_success: bool
    strict_semantic_failure: bool
    complete_semantic_output: bool
    reason: str


class Reader:
    def __init__(self, source: str, node_limit: int):
        line = source.removesuffix('\n').removesuffix('\r')
        if not re.fullmatch(r'[ \t]*[0-9]{1,8}(?:[ \t]+[0-9]{1,8})*[ \t]*', line):
            raise RepresentationError('invalid integer wire')
        # At most 4096 nodes, 8 metas and 6 parameters. Bound token allocation.
        if len(line) > 400000:
            raise RepresentationError('wire exceeds representation envelope')
        self.tokens = [int(x) for x in line.split()]
        self.position = 0
        self.nodes = 0
        self.node_limit = node_limit

    def integer(self, maximum: int | None = None) -> int:
        if self.position == len(self.tokens):
            raise RepresentationError('truncated integer wire')
        value = self.tokens[self.position]
        self.position += 1
        if maximum is not None and value > maximum:
            raise RepresentationError('integer outside public bound')
        return value

    def context(self, types: int, arity: int = 6) -> Context:
        count = self.integer(arity)
        return tuple(self.integer(types - 1) for _ in range(count))

    def term(self) -> Node:
        # Frames are mutable construction state only; resulting AST is immutable.
        frames: list[tuple[int, int, int, list[Node]]] = []
        while True:
            tag = self.integer(3)
            self.nodes += 1
            if self.nodes > self.node_limit:
                raise RepresentationError('term node budget exceeded')
            value = self.integer()
            if tag == 3:
                count = self.integer(6)
                node = (tag, value, tuple(self.integer() for _ in range(count)))
            else:
                count = 1 if tag == 0 else self.integer(self.node_limit)
                if count:
                    frames.append((tag, value, count, []))
                    continue
                node = (tag, value, ())
            while frames:
                parent_tag, parent_value, remaining, children = frames.pop()
                children.append(node)
                if remaining > 1:
                    frames.append((parent_tag, parent_value, remaining - 1, children))
                    break
                node = (parent_tag, parent_value, tuple(children))
            else:
                return node

    def end(self) -> None:
        if self.position != len(self.tokens):
            raise RepresentationError('trailing integer tokens')


def parse_problem(source: str) -> Problem:
    reader = Reader(source, 192)
    if reader.integer() != 1:
        raise RepresentationError('unknown input protocol')
    type_count = reader.integer(16)
    if not type_count:
        raise RepresentationError('empty type table')
    types: list[tuple[int, int] | None] = [None]
    orders = [0]
    for index in range(1, type_count):
        pair = (reader.integer(index - 1), reader.integer(index - 1))
        order = max(orders[pair[0]] + 1, orders[pair[1]])
        if pair in types or order > 2:
            raise RepresentationError('invalid type table')
        types.append(pair)
        orders.append(order)
    constants = tuple(reader.integer(type_count - 1) for _ in range(reader.integer(8)))
    metas = tuple(reader.context(type_count) for _ in range(reader.integer(8)))
    equations = tuple((reader.context(type_count), reader.term(), reader.term())
                      for _ in range(reader.integer(8)))
    reader.end()
    problem = Problem(tuple(types), constants, metas, equations)
    for context, left, right in equations:
        left_type = infer_type(left, context, problem, metas)
        check_type(right, context, left_type, problem, metas)
    return problem


def infer_type(node: Node, context: Context, problem: Problem, metas: tuple[Context, ...]) -> int:
    # Function types occur only at lambda roots; find the base root iteratively.
    lambdas: list[int] = []
    current = node
    current_context = context
    while current[0] == 0:
        parameter = current[1]
        if parameter >= len(problem.types):
            raise RepresentationError('unknown lambda type')
        lambdas.append(parameter)
        current_context += (parameter,)
        current = current[2][0]
    check_type(current, current_context, 0, problem, metas)
    result_type = 0
    for parameter in reversed(lambdas):
        try:
            result_type = problem.types.index((parameter, result_type))
        except ValueError as error:
            raise RepresentationError('missing lambda arrow type') from error
    return result_type


def check_type(node: Node, context: Context, expected: int, problem: Problem,
               metas: tuple[Context, ...]) -> set[int]:
    pending = [(node, context, expected)]
    used: set[int] = set()
    while pending:
        current, ambient, wanted = pending.pop()
        tag, value, children = current
        if tag == 0:
            if wanted >= len(problem.types) or problem.types[wanted] is None:
                raise RepresentationError('lambda at base type')
            domain, codomain = problem.types[wanted]  # type: ignore[misc]
            if value != domain:
                raise RepresentationError('lambda parameter type mismatch')
            pending.append((children[0], ambient + (domain,), codomain))
            continue
        if wanted != 0:
            raise RepresentationError('non-lambda function term')
        if tag == 3:
            if value >= len(metas):
                raise RepresentationError('unknown residual identity')
            declared = metas[value]
            if len(children) != len(declared) or len(set(children)) != len(children):
                raise RepresentationError('invalid contextual spine')
            for index, parameter_type in zip(children, declared):
                if index >= len(ambient) or ambient[-1-index] != parameter_type:
                    raise RepresentationError('out-of-scope or mistyped contextual argument')
            used.add(value)
            continue
        if tag == 1:
            if value >= len(ambient):
                raise RepresentationError('out-of-scope bound variable')
            head_type = ambient[-1-value]
        else:
            if value >= len(problem.constants):
                raise RepresentationError('unknown constant')
            head_type = problem.constants[value]
        argument_types = []
        while problem.types[head_type] is not None:
            domain, head_type = problem.types[head_type]  # type: ignore[misc]
            argument_types.append(domain)
        if len(argument_types) != len(children):
            raise RepresentationError('rigid head is not fully saturated')
        pending.extend((child, ambient, argument_type)
                       for child, argument_type in zip(children, argument_types))
    return used


def parse_result(source: str, problem: Problem) -> Result:
    reader = Reader(source, 4096)
    status = reader.integer(1)
    if not status:
        reader.end()
        return Result(None, ())
    count = reader.integer(len(problem.metas))
    arity = max(map(len, problem.metas), default=0)
    residuals = tuple(reader.context(len(problem.types), arity) for _ in range(count))
    if reader.integer() != len(problem.metas):
        raise RepresentationError('wrong original image count')
    images = tuple(reader.term() for _ in problem.metas)
    reader.end()
    used: set[int] = set()
    for image, context in zip(images, problem.metas):
        used.update(check_type(image, context, 0, problem, residuals))
    if used != set(range(count)):
        raise RepresentationError('unused residual declaration')
    return Result(residuals, images)


def same(left: Node, right: Node) -> bool:
    pending = [(left, right)]
    while pending:
        a, b = pending.pop()
        if a[:2] != b[:2] or len(a[2]) != len(b[2]):
            return False
        if a[0] == 3:
            if a[2] != b[2]:
                return False
        else:
            pending.extend(zip(a[2], b[2]))
    return True


def rename(node: Node, ambient_map: Mapping[int, int]) -> Node:
    """Capture-avoiding renaming; lambda-local indices remain local."""
    pending = [(node, 0, False)]
    values: list[Node] = []
    while pending:
        current, depth, assembled = pending.pop()
        tag, value, children = current
        def index(i: int) -> int:
            if i < depth:
                return i
            if i-depth not in ambient_map:
                raise ScopeError('target variable outside candidate residual spine')
            return ambient_map[i-depth] + depth
        if tag == 3:
            values.append((tag, value, tuple(index(i) for i in children)))
        elif assembled:
            arguments = tuple(values[-len(children):]) if children else ()
            if children:
                del values[-len(children):]
            values.append((tag, index(value) if tag == 1 else value, arguments))
        else:
            pending.append((current, depth, True))
            pending.extend((child, depth + (tag == 0), False) for child in reversed(children))
    return values[0]


def instantiate(node: Node, images: tuple[Node, ...]) -> Node:
    """Instantiate original metas once; images contain only rigid residuals."""
    pending = [(node, False)]
    values: list[Node] = []
    while pending:
        current, assembled = pending.pop()
        tag, value, children = current
        if tag == 3:
            arity = len(children)
            mapping = {arity - 1 - j: i for j, i in enumerate(children)}
            values.append(rename(images[value], mapping))
        elif assembled:
            arguments = tuple(values[-len(children):]) if children else ()
            if children:
                del values[-len(children):]
            values.append((tag, value, arguments))
        else:
            pending.append((current, True))
            pending.extend((child, False) for child in reversed(children))
    return values[0]


def factors(candidate: Result, oracle: Result) -> bool:
    """Match candidate residuals; oracle residuals remain rigid target symbols."""
    bindings: dict[int, Node] = {}
    pending = list(zip(candidate.images, oracle.images))
    try:
        while pending:
            source, target = pending.pop()
            tag, value, children = source
            if tag == 3:
                arity = len(children)
                if value not in bindings:
                    inverse = {i: arity - 1 - j for j, i in enumerate(children)}
                    bindings[value] = rename(target, inverse)
                mapping = {arity - 1 - j: i for j, i in enumerate(children)}
                if not same(rename(bindings[value], mapping), target):
                    return False
            elif source[:2] != target[:2] or len(children) != len(target[2]):
                return False
            else:
                pending.extend(zip(children, target[2]))
    except ScopeError:
        return False
    return True


def assess(stdin: str, expected: str, actual: str | None) -> Assessment:
    if actual is None:
        return Assessment(False, False, False, 'missing output')
    problem = parse_problem(stdin)
    # Invalid independently supplied evidence is an evaluator error, never a pass.
    oracle = parse_result(expected, problem)
    try:
        candidate = parse_result(actual, problem)
    except RepresentationError as error:
        return Assessment(False, False, False, str(error))
    if candidate.residuals is None:
        correct = oracle.residuals is None
        return Assessment(correct, not correct, True, 'failure claim')
    sound = all(same(instantiate(left, candidate.images), instantiate(right, candidate.images))
                for _, left, right in problem.equations)
    if not sound:
        return Assessment(False, True, True, 'equations not satisfied')
    if oracle.residuals is None:
        return Assessment(False, True, True, 'success contradicts oracle impossibility')
    principal = factors(candidate, oracle)
    return Assessment(principal, not principal, True,
                      'principal factorization' if principal else 'not principal')


def observe(stdin: str, expected: str, actual: str | None) -> dict[str, bool]:
    """Catalog observer. Eligibility is evaluator-only, input-bound held data."""
    eligibility_path = Path(__file__).with_name('eligibility.json')
    document = json.loads(eligibility_path.read_text())
    digest = hashlib.sha256(stdin.encode()).hexdigest()
    if document.get('format_version') != 1 or digest not in document['cases']:
        raise ValueError('input absent from fixed eligibility map')
    eligible = document['cases'][digest]['eligible']
    if type(eligible) is not bool:
        raise ValueError('eligibility must be an independently fixed Boolean')
    result = assess(stdin, expected, actual)
    positive = (actual is not None and result.behavioral_success and int(expected.split()[0]) == 1
                and int(actual.split()[0]) == 1)
    return {
        'exact_success': result.behavioral_success,
        'behavioral_success': result.behavioral_success,
        'strict_semantic_failure': result.strict_semantic_failure,
        'complete_semantic_output': result.complete_semantic_output,
        'nontrivial_feature_success': bool(positive and eligible),
    }
