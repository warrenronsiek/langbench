import re
import sys

from solution import Bound, Const, Equation, Lam, Meta, Problem, Success, unify


def parse(line: bytes) -> Problem:
    if len(line) > 16384 or re.fullmatch(rb"[0-9 \t]+", line) is None:
        raise ValueError("invalid problem line")
    fields = line.split()
    if any(len(field) > 8 for field in fields):
        raise ValueError("integer token too long")
    values = [int(field) for field in fields]
    position = 0

    def take(low=0, high=99999999):
        nonlocal position
        if position == len(values):
            raise ValueError("missing token")
        value = values[position]
        position += 1
        if not low <= value <= high:
            raise ValueError("token out of range")
        return value

    if take() != 1:
        raise ValueError("unsupported version")
    type_count = take(1, 16)
    types = [None]
    type_ids = {}
    orders = [0]
    for identity in range(1, type_count):
        pair = (take(0, identity - 1), take(0, identity - 1))
        order = max(orders[pair[0]] + 1, orders[pair[1]])
        if pair in type_ids or order > 2:
            raise ValueError("invalid type table")
        types.append(pair)
        orders.append(order)
        type_ids[pair] = identity
    constants = tuple(take(0, type_count - 1) for _ in range(take(0, 8)))

    def context():
        return tuple(take(0, type_count - 1) for _ in range(take(0, 6)))

    unknowns = tuple(context() for _ in range(take(0, 8)))
    nodes = 0

    def term(current, lambda_depth=0):
        nonlocal nodes
        nodes += 1
        if nodes > 192:
            raise ValueError("too many input nodes")
        tag = take(0, 3)
        if tag == 0:
            if lambda_depth == 8:
                raise ValueError("lambda nesting too deep")
            parameter_type = take(0, type_count - 1)
            body, body_type = term(current + (parameter_type,), lambda_depth + 1)
            result_type = type_ids.get((parameter_type, body_type))
            if result_type is None:
                raise ValueError("missing lambda type")
            return Lam(parameter_type, body), result_type
        if tag == 3:
            identity = take(0, len(unknowns) - 1)
            parameters = tuple(take(0, len(current) - 1) for _ in range(take(0, 6)))
            if len(parameters) != len(unknowns[identity]) or len(set(parameters)) != len(parameters):
                raise ValueError("invalid unknown parameters")
            if tuple(current[-1 - index] for index in parameters) != unknowns[identity]:
                raise ValueError("unknown parameter type mismatch")
            return Meta(identity, parameters), 0
        identity = take(0, len(current) - 1 if tag == 1 else len(constants) - 1)
        head_type = current[-1 - identity] if tag == 1 else constants[identity]
        count = take(0, 16)
        arguments = []
        for _ in range(count):
            if head_type == 0:
                raise ValueError("too many rigid arguments")
            domain, codomain = types[head_type]
            argument, argument_type = term(current, lambda_depth)
            if argument_type != domain:
                raise ValueError("rigid argument type mismatch")
            arguments.append(argument)
            head_type = codomain
        if head_type != 0:
            raise ValueError("rigid head is not fully applied")
        node = Bound(identity, tuple(arguments)) if tag == 1 else Const(identity, tuple(arguments))
        return node, 0

    equations = []
    for _ in range(take(0, 8)):
        ambient = context()
        left, left_type = term(ambient)
        right, right_type = term(ambient)
        if left_type != right_type:
            raise ValueError("equation type mismatch")
        equations.append(Equation(ambient, left, right))
    if position != len(values):
        raise ValueError("extra input tokens")
    return Problem(tuple(types), constants, unknowns, tuple(equations))


def render(problem: Problem, result: Success | None) -> str:
    if result is None:
        return "0"
    if not isinstance(result, Success):
        raise ValueError("invalid result object")
    output = [1, len(result.residuals)]
    for parameters in result.residuals:
        output.extend((len(parameters), *parameters))
    output.append(len(result.images))
    nodes = 0

    def emit(node):
        nonlocal nodes
        nodes += 1
        if nodes > 4096:
            raise ValueError("too many output nodes")
        if isinstance(node, Lam):
            output.extend((0, node.parameter_type))
            emit(node.body)
        elif isinstance(node, Bound):
            output.extend((1, node.index, len(node.arguments)))
            for argument in node.arguments:
                emit(argument)
        elif isinstance(node, Const):
            output.extend((2, node.identity, len(node.arguments)))
            for argument in node.arguments:
                emit(argument)
        elif isinstance(node, Meta):
            output.extend((3, node.identity, len(node.parameters), *node.parameters))
        else:
            raise ValueError("invalid term object")

    for image in result.images:
        emit(image)
    if any(type(value) is not int or not 0 <= value <= 99999999 for value in output):
        raise ValueError("invalid result integer")
    return " ".join(map(str, output))


if __name__ == "__main__":
    for raw in sys.stdin.buffer:
        if raw.endswith(b"\n"):
            raw = raw[:-1]
            if raw.endswith(b"\r"):
                raw = raw[:-1]
        if not raw.strip(b" \t"):
            continue
        problem = parse(raw)
        print(render(problem, unify(problem)))
