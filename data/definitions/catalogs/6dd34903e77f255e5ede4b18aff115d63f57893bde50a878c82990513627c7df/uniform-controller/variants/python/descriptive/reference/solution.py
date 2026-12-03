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


def check(game: Game, initial: int, controller: Controller) -> Winning | IllegalPath | OddLasso:
    k = controller.memory_count
    count = len(game.actions) * k
    rows = [0] * count
    disabled = [False] * count
    for q in range(count):
        state, memory = divmod(q, k)
        action = controller.action[memory][game.observations[state]]
        successors = game.actions[state][action]
        disabled[q] = successors == 0
        for target in range(len(game.actions)):
            if successors & (1 << target):
                after = controller.update[memory][game.observations[target]]
                rows[q] |= 1 << (target * k + after)
    queue = [state * k for state in range(len(game.actions)) if initial & (1 << state)]
    parent = [-2] * count
    for q in queue:
        parent[q] = -1
    illegal = -1
    for q in queue:
        if illegal < 0 and disabled[q]:
            illegal = q
        for target in range(count):
            if rows[q] & (1 << target) and parent[target] == -2:
                parent[target] = q
                queue.append(target)

    def prefix(q: int) -> list[ProductState]:
        result = []
        while q >= 0:
            result.append(ProductState(q // k, q % k))
            q = parent[q]
        return result[::-1]

    if illegal >= 0:
        return IllegalPath(prefix(illegal))
    for priority in (1, 3, 5):
        eligible = [parent[q] != -2 and game.priorities[q // k] <= priority for q in range(count)]
        for anchor in range(count):
            if not eligible[anchor] or game.priorities[anchor // k] != priority:
                continue
            distance = [-1] * count
            distance[anchor] = 0
            reverse_queue = [anchor]
            for target in reverse_queue:
                for source in range(count):
                    if eligible[source] and distance[source] < 0 and rows[source] & (1 << target):
                        distance[source] = distance[target] + 1
                        reverse_queue.append(source)
            next_states = [q for q in range(count) if eligible[q] and rows[anchor] & (1 << q) and distance[q] >= 0]
            if not next_states:
                continue
            target = min(next_states, key=lambda q: (distance[q], q))
            cycle = [ProductState(anchor // k, anchor % k)]
            while target != anchor:
                cycle.append(ProductState(target // k, target % k))
                target = min(q for q in range(count) if eligible[q] and rows[target] & (1 << q) and distance[q] == distance[target] - 1)
            return OddLasso(prefix(anchor), cycle)
    return Winning()


def _controller_assignment(n: int, clauses: list[list[int]]) -> list[int] | None:
    """Private SAT domain, using bit sets for the same lexicographic search."""
    encoded = []
    for clause in clauses:
        positive = negative = 0
        for literal in clause:
            if literal > 0:
                positive |= 1 << (literal - 1)
            else:
                negative |= 1 << (-literal - 1)
        if not positive & negative:
            encoded.append((positive, negative, positive | negative))
    full = (1 << n) - 1

    def search(zeros: int, ones: int) -> int | None:
        changed = True
        while changed:
            changed = False
            for positive, negative, variables in encoded:
                if positive & ones or negative & zeros:
                    continue
                remaining = variables & ~(zeros | ones)
                if not remaining:
                    return None
                if not remaining & (remaining - 1):
                    if positive & remaining:
                        ones |= remaining
                    else:
                        zeros |= remaining
                    changed = True
        remaining = full & ~(zeros | ones)
        if not remaining:
            return ones
        variable = remaining & -remaining
        answer = search(zeros | variable, ones)
        return search(zeros, ones | variable) if answer is None else answer

    answer = search(0, 0)
    return None if answer is None else [(answer >> i) & 1 for i in range(n)]


def synthesize(game: Game, initial: int, memory_bound: int) -> Controller | None:
    o = game.observation_count
    for k in range(1, memory_bound + 1):
        width = k * o
        variables = width * (2 if k == 2 else 1)
        clauses: list[list[int]] = []
        while True:
            values = _controller_assignment(variables, clauses)
            if values is None:
                break
            controller = Controller(k, [values[m * o:(m + 1) * o] for m in range(k)],
                                    [[0] * o for _ in range(k)] if k == 1 else [values[width + m * o:width + (m + 1) * o] for m in range(k)])
            result = check(game, initial, controller)
            if isinstance(result, Winning):
                return controller
            used = set()

            def action(q: ProductState) -> None:
                used.add(q.memory * o + game.observations[q.state])

            def edge(source: ProductState, target: ProductState) -> None:
                action(source)
                if k == 2:
                    used.add(width + source.memory * o + game.observations[target.state])

            if isinstance(result, IllegalPath):
                for source, target in zip(result.path, result.path[1:]):
                    edge(source, target)
                action(result.path[-1])
            else:
                for source, target in zip(result.prefix, result.prefix[1:]):
                    edge(source, target)
                for source, target in zip(result.cycle, result.cycle[1:] + result.cycle[:1]):
                    edge(source, target)
            clauses.append([-(i + 1) if values[i] else i + 1 for i in sorted(used)])
    return None


@dataclass(frozen=True)
class FairnessAssumption:
    request: int
    grant: int


@dataclass(frozen=True)
class FairOddLasso:
    prefix: list[ProductState]
    walk: list[ProductState]


FairCheck = Winning | IllegalPath | FairOddLasso


def check_fair(game: Game, initial: int, assumptions: list[FairnessAssumption], controller: Controller) -> FairCheck:
    k, n = controller.memory_count, len(game.actions)
    count, f = n * k, len(assumptions)
    adjacent = [[] for _ in range(count)]
    events = [0] * count
    disabled = [False] * count
    for q in range(count):
        state, memory = divmod(q, k)
        successors = game.actions[state][controller.action[memory][game.observations[state]]]
        disabled[q] = successors == 0
        for target in range(n):
            if successors & (1 << target):
                adjacent[q].append(target * k + controller.update[memory][game.observations[target]])
        for i, pair in enumerate(assumptions):
            if pair.request & (1 << state):
                events[q] |= 1 << i
            if pair.grant & (1 << state):
                events[q] |= 1 << (f + i)
    parent = [-2] * count
    queue = [v * k for v in range(n) if initial & (1 << v)]
    for q in queue:
        parent[q] = -1
    illegal = -1
    for q in queue:
        if illegal < 0 and disabled[q]:
            illegal = q
        for target in adjacent[q]:
            if parent[target] == -2:
                parent[target] = q
                queue.append(target)

    def prefix(q: int) -> list[ProductState]:
        path = []
        while q >= 0:
            path.append(ProductState(q // k, q % k))
            q = parent[q]
        return path[::-1]

    if illegal >= 0:
        return IllegalPath(prefix(illegal))
    masks = 1 << (2 * f)
    requests = (1 << f) - 1
    for p in (1, 3, 5):
        allowed = [[t for t in adjacent[q] if game.priorities[t // k] <= p]
                   for q in range(count)]
        for anchor in range(count):
            if parent[anchor] == -2 or game.priorities[anchor // k] != p:
                continue
            start = anchor * masks + events[anchor]
            previous = [-2] * (count * masks)
            previous[start] = -1
            pending = [start]
            for node in pending:
                q, seen = divmod(node, masks)
                for target in allowed[q]:
                    after = seen | events[target]
                    if target == anchor and not ((after & requests) & ~(after >> f)):
                        walk = [ProductState(anchor // k, anchor % k)]
                        at = node
                        while at >= 0:
                            code = at // masks
                            walk.append(ProductState(code // k, code % k))
                            at = previous[at]
                        walk.reverse()
                        return FairOddLasso(prefix(anchor), walk)
                    nxt = target * masks + after
                    if previous[nxt] == -2:
                        previous[nxt] = node
                        pending.append(nxt)
    return Winning()


def _fair_assignment(n: int, clauses: list[list[int]], floor: int) -> list[int] | None:
    encoded = []
    for clause in clauses:
        positive = negative = 0
        for literal in clause:
            if literal > 0:
                positive |= 1 << (literal - 1)
            else:
                negative |= 1 << (-literal - 1)
        if not positive & negative:
            encoded.append((positive, negative, positive | negative))
    full = (1 << n) - 1

    def above_floor(zeros: int) -> bool:
        maximum = full & ~zeros
        different = maximum ^ floor
        first = different & -different
        return bool(first and maximum & first)

    def search(zeros: int, ones: int) -> int | None:
        if floor >= 0 and not above_floor(zeros):
            return None
        changed = True
        while changed:
            changed = False
            for positive, negative, variables in encoded:
                if positive & ones or negative & zeros:
                    continue
                remaining = variables & ~(zeros | ones)
                if not remaining:
                    return None
                if not remaining & (remaining - 1):
                    if positive & remaining:
                        ones |= remaining
                    else:
                        zeros |= remaining
                    changed = True
        if floor >= 0 and not above_floor(zeros):
            return None
        remaining = full & ~(zeros | ones)
        if not remaining:
            return ones
        variable = remaining & -remaining
        answer = search(zeros | variable, ones)
        return search(zeros, ones | variable) if answer is None else answer

    answer = search(0, 0)
    return None if answer is None else [(answer >> i) & 1 for i in range(n)]


def synthesize_fair(game: Game, initial: int, assumptions: list[FairnessAssumption], memory_bound: int) -> Controller | None:
    o = game.observation_count
    for k in range(1, memory_bound + 1):
        width = k * o
        variables = width * (2 if k == 2 else 1)
        clauses = []
        floor = -1
        while True:
            values = _fair_assignment(variables, clauses, floor)
            if values is None:
                break
            controller = Controller(k, [values[m * o:(m + 1) * o] for m in range(k)],
                                    [[0] * o for _ in range(k)] if k == 1 else [values[width + m * o:width + (m + 1) * o] for m in range(k)])
            result = check_fair(game, initial, assumptions, controller)
            if isinstance(result, Winning):
                return controller
            used = set()

            def action(q: ProductState) -> None:
                used.add(q.memory * o + game.observations[q.state])

            def edge(source: ProductState, target: ProductState) -> None:
                action(source)
                if k == 2:
                    used.add(width + source.memory * o + game.observations[target.state])

            path = result.path if isinstance(result, IllegalPath) else result.prefix
            for source, target in zip(path, path[1:]):
                edge(source, target)
            if isinstance(result, IllegalPath):
                action(path[-1])
            else:
                for source, target in zip(result.walk, result.walk[1:]):
                    edge(source, target)
            clauses.append([-(i + 1) if values[i] else i + 1 for i in sorted(used)])
            floor = sum(value << i for i, value in enumerate(values))
    return None
