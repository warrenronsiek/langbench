import re
import sys
from solution import reachable, strong_components, check_policy, solve_cnf


def run(line: bytes) -> str:
    if len(line) > 16384 or re.fullmatch(rb"[0-9 \t\r-]*", line) is None:
        raise ValueError()
    tokens = line.split()
    if any(len(token) > 7 or re.fullmatch(rb"-?[0-9]+", token) is None for token in tokens):
        raise ValueError()
    values = [int(token) for token in tokens]
    if any(value < -65535 or value > 65535 for value in values):
        raise ValueError()
    position = 0

    def take(low: int, high: int) -> int:
        nonlocal position
        if position == len(values):
            raise ValueError()
        value = values[position]
        position += 1
        if not low <= value <= high:
            raise ValueError()
        return value

    mode = take(1, 4)
    n = take(0, 20 if mode == 4 else 16)
    limit = (1 << n) - 1
    if mode == 1:
        initial = take(0, limit)
        reached = reachable([take(0, limit) for _ in range(n)], initial)
        states = [s for s in range(n) if reached & (1 << s)]
        output = [len(states), *states]
    elif mode == 2:
        groups = strong_components([take(0, limit) for _ in range(n)])
        output = [len(groups), *(x for group in groups for x in [len(group), *group])]
    elif mode == 3:
        initial, unsafe = take(0, limit), take(0, limit)
        actions = [[take(0, limit), take(0, limit)] for _ in range(n)]
        result = check_policy(actions, [take(0, 1) for _ in range(n)], initial, unsafe)
        states = [s for s in range(n) if result.reached & (1 << s)]
        output = [int(result.safe), len(states), *states, len(result.path), *result.path]
    else:
        count, assumption_count = take(0, 96), take(0, 20)

        def literal() -> int:
            value = take(-n, n)
            if value == 0:
                raise ValueError()
            return value

        assumptions = [literal() for _ in range(assumption_count)]
        clauses = [[literal() for _ in range(take(0, 20))] for _ in range(count)]
        if sum(map(len, clauses)) > 256:
            raise ValueError()
        assignment = solve_cnf(n, clauses, assumptions)
        output = [0] if assignment is None else [1, n, *assignment]
    if position != len(values):
        raise ValueError()
    return " ".join(map(str, output))


for raw in sys.stdin.buffer:
    try:
        print(run(raw[:-1] if raw.endswith(b"\n") else raw))
    except ValueError:
        print("ERROR")
