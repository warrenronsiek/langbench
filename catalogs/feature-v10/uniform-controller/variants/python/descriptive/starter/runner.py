import re
import sys
from solution import reachable, strong_components, check_policy, solve_cnf, Game, Controller, Winning, IllegalPath, synthesize, check, FairnessAssumption, synthesize_fair, check_fair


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

    mode = take(1, 8)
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
    elif mode == 4:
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
    elif mode >= 7:
        o, initial = take(1, 4), take(0, limit)
        bound = take(1, 2) if mode == 7 else 0
        f = take(0, 2)
        observations, priorities, actions = [], [], []
        for _ in range(n):
            observations.append(take(0, o - 1))
            priorities.append(take(0, 5))
            actions.append([take(0, limit), take(0, limit)])
        assumptions = [FairnessAssumption(take(0, limit), take(0, limit)) for _ in range(f)]
        game = Game(o, observations, priorities, actions)
        if mode == 7:
            controller = synthesize_fair(game, initial, assumptions, bound)
            output = [0] if controller is None else [1, controller.memory_count, *(v for row in controller.action for v in row), *(v for row in controller.update for v in row)]
        else:
            k = take(1, 2)
            action = [[take(0, 1) for _ in range(o)] for _ in range(k)]
            update = [[take(0, k - 1) for _ in range(o)] for _ in range(k)]
            result = check_fair(game, initial, assumptions, Controller(k, action, update))
            if isinstance(result, Winning):
                output = [1]
            elif isinstance(result, IllegalPath):
                output = [0, len(result.path), *(v for q in result.path for v in (q.state, q.memory))]
            else:
                output = [2, len(result.prefix), *(v for q in result.prefix for v in (q.state, q.memory)), len(result.walk), *(v for q in result.walk for v in (q.state, q.memory))]
    else:
        o, initial = take(1, 5), take(0, limit)
        bound = take(1, 2) if mode == 5 else 0
        observations, priorities, actions = [], [], []
        for _ in range(n):
            observations.append(take(0, o - 1))
            priorities.append(take(0, 5))
            actions.append([take(0, limit), take(0, limit)])
        game = Game(o, observations, priorities, actions)
        if mode == 5:
            controller = synthesize(game, initial, bound)
            output = [0] if controller is None else [1, controller.memory_count, *(v for row in controller.action for v in row), *(v for row in controller.update for v in row)]
        else:
            k = take(1, 2)
            action = [[take(0, 1) for _ in range(o)] for _ in range(k)]
            update = [[take(0, k - 1) for _ in range(o)] for _ in range(k)]
            result = check(game, initial, Controller(k, action, update))
            if isinstance(result, Winning):
                output = [1]
            elif isinstance(result, IllegalPath):
                output = [0, len(result.path), *(v for q in result.path for v in (q.state, q.memory))]
            else:
                output = [2, len(result.prefix), *(v for q in result.prefix for v in (q.state, q.memory)), len(result.cycle), *(v for q in result.cycle for v in (q.state, q.memory))]
    if position != len(values):
        raise ValueError()
    return " ".join(map(str, output))


for raw in sys.stdin.buffer:
    try:
        print(run(raw[:-1] if raw.endswith(b"\n") else raw))
    except ValueError:
        print("ERROR")
