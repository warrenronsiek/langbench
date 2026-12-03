"""Root-authored V8 oracle: exhaustive full tables, bitset transitive closure.

Written from the public contract and preimplementation semantic hold. Does not
import/read/run feature gold, legacy graph/SAT helpers or native programs.
Trusted evaluator-only host code; never supplied to a candidate.
"""

from dataclasses import dataclass
from collections import deque
from itertools import product
import re


@dataclass(frozen=True)
class Game:
    o: int
    observations: tuple[int, ...]
    priorities: tuple[int, ...]
    actions: tuple[tuple[int, int], ...]
    initial: int


@dataclass(frozen=True)
class Controller:
    k: int
    action: tuple[int, ...]
    update: tuple[int, ...]


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask -= bit


def graph(game, controller):
    k = controller.k
    adjacency = []
    priorities = []
    for v, masks in enumerate(game.actions):
        for m in range(k):
            selected = controller.action[m * game.o + game.observations[v]]
            row = 0
            for w in bits(masks[selected]):
                new_m = controller.update[m * game.o + game.observations[w]]
                row |= 1 << (w * k + new_m)
            adjacency.append(row)
            priorities.append(game.priorities[v])
    starts = sum(1 << (v * k) for v in bits(game.initial))
    return adjacency, priorities, starts


def reachable(adjacency, starts):
    reached = starts
    pending = starts
    while pending:
        bit = pending & -pending
        pending -= bit
        new = adjacency[bit.bit_length() - 1] & ~reached
        reached |= new
        pending |= new
    return reached


def winning(game, controller):
    adjacency, priorities, starts = graph(game, controller)
    reached = reachable(adjacency, starts)
    active = list(bits(reached))
    if any(adjacency[v] == 0 for v in active):
        return False
    for p in (1, 3, 5):
        # A losing play contains a reachable cycle whose maximum priority is p.
        odd = [v for v in active if priorities[v] == p]
        if not odd:
            continue
        nodes = [v for v in active if priorities[v] <= p]
        allowed = sum(1 << v for v in nodes)
        closure = [row & allowed for row in adjacency]
        # Positive-length reachability, with no reflexive diagonal invented.
        for pivot in nodes:
            for v in nodes:
                if closure[v] & (1 << pivot):
                    closure[v] |= closure[pivot]
        if any(closure[v] & (1 << v) for v in odd):
            return False
    return True


def synthesize(game, bound, statistics=None):
    tested = 0
    for k in range(1, bound + 1):
        width = k * game.o
        for action in product((0, 1), repeat=width):
            for update in product(range(k), repeat=width):
                tested += 1
                controller = Controller(k, action, update)
                if winning(game, controller):
                    if statistics is not None:
                        statistics.update(tables_tested=tested, found=True)
                    return controller
    if statistics is not None:
        statistics.update(tables_tested=tested, found=False)
    return None


def shortest_paths(adjacency, starts):
    # Sorted starts and successor codes plus FIFO give shortest/lex-first paths.
    paths = {v: (v,) for v in bits(starts)}
    pending = deque(paths)
    while pending:
        v = pending.popleft()
        for w in bits(adjacency[v]):
            if w not in paths:
                paths[w] = paths[v] + (w,)
                pending.append(w)
    return paths


def shortest_cycle(adjacency, priorities, anchor, threshold):
    paths = {anchor: (anchor,)}
    pending = deque([anchor])
    while pending:
        v = pending.popleft()
        for w in bits(adjacency[v]):
            if priorities[w] > threshold:
                continue
            if w == anchor:
                return paths[v]
            if w not in paths:
                paths[w] = paths[v] + (w,)
                pending.append(w)
    return None


def certificate(game, controller):
    adjacency, priorities, starts = graph(game, controller)
    paths = shortest_paths(adjacency, starts)
    illegal = [path for v, path in paths.items() if not adjacency[v]]
    if illegal:
        return (0, min(illegal, key=lambda path: (len(path), path)))
    for p in (1, 3, 5):
        for anchor in sorted(paths):
            if priorities[anchor] != p:
                continue
            cycle = shortest_cycle(adjacency, priorities, anchor, p)
            if cycle is not None:
                return (2, paths[anchor], cycle)
    return (1,)


def decode(line):
    if line.endswith('\n'):
        line = line[:-1]
    if len(line.encode('utf-8')) > 16384 or re.fullmatch(r'[\x20\t\r\-0-9]*', line) is None:
        raise ValueError('numeric grammar')
    tokens = re.findall(r'[^\x20\t\r]+', line)
    if not tokens or any(len(t) > 7 or re.fullmatch(r'-?[0-9]+', t) is None for t in tokens):
        raise ValueError('numeric token')
    values = [int(t) for t in tokens]
    if any(not -65535 <= v <= 65535 for v in values):
        raise ValueError('token bound')
    index = 0

    def take():
        nonlocal index
        if index >= len(values):
            raise ValueError('missing field')
        value = values[index]
        index += 1
        return value

    def bounded(lo, hi):
        value = take()
        if not lo <= value <= hi:
            raise ValueError('domain bound')
        return value

    mode = take()
    if mode not in (5, 6):
        raise ValueError('feature modes only')
    n = bounded(0, 16)
    o = bounded(1, 5)
    initial = bounded(0, (1 << n) - 1)
    bound = bounded(1, 2) if mode == 5 else None
    obs, priorities, actions = [], [], []
    for _ in range(n):
        obs.append(bounded(0, o - 1))
        priorities.append(bounded(0, 5))
        actions.append((bounded(0, (1 << n) - 1), bounded(0, (1 << n) - 1)))
    game = Game(o, tuple(obs), tuple(priorities), tuple(actions), initial)
    controller = None
    if mode == 6:
        k = bounded(1, 2)
        action = tuple(bounded(0, 1) for _ in range(k * o))
        update = tuple(bounded(0, k - 1) for _ in range(k * o))
        controller = Controller(k, action, update)
    if index != len(values):
        raise ValueError('extra fields')
    return mode, game, bound, controller


def format_certificate(value, k):
    if value[0] == 1:
        return '1'
    fields = [value[0]]
    for sequence in value[1:]:
        fields.append(len(sequence))
        for code in sequence:
            fields.extend(divmod(code, k))
    return ' '.join(map(str, fields))


def solve(line, statistics=None):
    try:
        mode, game, bound, controller = decode(line)
    except ValueError:
        return 'ERROR'
    if mode == 5:
        result = synthesize(game, bound, statistics)
        if result is None:
            return '0'
        return ' '.join(map(str, (1, result.k, *result.action, *result.update)))
    result = certificate(game, controller)
    assert (result[0] == 1) == winning(game, controller)
    return format_certificate(result, controller.k)
