"""Finite directed graphs, supplied-policy safety, and complete small CNF SAT."""
from dataclasses import dataclass


def reachable(rows: list[int], initial: int) -> int:
    reached = initial
    pending = initial
    while pending:
        bit = pending & -pending
        pending ^= bit
        new = rows[bit.bit_length() - 1] & ~reached
        reached |= new
        pending |= new
    return reached


def strong_components(rows: list[int]) -> list[list[int]]:
    n = len(rows)
    index = [-1] * n
    low = [0] * n
    stack: list[int] = []
    active = [False] * n
    groups: list[list[int]] = []
    counter = 0

    def visit(state: int) -> None:
        nonlocal counter
        index[state] = low[state] = counter
        counter += 1
        stack.append(state)
        active[state] = True
        for target in range(n):
            if not rows[state] & (1 << target):
                continue
            if index[target] < 0:
                visit(target)
                low[state] = min(low[state], low[target])
            elif active[target]:
                low[state] = min(low[state], index[target])
        if low[state] == index[state]:
            group = []
            while True:
                target = stack.pop()
                active[target] = False
                group.append(target)
                if target == state:
                    break
            groups.append(sorted(group))

    for state in range(n):
        if index[state] < 0:
            visit(state)
    return sorted(groups)


@dataclass(frozen=True)
class PolicyResult:
    safe: bool
    reached: int
    path: list[int]


def check_policy(actions: list[list[int]], policy: list[int], initial: int, unsafe: int) -> PolicyResult:
    n = len(actions)
    queue = [state for state in range(n) if initial & (1 << state)]
    parent = [-1] * n
    reached = initial
    failure = -1
    for state in queue:
        successors = actions[state][policy[state]]
        if failure < 0 and (unsafe & (1 << state) or successors == 0):
            failure = state
        for target in range(n):
            bit = 1 << target
            if successors & bit and not reached & bit:
                reached |= bit
                parent[target] = state
                queue.append(target)
    path = []
    while failure >= 0:
        path.append(failure)
        failure = parent[failure]
    path.reverse()
    return PolicyResult(not path, reached, path)


def solve_cnf(n: int, clauses: list[list[int]], assumptions: list[int]) -> list[int] | None:
    values = [-1] * n
    for literal in assumptions:
        variable, value = abs(literal) - 1, int(literal > 0)
        if values[variable] >= 0 and values[variable] != value:
            return None
        values[variable] = value

    def search(current: list[int]) -> list[int] | None:
        changed = True
        while changed:
            changed = False
            for clause in clauses:
                unresolved = set()
                satisfied = False
                for literal in clause:
                    value = current[abs(literal) - 1]
                    if value == int(literal > 0):
                        satisfied = True
                        break
                    if value < 0:
                        unresolved.add(literal)
                if satisfied:
                    continue
                if not unresolved:
                    return None
                if len(unresolved) == 1:
                    literal = next(iter(unresolved))
                    current[abs(literal) - 1] = int(literal > 0)
                    changed = True
        try:
            variable = current.index(-1)
        except ValueError:
            return current
        for value in (0, 1):
            branch = current.copy()
            branch[variable] = value
            answer = search(branch)
            if answer is not None:
                return answer
        return None

    return search(values)


@dataclass(frozen=True)
class Game:
    observation_count: int
    observations: list[int]
    priorities: list[int]
    actions: list[list[int]]


@dataclass(frozen=True)
class Controller:
    memory_count: int
    action: list[list[int]]
    update: list[list[int]]


@dataclass(frozen=True)
class ProductState:
    state: int
    memory: int


@dataclass(frozen=True)
class Winning:
    pass


@dataclass(frozen=True)
class IllegalPath:
    path: list[ProductState]


@dataclass(frozen=True)
class OddLasso:
    prefix: list[ProductState]
    cycle: list[ProductState]


def synthesize(game: Game, initial: int, memory_bound: int) -> Controller | None:
    raise NotImplementedError("UNSUPPORTED: implement controller synthesis")


def check(game: Game, initial: int, controller: Controller) -> Winning | IllegalPath | OddLasso:
    raise NotImplementedError("UNSUPPORTED: implement controller checking")
