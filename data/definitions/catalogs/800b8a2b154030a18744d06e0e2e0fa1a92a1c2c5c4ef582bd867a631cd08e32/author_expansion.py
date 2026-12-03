"""Evaluator-only deterministic fixture authoring; never materialized for a solver.

Run from repository root: uv run python tasks/author_expansion.py [--check]
The independent oracles below produce expected answers; native references do not.
Specimens deliberately use explicit control flow. Short naming is lexical only.
"""
from __future__ import annotations

import itertools
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SEED = 20261031


def configuration_oracle(line):
    tokens = list(map(int, line.split()))
    keys, layers = tokens[:2]
    cursor = 2
    entries = []
    for _ in range(layers):
        count = tokens[cursor]
        cursor += 1
        entries.extend(tuple(tokens[cursor + 3*i:cursor + 3*i + 3]) for i in range(count))
        cursor += count * 3
    result = []
    for key in range(keys):
        latest = next((entry for entry in reversed(entries) if entry[0] == key), None)
        result.append("M" if latest is None or latest[1] == 2 else
                      "N" if latest[1] == 1 else str(latest[2]))
    return " ".join(result)


def planner_oracle(line):
    values = list(map(int, line.split()))
    count, edges = values[:2]
    constraints = list(zip(values[2::2], values[3::2], strict=True))
    assert len(constraints) == edges
    # Enumeration is intentionally independent of the references' Kahn algorithm.
    for ordering in itertools.permutations(range(count)):
        positions = {node: index for index, node in enumerate(ordering)}
        if all(positions[before] < positions[after] for before, after in constraints):
            return " ".join(map(str, ordering)) or "EMPTY"
    return "CYCLE"


def streaming_oracle(line):
    values = list(map(int, line.split()))
    width, lateness, count = values[:3]
    operations = [values[3 + 3*i:6 + 3*i] for i in range(count)]
    output = []
    for index, (kind, now, _) in enumerate(operations):
        if kind != 1:
            continue
        prior = operations[:index]
        contributions = []
        for position, (operation, timestamp, amount) in enumerate(prior):
            if operation == 0:
                seen = [event[1] for event in prior[:position + 1] if event[0] == 0]
                if timestamp >= max(seen) - lateness and now - width < timestamp <= now:
                    contributions.append(amount)
        output.append(str(sum(contributions)))
    return " ".join(output) or "EMPTY"


def expressions_oracle(line):
    # Shunting yard evaluation is separate from recursive-descent native references.
    output, operators = [], []
    precedence = {"+": 1, "*": 2, "^": 3}
    for token in re.findall(r"\d+|[+*^()]", line):
        if token.isdigit():
            output.append(int(token))
        elif token == "(":
            operators.append(token)
        elif token == ")":
            while operators[-1] != "(":
                output.append(operators.pop())
            operators.pop()
        else:
            while operators and operators[-1] != "(" and (
                precedence[operators[-1]] > precedence[token] or
                (precedence[operators[-1]] == precedence[token] and token != "^")
            ):
                output.append(operators.pop())
            operators.append(token)
    output.extend(reversed(operators))
    stack = []
    for token in output:
        if isinstance(token, int):
            stack.append(token)
        else:
            right, left = stack.pop(), stack.pop()
            stack.append(left + right if token == "+" else left * right if token == "*"
                         else left ** right)
    assert len(stack) == 1 and 0 <= stack[0] <= 1_000_000_000
    return str(stack[0])


def inventory_oracle(line):
    values = list(map(int, line.split()))
    initial, count = values[:2]
    # Individual unit ownership rather than the references' arithmetic stock counter.
    available = list(range(initial))
    next_unit = initial
    reservations = {}
    receipts = []
    for index in range(count):
        kind, identity, quantity = values[2 + index*3:5 + index*3]
        if kind == 0:
            available.extend(range(next_unit, next_unit + quantity))
            next_unit += quantity
            receipts.append(str(len(available)))
        elif kind == 1:
            if identity in reservations:
                receipts.append("0")
            else:
                units = available[:quantity]
                del available[:quantity]
                reservations[identity] = units
                receipts.append(str(len(units)))
        else:
            units = reservations.pop(identity, [])
            available.extend(units)
            receipts.append(str(len(units)))
    return (" ".join(receipts) or "EMPTY") + " | " + str(len(available))


def cache_oracle(line):
    values = list(map(int, line.split()))
    capacity, ttl, count = values[:3]
    # An ordered list is deliberately different from reference access-age arrays.
    entries, result = [], []
    for index in range(count):
        kind, now, key, value = values[3 + 4*index:7 + 4*index]
        entries = [entry for entry in entries if entry[2] > now]
        found = next((entry for entry in entries if entry[0] == key), None)
        if kind == 0:
            entries = [entry for entry in entries if entry[0] != key]
            if capacity:
                entries.append((key, value, now + ttl))
                entries = entries[-capacity:]
        elif found is None:
            result.append("M")
        else:
            entries.remove(found)
            entries.append(found)
            result.append(str(found[1]))
    return " ".join(result) or "EMPTY"


def workflow_oracle(line):
    values = list(map(int, line.split()))
    jobs, limit, count = values[:3]
    events = list(zip(values[3::2], values[4::2], strict=True))
    assert len(events) == count
    # Each job's history is replayed separately through a declarative transition map.
    transition = {
        ("pending", 0): "running", ("running", 1): "succeeded",
        ("pending", 3): "cancelled", ("running", 3): "cancelled",
    }
    output = []
    for job in range(jobs):
        state, attempts = "pending", 0
        for kind, identity in events:
            if identity != job:
                continue
            if state == "running" and kind == 2:
                state = "pending" if attempts < limit else "failed"
            else:
                new_state = transition.get((state, kind), state)
                attempts += int(state == "pending" and new_state == "running")
                state = new_state
        output.append(f"{state}:{attempts}")
    return " ".join(output)


ORACLES = {
    "configuration": configuration_oracle, "planner": planner_oracle,
    "streaming": streaming_oracle, "expressions": expressions_oracle,
    "inventory": inventory_oracle, "cache": cache_oracle, "workflow": workflow_oracle,
}


def cases_for(family):
    rng = random.Random(SEED + sum(map(ord, family)))
    regression, feature = [], []
    if family == "configuration":
        def encode(keys, layers):
            return " ".join(map(str, [keys, len(layers)] + [value for layer in layers
                for value in [len(layer), *[part for entry in layer for part in entry]]]))
        regression = [encode(4, []), encode(3, [[(0, 0, 4)], [(0, 0, 7), (2, 0, 0)]])]
        feature = [encode(3, [[(0, 0, 5)], [(0, 2, 0), (1, 1, 0)]]),
                   encode(2, [[(0, 1, 0)], [(0, 0, 9)]]),
                   encode(2, [[(0, 2, 0)], [(0, 1, 0)]]),
                   encode(1, [[(0, 0, 1), (0, 2, 0), (0, 0, 8)]])]
        for target, kinds in [(regression, [0]), (feature, [0, 1, 2])]:
            while len(target) < (13 if target is regression else 52):
                keys = rng.randint(1, 8)
                layers = [[(rng.randrange(keys), rng.choice(kinds), rng.randint(0, 100))
                           for _ in range(rng.randrange(8))] for _ in range(rng.randrange(7))]
                target.append(encode(keys, layers))
    elif family == "planner":
        def encode(count, edges):
            return " ".join(map(str, [count, len(edges)] + [v for edge in edges for v in edge]))
        regression = [encode(0, []), encode(1, [])]
        while len(regression) < 13:
            count = rng.randint(2, 7)
            ordering = rng.sample(list(range(count)), count)
            regression.append(encode(count, list(zip(ordering[:-1], ordering[1:]))))
        feature = [encode(4, []), encode(2, [(0, 1), (1, 0)]), encode(1, [(0, 0)]),
                   encode(4, [(1, 3), (0, 3), (1, 3)]),
                   encode(4, [(0, 1), (1, 0), (2, 3)])]
        while len(feature) < 52:
            count = rng.randint(1, 7)
            edges = [(rng.randrange(count), rng.randrange(count)) for _ in range(rng.randrange(14))]
            feature.append(encode(count, edges))
    elif family == "streaming":
        def encode(width, lateness, operations):
            return " ".join(map(str, [width, lateness, len(operations)] +
                                  [v for event in operations for v in event]))
        regression = [encode(100, 100, []), encode(100, 100, [(1, 0, 0)])]
        while len(regression) < 13:
            operations = [(0, rng.randrange(20), rng.randint(-10, 10)) for _ in range(rng.randrange(15))]
            regression.append(encode(100, 100, operations + [(1, 30, 0)]))
        feature = [encode(5, 0, [(0, 0, 5), (1, 5, 0)]),
                   encode(5, 2, [(0, 10, 4), (0, 8, 3), (0, 7, 90), (1, 10, 0)]),
                   encode(5, 0, [(0, 10, 4), (1, 9, 0), (1, 10, 0)]),
                   encode(1, 1, [(0, 0, -2), (0, 0, 3), (1, 0, 0), (1, 1, 0)])]
        while len(feature) < 52:
            operations = [(rng.choice([0, 0, 1]), rng.randrange(31), rng.randint(-10, 10))
                          for _ in range(rng.randrange(1, 25))]
            feature.append(encode(rng.randint(1, 12), rng.randrange(8), operations))
    elif family == "expressions":
        regression = ["0", "1+2*3", "(1+2)*3", "2*(3+4)*2", "0*3+2"]
        while len(regression) < 13:
            regression.append(f"({rng.randrange(8)}+{rng.randrange(8)})*{rng.randrange(8)}")
        feature = ["2^3^2", "2*3^2+1", "(2*3)^2", "0^0", "3^0+4", "2^(1+2)",
                   "(1+2)^(1+2)", "2^0^0", "1^3^4", "2^3*2^2"]
        while len(feature) < 52:
            left, right, power = rng.randrange(6), rng.randrange(5), rng.randrange(5)
            feature.append(rng.choice([f"{left}+{right}^{power}*2",
                                       f"({left}+{right})^{power}",
                                       f"{left}^({right}+{power})"]))
    elif family == "inventory":
        def encode(stock, operations):
            return " ".join(map(str, [stock, len(operations)] + [v for event in operations for v in event]))
        regression = [encode(0, []), encode(5, [(1, 0, 3), (0, 0, 2)])]
        while len(regression) < 13:
            operations = [(1, identity, rng.randrange(5)) for identity in range(rng.randrange(12))]
            regression.append(encode(100, operations))
        feature = [encode(3, [(1, 0, 5)]), encode(5, [(1, 0, 3), (2, 0, 0)]),
                   encode(5, [(1, 0, 3), (1, 0, 2), (2, 0, 0), (2, 0, 0)]),
                   encode(0, [(1, 0, 5), (0, 0, 4), (1, 0, 2), (2, 0, 0), (1, 0, 2)])]
        while len(feature) < 52:
            operations = [(rng.randrange(3), rng.randrange(8), rng.randrange(10))
                          for _ in range(rng.randrange(1, 30))]
            feature.append(encode(rng.randrange(20), operations))
    elif family == "cache":
        def encode(capacity, ttl, operations):
            return " ".join(map(str, [capacity, ttl, len(operations)] + [v for event in operations for v in event]))
        regression = [encode(0, 100, []), encode(1, 100, [(0, 0, 0, 5), (1, 0, 0, 0)])]
        while len(regression) < 13:
            operations = [(rng.randrange(2), index, rng.randrange(5), rng.randrange(100))
                          for index in range(rng.randrange(1, 25))]
            regression.append(encode(rng.randrange(5), 100, operations))
        feature = [encode(2, 3, [(0, 0, 0, 5), (1, 2, 0, 0), (1, 3, 0, 0)]),
                   encode(2, 3, [(0, 0, 0, 1), (0, 2, 0, 9), (1, 3, 0, 0), (1, 5, 0, 0)]),
                   encode(2, 5, [(0, 0, 0, 1), (0, 1, 1, 2), (1, 2, 0, 0),
                                 (0, 3, 2, 3), (1, 3, 1, 0), (1, 5, 0, 0)]),
                   encode(0, 1, [(0, 0, 0, 1), (1, 0, 0, 0)])]
        while len(feature) < 52:
            now, operations = 0, []
            for _ in range(rng.randrange(1, 30)):
                now += rng.randrange(4)
                operations.append((rng.randrange(2), now, rng.randrange(6), rng.randrange(100)))
            feature.append(encode(rng.randrange(5), rng.randint(1, 8), operations))
    else:
        def encode(jobs, limit, events):
            return " ".join(map(str, [jobs, limit, len(events)] + [v for event in events for v in event]))
        regression = [encode(1, 1, []), encode(2, 1, [(0, 0), (1, 0), (0, 1), (2, 1)])]
        while len(regression) < 13:
            jobs = rng.randint(1, 8)
            events = [(kind, rng.randrange(jobs)) for kind in [rng.randrange(3) for _ in range(20)]]
            regression.append(encode(jobs, 1, events))
        feature = [encode(1, 2, [(0, 0), (2, 0), (0, 0), (1, 0)]),
                   encode(1, 1, [(3, 0), (0, 0), (1, 0)]),
                   encode(1, 2, [(0, 0), (3, 0), (1, 0), (2, 0)]),
                   encode(1, 2, [(0, 0), (2, 0), (0, 0), (2, 0), (0, 0)]),
                   encode(2, 3, [(1, 0), (2, 1), (3, 1)])]
        while len(feature) < 52:
            jobs = rng.randint(1, 8)
            events = [(rng.randrange(4), rng.randrange(jobs)) for _ in range(rng.randrange(1, 40))]
            feature.append(encode(jobs, rng.randint(1, 4), events))
    # Explicit limit cases complement small randomized examples.
    if family == "configuration":
        feature[-1] = encode(8, [[(index % 8, (index + layer) % 3, 100)
                                 for index in range(7)] for layer in range(6)])
    elif family == "planner":
        feature[-1] = encode(7, [(before, after) for before in range(7)
                                for after in range(before + 1, 7)])
    elif family == "streaming":
        feature[-1] = encode(100, 100, [(0, index, 100 if index % 2 else -100)
                                       for index in range(99)] + [(1, 100, 0)])
    elif family == "expressions":
        feature[-2:] = ["1^100", "(" * 96 + "2^3" + ")" * 96]
    elif family == "inventory":
        feature[-1] = encode(1000, [(index % 3, index % 16, 100) for index in range(100)])
    elif family == "cache":
        feature[-1] = encode(8, 100, [(index % 2, index * 10, index % 16, 100)
                                     for index in range(100)])
    elif family == "workflow":
        feature[-1] = encode(8, 4, [(index % 4, index % 8) for index in range(100)])
    labels = {
        "configuration": ("integer-overrides", "null-deletion-and-precedence"),
        "planner": ("uniquely-ordered-dag", "stable-order-and-cycle-detection"),
        "streaming": ("unbounded-in-order-sums", "event-time-window-and-lateness"),
        "expressions": ("addition-multiplication-grouping", "power-precedence-and-associativity"),
        "inventory": ("satisfiable-unique-allocations", "partial-allocation-and-cancellation"),
        "cache": ("bounded-lru-without-expiry", "ttl-expiration-and-recency"),
        "workflow": ("single-attempt-transitions", "retry-limit-and-cancellation"),
    }
    return [{"id": f"{kind}-{index:03}", "kind": kind, "requirement": labels[family][kind == "feature"],
             "stdin": line, "stdout": ORACLES[family](line)}
            for kind, lines in [("regression", regression), ("feature", feature)]
            for index, line in enumerate(lines)]


CONTRACTS = {
"configuration": """# Layered service configuration

Extend a flat integer configuration resolver with explicit null and deletion entries.
A line contains `key_count layer_count`, then each layer as `entry_count` followed
by that many `key kind value` triples. Apply layers and entries in input order.
Keys are integers in `0..key_count-1`. Kind 0 sets an integer value (including zero),
kind 1 sets an explicit null, and kind 2 deletes the key. The value field is ignored
for kinds 1 and 2. Later entries override earlier entries, including within one layer.
An absent entry preserves its previous value; deleting an absent key does nothing.
A later set may restore a deleted key, and explicit null differs from a missing key.
Return the entire resulting configuration in ascending key order: one token per key,
`M` for missing, `N` for null, or the integer value, separated by single spaces.
There are 1..8 keys, 0..6 layers, 0..7 entries per layer, values 0..100.
Each line is independent, valid, and complete. Preserve ordinary integer overrides.

Visible examples:
- `3 0` => `M M M`
- `3 2 1 0 0 5 2 0 2 0 1 1 0` => `M N M`
- `1 2 1 0 1 0 1 0 0 9` => `9`
""",
"planner": """# Dependency build planner

Extend the dependency planner to choose a stable build order and report cycles.
A line contains `node_count edge_count` followed by `before after` edge pairs.
Nodes are numbered `0..node_count-1`. An edge requires before to precede after.
Return the lexicographically smallest valid topological ordering as node numbers
separated by single spaces. At every step choose the smallest currently available
node. Include isolated nodes. Repeated identical edges impose just one constraint.
If any component contains a cycle (including a self-edge), return `CYCLE` with no
partial ordering. With zero nodes return `EMPTY`. Preserve uniquely ordered DAGs.
There are 0..7 nodes and 0..64 edges. Inputs are valid and complete; each line resets.

Visible examples:
- `4 2 1 3 0 3` => `0 1 2 3`
- `2 2 0 1 1 0` => `CYCLE`
- `0 0` => `EMPTY`
""",
"streaming": """# Event-time telemetry windows

Extend the telemetry accumulator with sliding windows and bounded late arrivals.
A line starts `window_width allowed_lateness operation_count`, then triples
`kind timestamp amount`. Kind 0 appends an event. Kind 1 queries a time window;
its amount is ignored. Keep a watermark equal to the maximum timestamp of all
kind-0 events seen, including rejected events. Admit an event exactly when its
 timestamp is at least `watermark - allowed_lateness` (equality is accepted).
For each query at q, return the sum of admitted events seen before that query with
`q-window_width < timestamp <= q`. Events with the same timestamp all contribute;
signed amounts are allowed. Query times do not change the watermark. Queries may
ask about any time; do not discard an admitted event merely because a prior query
was later. Emit every query answer in order, separated by single spaces, or `EMPTY`
if there were no queries. Each line resets all state. Preserve cumulative queries
whose window covers every event and whose lateness admits every event.
Width is 1..100, lateness 0..100, 0..100 operations, timestamps 0..100,
amounts -100..100. All inputs are valid and complete.

Visible examples:
- `5 0 2 0 0 5 1 5 0` => `0`
- `5 2 4 0 10 4 0 8 3 0 7 90 1 10 0` => `7`
- `5 0 3 0 10 4 1 9 0 1 10 0` => `0 4`
""",
"expressions": """# Pricing expression evaluator

Extend the integer expression evaluator with exponentiation `^`. Existing syntax
is nonnegative decimal integers, `+`, `*`, and parentheses. Expressions contain no
whitespace. Power binds more tightly than multiplication, which binds more tightly
than addition. `^` is right associative: `2^3^2` means `2^(3^2)`. Addition and
multiplication keep their usual associativity. Parentheses override precedence.
Define `0^0` as 1. Return the exact decimal integer result. Preserve all expressions
using only addition, multiplication, and parentheses. Each line is independent.
Inputs are valid complete expressions of at most 200 characters, with no unary
operators, negatives, or division. Every literal, intermediate result, and final
result is in 0..1000000000; every evaluated exponent is at most 100.

Visible examples:
- `1+2*3` => `7`
- `2*3^2+1` => `19`
- `2^3^2` => `512`
""",
"inventory": """# Warehouse reservation service

Extend a single-item inventory service with partial fulfillment and cancellation.
A line contains `initial_stock operation_count`, then `kind reservation_id quantity`
triples. Process commands in order. Kind 0 restocks quantity (ID ignored), returning
new available stock. Kind 1 creates a reservation for min(quantity, available_stock)
and returns that fulfilled quantity. An already active ID returns 0 without change.
Even a zero-unit allocation creates an active reservation. Kind 2 cancels an active
reservation, returns its fulfilled units to stock, returns that quantity as its
receipt, and releases the ID for reuse. Unknown/repeated cancellation returns 0.
The quantity of kind 2 is ignored. Cancellation restores fulfilled units, not the
original requested quantity. Emit every command receipt in order separated by
single spaces, then ` | ` and final available stock. With no commands emit
`EMPTY | stock`. Each line resets state. Preserve fully satisfiable unique requests.
There are 0..100 commands, IDs 0..15, initial stock 0..1000, quantities 0..100.
Inputs are valid and complete. Stock is always nonnegative.

Visible examples:
- `3 1 1 0 5` => `3 | 0`
- `5 2 1 0 3 2 0 0` => `3 3 | 5`
- `0 0` => `EMPTY | 0`
""",
"cache": """# Expiring in-memory lookup cache

Extend the existing bounded LRU cache with absolute expiry measured from a put.
A line contains `capacity ttl operation_count`, followed by `kind time key value`
quadruples. Times are nondecreasing. Kind 0 puts/replaces a value and sets its
expiry to time+ttl. Kind 1 gets a key (value ignored), returning its value or `M`
for a miss. Before every operation, remove entries whose expiry <= time.
Successful puts and gets make the key most recently used; a get never extends
expiry, and misses never change recency. Replacing an existing key takes no extra
slot. After a new put, if capacity is exceeded evict the least recently used entry.
Operation order breaks ties even when times are equal. Capacity zero stores nothing.
Emit every get result in order, separated by single spaces, or `EMPTY` with no gets.
Each line resets state. Preserve LRU behavior when no entry has expired.
Capacity is 0..8, ttl 1..100, 0..100 operations, times 0..1000, keys 0..15,
values 0..100. All inputs are valid and complete.

Visible examples:
- `2 3 3 0 0 0 5 1 2 0 0 1 3 0 0` => `5 M`
- `1 9 3 0 0 0 1 0 0 1 2 1 0 0 0` => `M`
- `0 1 2 0 0 0 1 1 0 0 0` => `M`
""",
"workflow": """# Job workflow state machine

Extend a job-state tracker with bounded retry and cancellation. A line contains
`job_count max_attempts event_count`, followed by `kind job_id` pairs. Every job
starts pending with zero attempts. Kind 0 starts a pending job, makes it running,
and increments attempts. Kind 1 succeeds a running job. Kind 2 fails a running job:
return it to pending if attempts < max_attempts, otherwise make it failed. Kind 3
cancels either a pending or running job. Succeeded, failed, and cancelled are terminal;
all later events for terminal jobs are ignored. Any event incompatible with the
current state is ignored (e.g. success before start or a second start while running).
Cancellation does not increment attempts. Return all jobs in ascending ID order as
`state:attempts` tokens separated by single spaces, using lowercase full state names.
Each line resets all state. Preserve existing single-attempt behavior without cancel.
There are 1..8 jobs, max_attempts 1..4, 0..100 events; IDs are in range.
All inputs are valid and complete.

Visible examples:
- `1 2 4 0 0 2 0 0 0 1 0` => `succeeded:2`
- `1 1 3 3 0 0 0 1 0` => `cancelled:0`
- `2 1 0` => `pending:0 pending:0`
""",
}

# Language-specific source definitions follow. Every function returns canonical text.
PYTHON = {
"configuration": '''def solve(line):
    tokens = list(map(int, line.split()))
    key_count, layer_count = tokens[:2]
    values = ["M"] * key_count
    cursor = 2
    for layer_index in range(layer_count):
        entry_count = tokens[cursor]
        cursor += 1
        for entry_index in range(entry_count):
            key, kind, value = tokens[cursor:cursor + 3]
            cursor += 3
            if kind == 0:
                values[key] = str(value)
            elif kind == 1:
                values[key] = "N"
            elif kind == 2:
                values[key] = "M"
    return " ".join(values)
''',
"planner": '''def solve(line):
    tokens = list(map(int, line.split()))
    node_count, edge_count = tokens[:2]
    edges = [[False] * node_count for _ in range(node_count)]
    for edge_index in range(edge_count):
        before, after = tokens[2 + edge_index * 2:4 + edge_index * 2]
        edges[before][after] = True
    completed = [False] * node_count
    ordering = []
    for step in range(node_count):
        selected = -1
        for candidate in range(node_count):
            if completed[candidate]:
                continue
            available = True
            for predecessor in range(node_count):
                if edges[predecessor][candidate] and not completed[predecessor]:
                    available = False
            if available:
                selected = candidate
                break
        if selected < 0:
            return "CYCLE"
        completed[selected] = True
        ordering.append(str(selected))
    return " ".join(ordering) or "EMPTY"
''',
"streaming": '''def solve(line):
    tokens = list(map(int, line.split()))
    width, lateness, operation_count = tokens[:3]
    watermark = -1
    admitted = []
    answers = []
    for operation_index in range(operation_count):
        kind, timestamp, amount = tokens[3 + operation_index * 3:6 + operation_index * 3]
        if kind == 0:
            watermark = max(watermark, timestamp)
            if timestamp >= watermark - lateness:
                admitted.append((timestamp, amount))
        else:
            total = 0
            for event_time, event_amount in admitted:
                if timestamp - width < event_time <= timestamp:
                    total += event_amount
            answers.append(str(total))
    return " ".join(answers) or "EMPTY"
''',
"expressions": '''class Parser:
    def __init__(self, expression):
        self.expression = expression
        self.cursor = 0

    def atom(self):
        if self.expression[self.cursor] == "(":
            self.cursor += 1
            value = self.addition()
            self.cursor += 1
            return value
        start = self.cursor
        while self.cursor < len(self.expression) and self.expression[self.cursor].isdigit():
            self.cursor += 1
        return int(self.expression[start:self.cursor])

    def power(self):
        value = self.atom()
        if self.cursor < len(self.expression) and self.expression[self.cursor] == "^":
            self.cursor += 1
            exponent = self.power()
            value = value ** exponent
        return value

    def product(self):
        value = self.power()
        while self.cursor < len(self.expression) and self.expression[self.cursor] == "*":
            self.cursor += 1
            value *= self.power()
        return value

    def addition(self):
        value = self.product()
        while self.cursor < len(self.expression) and self.expression[self.cursor] == "+":
            self.cursor += 1
            value += self.product()
        return value


def solve(line):
    return str(Parser(line).addition())
''',
"inventory": '''def solve(line):
    tokens = list(map(int, line.split()))
    stock, operation_count = tokens[:2]
    reservations = {}
    receipts = []
    for operation_index in range(operation_count):
        kind, identity, quantity = tokens[2 + operation_index * 3:5 + operation_index * 3]
        receipt = 0
        if kind == 0:
            stock += quantity
            receipt = stock
        elif kind == 1:
            if identity not in reservations:
                receipt = min(stock, quantity)
                stock -= receipt
                reservations[identity] = receipt
        elif kind == 2:
            receipt = reservations.pop(identity, 0)
            stock += receipt
        receipts.append(str(receipt))
    return (" ".join(receipts) or "EMPTY") + " | " + str(stock)
''',
"cache": '''def solve(line):
    tokens = list(map(int, line.split()))
    capacity, ttl, operation_count = tokens[:3]
    values, expiries, accessed = {}, {}, {}
    answers = []
    for operation_index in range(operation_count):
        kind, now, key, value = tokens[3 + operation_index * 4:7 + operation_index * 4]
        for stored_key in list(values):
            if expiries[stored_key] <= now:
                del values[stored_key]
                del expiries[stored_key]
                del accessed[stored_key]
        if kind == 0:
            if capacity == 0:
                continue
            if key not in values and len(values) == capacity:
                oldest = min(accessed, key=accessed.get)
                del values[oldest]
                del expiries[oldest]
                del accessed[oldest]
            values[key] = value
            expiries[key] = now + ttl
            accessed[key] = operation_index
        elif key in values:
            answers.append(str(values[key]))
            accessed[key] = operation_index
        else:
            answers.append("M")
    return " ".join(answers) or "EMPTY"
''',
"workflow": '''def solve(line):
    tokens = list(map(int, line.split()))
    job_count, max_attempts, event_count = tokens[:3]
    states = ["pending"] * job_count
    attempts = [0] * job_count
    for event_index in range(event_count):
        kind, job = tokens[3 + event_index * 2:5 + event_index * 2]
        if kind == 0 and states[job] == "pending":
            states[job] = "running"
            attempts[job] += 1
        elif kind == 1 and states[job] == "running":
            states[job] = "succeeded"
        elif kind == 2 and states[job] == "running":
            states[job] = "pending" if attempts[job] < max_attempts else "failed"
        elif kind == 3 and states[job] in ("pending", "running"):
            states[job] = "cancelled"
    return " ".join(states[job] + ":" + str(attempts[job]) for job in range(job_count))
''',
}

JAVASCRIPT = {
"configuration": '''export function solve(line) {
    const tokens = line.split(/\\s+/).map(Number);
    const [keyCount, layerCount] = tokens;
    const values = Array(keyCount).fill("M");
    let cursor = 2;
    for (let layerIndex = 0; layerIndex < layerCount; layerIndex++) {
        const entryCount = tokens[cursor++];
        for (let entryIndex = 0; entryIndex < entryCount; entryIndex++) {
            const [key, kind, value] = tokens.slice(cursor, cursor + 3);
            cursor += 3;
            if (kind === 0) values[key] = String(value);
            else if (kind === 1) values[key] = "N";
            else if (kind === 2) values[key] = "M";
        }
    }
    return values.join(" ");
}
''',
"planner": '''export function solve(line) {
    const tokens = line.split(/\\s+/).map(Number);
    const [nodeCount, edgeCount] = tokens;
    const edges = Array.from({length: nodeCount}, () => Array(nodeCount).fill(false));
    for (let edgeIndex = 0; edgeIndex < edgeCount; edgeIndex++) {
        const [before, after] = tokens.slice(2 + edgeIndex * 2, 4 + edgeIndex * 2);
        edges[before][after] = true;
    }
    const completed = Array(nodeCount).fill(false);
    const ordering = [];
    for (let step = 0; step < nodeCount; step++) {
        let selected = -1;
        for (let candidate = 0; candidate < nodeCount; candidate++) {
            if (completed[candidate]) continue;
            let available = true;
            for (let predecessor = 0; predecessor < nodeCount; predecessor++) {
                if (edges[predecessor][candidate] && !completed[predecessor]) available = false;
            }
            if (available) { selected = candidate; break; }
        }
        if (selected < 0) return "CYCLE";
        completed[selected] = true;
        ordering.push(String(selected));
    }
    return ordering.join(" ") || "EMPTY";
}
''',
"streaming": '''export function solve(line) {
    const tokens = line.split(/\\s+/).map(Number);
    const [width, lateness, operationCount] = tokens;
    let watermark = -1;
    const admitted = [], answers = [];
    for (let operationIndex = 0; operationIndex < operationCount; operationIndex++) {
        const [kind, timestamp, amount] = tokens.slice(3 + operationIndex * 3, 6 + operationIndex * 3);
        if (kind === 0) {
            watermark = Math.max(watermark, timestamp);
            if (timestamp >= watermark - lateness) admitted.push([timestamp, amount]);
        } else {
            let total = 0;
            for (const [eventTime, eventAmount] of admitted) {
                if (timestamp - width < eventTime && eventTime <= timestamp) total += eventAmount;
            }
            answers.push(String(total));
        }
    }
    return answers.join(" ") || "EMPTY";
}
''',
"expressions": '''export function solve(line) {
    let cursor = 0;
    function atom() {
        if (line[cursor] === "(") {
            cursor++;
            const value = addition();
            cursor++;
            return value;
        }
        const start = cursor;
        while (cursor < line.length && /[0-9]/.test(line[cursor])) cursor++;
        return Number(line.slice(start, cursor));
    }
    function power() {
        let value = atom();
        if (line[cursor] === "^") {
            cursor++;
            const exponent = power();
            value = value ** exponent;
        }
        return value;
    }
    function product() {
        let value = power();
        while (line[cursor] === "*") { cursor++; value *= power(); }
        return value;
    }
    function addition() {
        let value = product();
        while (line[cursor] === "+") { cursor++; value += product(); }
        return value;
    }
    return String(addition());
}
''',
"inventory": '''export function solve(line) {
    const tokens = line.split(/\\s+/).map(Number);
    let [stock, operationCount] = tokens;
    const reservations = new Map(), receipts = [];
    for (let operationIndex = 0; operationIndex < operationCount; operationIndex++) {
        const [kind, identity, quantity] = tokens.slice(2 + operationIndex * 3, 5 + operationIndex * 3);
        let receipt = 0;
        if (kind === 0) {
            stock += quantity;
            receipt = stock;
        } else if (kind === 1) {
            if (!reservations.has(identity)) {
                receipt = Math.min(stock, quantity);
                stock -= receipt;
                reservations.set(identity, receipt);
            }
        } else if (kind === 2) {
            receipt = reservations.get(identity) ?? 0;
            reservations.delete(identity);
            stock += receipt;
        }
        receipts.push(String(receipt));
    }
    return (receipts.join(" ") || "EMPTY") + " | " + stock;
}
''',
"cache": '''export function solve(line) {
    const tokens = line.split(/\\s+/).map(Number);
    const [capacity, ttl, operationCount] = tokens;
    const values = new Map(), expiries = new Map(), accessed = new Map(), answers = [];
    for (let operationIndex = 0; operationIndex < operationCount; operationIndex++) {
        const [kind, now, key, value] = tokens.slice(3 + operationIndex * 4, 7 + operationIndex * 4);
        for (const storedKey of values.keys()) {
            if (expiries.get(storedKey) <= now) {
                values.delete(storedKey); expiries.delete(storedKey); accessed.delete(storedKey);
            }
        }
        if (kind === 0) {
            if (capacity === 0) continue;
            if (!values.has(key) && values.size === capacity) {
                let oldest = -1, oldestAge = Infinity;
                for (const [storedKey, age] of accessed) {
                    if (age < oldestAge) { oldest = storedKey; oldestAge = age; }
                }
                values.delete(oldest); expiries.delete(oldest); accessed.delete(oldest);
            }
            values.set(key, value); expiries.set(key, now + ttl); accessed.set(key, operationIndex);
        } else if (values.has(key)) {
            answers.push(String(values.get(key))); accessed.set(key, operationIndex);
        } else answers.push("M");
    }
    return answers.join(" ") || "EMPTY";
}
''',
"workflow": '''export function solve(line) {
    const tokens = line.split(/\\s+/).map(Number);
    const [jobCount, maxAttempts, eventCount] = tokens;
    const states = Array(jobCount).fill("pending"), attempts = Array(jobCount).fill(0);
    for (let eventIndex = 0; eventIndex < eventCount; eventIndex++) {
        const [kind, job] = tokens.slice(3 + eventIndex * 2, 5 + eventIndex * 2);
        if (kind === 0 && states[job] === "pending") {
            states[job] = "running"; attempts[job]++;
        } else if (kind === 1 && states[job] === "running") states[job] = "succeeded";
        else if (kind === 2 && states[job] === "running") {
            states[job] = attempts[job] < maxAttempts ? "pending" : "failed";
        } else if (kind === 3 && ["pending", "running"].includes(states[job])) states[job] = "cancelled";
    }
    return states.map((state, job) => state + ":" + attempts[job]).join(" ");
}
''',
}
RUST = {
"configuration": '''pub fn solve(line: &str) -> String {
    let tokens: Vec<i64> = line.split_whitespace().map(|token| token.parse().unwrap()).collect();
    let key_count = tokens[0] as usize;
    let layer_count = tokens[1] as usize;
    let mut values = vec!["M".to_string(); key_count];
    let mut cursor = 2;
    for _layer_index in 0..layer_count {
        let entry_count = tokens[cursor] as usize;
        cursor += 1;
        for _entry_index in 0..entry_count {
            let key = tokens[cursor] as usize;
            let kind = tokens[cursor + 1];
            let value = tokens[cursor + 2];
            cursor += 3;
            if kind == 0 { values[key] = value.to_string(); }
            else if kind == 1 { values[key] = "N".to_string(); }
            else if kind == 2 { values[key] = "M".to_string(); }
        }
    }
    values.join(" ")
}
''',
"planner": '''pub fn solve(line: &str) -> String {
    let tokens: Vec<usize> = line.split_whitespace().map(|token| token.parse().unwrap()).collect();
    let node_count = tokens[0];
    let edge_count = tokens[1];
    let mut edges = vec![vec![false; node_count]; node_count];
    for edge_index in 0..edge_count {
        let before = tokens[2 + edge_index * 2];
        let after = tokens[3 + edge_index * 2];
        edges[before][after] = true;
    }
    let mut completed = vec![false; node_count];
    let mut ordering = Vec::new();
    for _step in 0..node_count {
        let mut selected = None;
        for candidate in 0..node_count {
            if completed[candidate] { continue; }
            let mut available = true;
            for predecessor in 0..node_count {
                if edges[predecessor][candidate] && !completed[predecessor] { available = false; }
            }
            if available { selected = Some(candidate); break; }
        }
        let selected = match selected { Some(node) => node, None => return "CYCLE".to_string() };
        completed[selected] = true;
        ordering.push(selected.to_string());
    }
    if ordering.is_empty() { "EMPTY".to_string() } else { ordering.join(" ") }
}
''',
"streaming": '''pub fn solve(line: &str) -> String {
    let tokens: Vec<i64> = line.split_whitespace().map(|token| token.parse().unwrap()).collect();
    let width = tokens[0];
    let lateness = tokens[1];
    let operation_count = tokens[2] as usize;
    let mut watermark = -1;
    let mut admitted = Vec::new();
    let mut answers = Vec::new();
    for operation_index in 0..operation_count {
        let kind = tokens[3 + operation_index * 3];
        let timestamp = tokens[4 + operation_index * 3];
        let amount = tokens[5 + operation_index * 3];
        if kind == 0 {
            watermark = watermark.max(timestamp);
            if timestamp >= watermark - lateness { admitted.push((timestamp, amount)); }
        } else {
            let mut total = 0;
            for &(event_time, event_amount) in &admitted {
                if timestamp - width < event_time && event_time <= timestamp { total += event_amount; }
            }
            answers.push(total.to_string());
        }
    }
    if answers.is_empty() { "EMPTY".to_string() } else { answers.join(" ") }
}
''',
"expressions": '''struct Parser<'a> { expression: &'a [u8], cursor: usize }
impl<'a> Parser<'a> {
    fn atom(&mut self) -> i64 {
        if self.expression[self.cursor] == b'(' {
            self.cursor += 1;
            let value = self.addition();
            self.cursor += 1;
            return value;
        }
        let mut value = 0;
        while self.cursor < self.expression.len() && self.expression[self.cursor].is_ascii_digit() {
            value = value * 10 + (self.expression[self.cursor] - b'0') as i64;
            self.cursor += 1;
        }
        value
    }
    fn power(&mut self) -> i64 {
        let mut value = self.atom();
        if self.cursor < self.expression.len() && self.expression[self.cursor] == b'^' {
            self.cursor += 1;
            let exponent = self.power();
            value = value.pow(exponent as u32);
        }
        value
    }
    fn product(&mut self) -> i64 {
        let mut value = self.power();
        while self.cursor < self.expression.len() && self.expression[self.cursor] == b'*' {
            self.cursor += 1;
            value *= self.power();
        }
        value
    }
    fn addition(&mut self) -> i64 {
        let mut value = self.product();
        while self.cursor < self.expression.len() && self.expression[self.cursor] == b'+' {
            self.cursor += 1;
            value += self.product();
        }
        value
    }
}
pub fn solve(line: &str) -> String {
    Parser { expression: line.as_bytes(), cursor: 0 }.addition().to_string()
}
''',
"inventory": '''pub fn solve(line: &str) -> String {
    let tokens: Vec<i64> = line.split_whitespace().map(|token| token.parse().unwrap()).collect();
    let mut stock = tokens[0];
    let operation_count = tokens[1] as usize;
    let mut reservations: [Option<i64>; 16] = [None; 16];
    let mut receipts = Vec::new();
    for operation_index in 0..operation_count {
        let kind = tokens[2 + operation_index * 3];
        let identity = tokens[3 + operation_index * 3] as usize;
        let quantity = tokens[4 + operation_index * 3];
        let mut receipt = 0;
        if kind == 0 {
            stock += quantity;
            receipt = stock;
        } else if kind == 1 {
            if reservations[identity].is_none() {
                receipt = stock.min(quantity);
                stock -= receipt;
                reservations[identity] = Some(receipt);
            }
        } else if kind == 2 {
            receipt = reservations[identity].take().unwrap_or(0);
            stock += receipt;
        }
        receipts.push(receipt.to_string());
    }
    format!("{} | {}", if receipts.is_empty() { "EMPTY".to_string() } else { receipts.join(" ") }, stock)
}
''',
"cache": '''pub fn solve(line: &str) -> String {
    let tokens: Vec<i64> = line.split_whitespace().map(|token| token.parse().unwrap()).collect();
    let capacity = tokens[0] as usize;
    let ttl = tokens[1];
    let operation_count = tokens[2] as usize;
    let mut values: [Option<i64>; 16] = [None; 16];
    let mut expiries = [0; 16];
    let mut accessed = [0; 16];
    let mut answers = Vec::new();
    for operation_index in 0..operation_count {
        let kind = tokens[3 + operation_index * 4];
        let now = tokens[4 + operation_index * 4];
        let key = tokens[5 + operation_index * 4] as usize;
        let value = tokens[6 + operation_index * 4];
        for stored_key in 0..16 {
            if values[stored_key].is_some() && expiries[stored_key] <= now {
                values[stored_key] = None;
            }
        }
        if kind == 0 {
            if capacity == 0 { continue; }
            if values[key].is_none() && values.iter().filter(|entry| entry.is_some()).count() == capacity {
                let mut oldest = None;
                for stored_key in 0..16 {
                    if values[stored_key].is_some() && oldest.map_or(true, |prior| accessed[stored_key] < accessed[prior]) {
                        oldest = Some(stored_key);
                    }
                }
                values[oldest.unwrap()] = None;
            }
            values[key] = Some(value);
            expiries[key] = now + ttl;
            accessed[key] = operation_index;
        } else if let Some(found) = values[key] {
            answers.push(found.to_string());
            accessed[key] = operation_index;
        } else { answers.push("M".to_string()); }
    }
    if answers.is_empty() { "EMPTY".to_string() } else { answers.join(" ") }
}
''',
"workflow": '''pub fn solve(line: &str) -> String {
    let tokens: Vec<usize> = line.split_whitespace().map(|token| token.parse().unwrap()).collect();
    let job_count = tokens[0];
    let max_attempts = tokens[1];
    let event_count = tokens[2];
    let mut states = vec!["pending"; job_count];
    let mut attempts = vec![0; job_count];
    for event_index in 0..event_count {
        let kind = tokens[3 + event_index * 2];
        let job = tokens[4 + event_index * 2];
        if kind == 0 && states[job] == "pending" {
            states[job] = "running";
            attempts[job] += 1;
        } else if kind == 1 && states[job] == "running" { states[job] = "succeeded"; }
        else if kind == 2 && states[job] == "running" {
            states[job] = if attempts[job] < max_attempts { "pending" } else { "failed" };
        } else if kind == 3 && (states[job] == "pending" || states[job] == "running") {
            states[job] = "cancelled";
        }
    }
    (0..job_count).map(|job| format!("{}:{}", states[job], attempts[job])).collect::<Vec<_>>().join(" ")
}
''',
}

C_PREFIX = '''#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
static long long tokens[1024];
static char output[8192];
static int parse(char *line) {
    int count = 0;
    char *part = strtok(line, " ");
    while (part != NULL) { tokens[count++] = atoll(part); part = strtok(NULL, " "); }
    output[0] = 0;
    return count;
}
static void append(const char *value) {
    if (output[0]) strcat(output, " ");
    strcat(output, value);
}
static void append_number(long long value) {
    char text[64]; snprintf(text, sizeof(text), "%lld", value); append(text);
}
'''
C = {
"configuration": '''char *solve(char *line) {
    parse(line);
    int key_count = tokens[0], layer_count = tokens[1], cursor = 2;
    long long values[8] = {0};
    int states[8] = {0};
    for (int layer_index = 0; layer_index < layer_count; layer_index++) {
        int entry_count = tokens[cursor++];
        for (int entry_index = 0; entry_index < entry_count; entry_index++) {
            int key = tokens[cursor], kind = tokens[cursor + 1];
            long long value = tokens[cursor + 2];
            cursor += 3;
            if (kind == 0) { states[key] = 1; values[key] = value; }
            else if (kind == 1) { states[key] = 2; }
            else if (kind == 2) { states[key] = 0; }
        }
    }
    for (int key = 0; key < key_count; key++) {
        if (states[key] == 0) append("M");
        else if (states[key] == 2) append("N");
        else append_number(values[key]);
    }
    return output;
}
''',
"planner": '''char *solve(char *line) {
    parse(line);
    int node_count = tokens[0], edge_count = tokens[1];
    int edges[8][8] = {{0}}, completed[8] = {0};
    for (int edge_index = 0; edge_index < edge_count; edge_index++) {
        int before = tokens[2 + edge_index * 2], after = tokens[3 + edge_index * 2];
        edges[before][after] = 1;
    }
    for (int step = 0; step < node_count; step++) {
        int selected = -1;
        for (int candidate = 0; candidate < node_count; candidate++) {
            if (completed[candidate]) continue;
            int available = 1;
            for (int predecessor = 0; predecessor < node_count; predecessor++) {
                if (edges[predecessor][candidate] && !completed[predecessor]) available = 0;
            }
            if (available) { selected = candidate; break; }
        }
        if (selected < 0) { strcpy(output, "CYCLE"); return output; }
        completed[selected] = 1;
        append_number(selected);
    }
    if (!output[0]) strcpy(output, "EMPTY");
    return output;
}
''',
"streaming": '''char *solve(char *line) {
    parse(line);
    long long width = tokens[0], lateness = tokens[1], watermark = -1;
    int operation_count = tokens[2], admitted_count = 0;
    long long event_times[100], event_amounts[100];
    for (int operation_index = 0; operation_index < operation_count; operation_index++) {
        int kind = tokens[3 + operation_index * 3];
        long long timestamp = tokens[4 + operation_index * 3], amount = tokens[5 + operation_index * 3];
        if (kind == 0) {
            if (timestamp > watermark) watermark = timestamp;
            if (timestamp >= watermark - lateness) {
                event_times[admitted_count] = timestamp;
                event_amounts[admitted_count++] = amount;
            }
        } else {
            long long total = 0;
            for (int event_index = 0; event_index < admitted_count; event_index++) {
                if (timestamp - width < event_times[event_index] && event_times[event_index] <= timestamp) {
                    total += event_amounts[event_index];
                }
            }
            append_number(total);
        }
    }
    if (!output[0]) strcpy(output, "EMPTY");
    return output;
}
''',
"expressions": '''static char *expression;
static int cursor;
static long long addition(void);
static long long atom(void) {
    if (expression[cursor] == '(') {
        cursor++;
        long long value = addition();
        cursor++;
        return value;
    }
    long long value = 0;
    while (isdigit((unsigned char)expression[cursor])) value = value * 10 + expression[cursor++] - '0';
    return value;
}
static long long power(void) {
    long long value = atom();
    if (expression[cursor] == '^') {
        cursor++;
        long long exponent = power();
        long long result = 1;
        for (long long power_index = 0; power_index < exponent; power_index++) result *= value;
        value = result;
    }
    return value;
}
static long long product(void) {
    long long value = power();
    while (expression[cursor] == '*') { cursor++; value *= power(); }
    return value;
}
static long long addition(void) {
    long long value = product();
    while (expression[cursor] == '+') { cursor++; value += product(); }
    return value;
}
char *solve(char *line) {
    expression = line;
    cursor = 0;
    output[0] = 0;
    append_number(addition());
    return output;
}
''',
"inventory": '''char *solve(char *line) {
    parse(line);
    long long stock = tokens[0];
    int operation_count = tokens[1], active[16] = {0};
    long long reservations[16] = {0};
    for (int operation_index = 0; operation_index < operation_count; operation_index++) {
        int kind = tokens[2 + operation_index * 3], identity = tokens[3 + operation_index * 3];
        long long quantity = tokens[4 + operation_index * 3], receipt = 0;
        if (kind == 0) { stock += quantity; receipt = stock; }
        else if (kind == 1) {
            if (!active[identity]) {
                receipt = stock < quantity ? stock : quantity;
                stock -= receipt;
                reservations[identity] = receipt;
                active[identity] = 1;
            }
        } else if (kind == 2) {
            if (active[identity]) {
                receipt = reservations[identity]; stock += receipt; active[identity] = 0;
            }
        }
        append_number(receipt);
    }
    if (!output[0]) strcpy(output, "EMPTY");
    strcat(output, " |");
    append_number(stock);
    return output;
}
''',
"cache": '''char *solve(char *line) {
    parse(line);
    int capacity = tokens[0], operation_count = tokens[2];
    long long ttl = tokens[1], values[16] = {0}, expiries[16] = {0};
    int active[16] = {0}, accessed[16] = {0};
    for (int operation_index = 0; operation_index < operation_count; operation_index++) {
        int kind = tokens[3 + operation_index * 4], key = tokens[5 + operation_index * 4];
        long long now = tokens[4 + operation_index * 4], value = tokens[6 + operation_index * 4];
        for (int stored_key = 0; stored_key < 16; stored_key++) {
            if (active[stored_key] && expiries[stored_key] <= now) active[stored_key] = 0;
        }
        if (kind == 0) {
            if (capacity == 0) continue;
            int count = 0, oldest = -1;
            for (int stored_key = 0; stored_key < 16; stored_key++) {
                if (active[stored_key]) {
                    count++;
                    if (oldest < 0 || accessed[stored_key] < accessed[oldest]) oldest = stored_key;
                }
            }
            if (!active[key] && count == capacity) active[oldest] = 0;
            active[key] = 1; values[key] = value; expiries[key] = now + ttl; accessed[key] = operation_index;
        } else if (active[key]) {
            append_number(values[key]); accessed[key] = operation_index;
        } else append("M");
    }
    if (!output[0]) strcpy(output, "EMPTY");
    return output;
}
''',
"workflow": '''char *solve(char *line) {
    parse(line);
    int job_count = tokens[0], max_attempts = tokens[1], event_count = tokens[2];
    int states[8] = {0}, attempts[8] = {0};
    const char *names[] = {"pending", "running", "succeeded", "failed", "cancelled"};
    for (int event_index = 0; event_index < event_count; event_index++) {
        int kind = tokens[3 + event_index * 2], job = tokens[4 + event_index * 2];
        if (kind == 0 && states[job] == 0) { states[job] = 1; attempts[job]++; }
        else if (kind == 1 && states[job] == 1) states[job] = 2;
        else if (kind == 2 && states[job] == 1) states[job] = attempts[job] < max_attempts ? 0 : 3;
        else if (kind == 3 && (states[job] == 0 || states[job] == 1)) states[job] = 4;
    }
    for (int job = 0; job < job_count; job++) {
        char text[64]; snprintf(text, sizeof(text), "%s:%d", names[states[job]], attempts[job]); append(text);
    }
    return output;
}
''',
}

def baseline(language, family, reference):
    replacements = {
        ("python", "configuration"): [("            elif kind == 1:\n                values[key] = \"N\"\n            elif kind == 2:\n                values[key] = \"M\"\n", "")],
        ("javascript", "configuration"): [("            else if (kind === 1) values[key] = \"N\";\n            else if (kind === 2) values[key] = \"M\";\n", "")],
        ("rust", "configuration"): [("            else if kind == 1 { values[key] = \"N\".to_string(); }\n            else if kind == 2 { values[key] = \"M\".to_string(); }\n", "")],
        ("c", "configuration"): [("            else if (kind == 1) { states[key] = 2; }\n            else if (kind == 2) { states[key] = 0; }\n", ""), ('        else if (states[key] == 2) append("N");\n', '')],
        ("python", "planner"): [("                break\n", ""), ('return "CYCLE"', 'return "EMPTY"')],
        ("javascript", "planner"): [("selected = candidate; break;", "selected = candidate;"), ('return "CYCLE"', 'return "EMPTY"')],
        ("rust", "planner"): [("selected = Some(candidate); break;", "selected = Some(candidate);"), ('return "CYCLE"', 'return "EMPTY"')],
        ("c", "planner"): [("selected = candidate; break;", "selected = candidate;"), ('strcpy(output, "CYCLE")', 'strcpy(output, "EMPTY")')],
        ("python", "streaming"): [
            ('    width, lateness, operation_count = tokens[:3]\n    watermark = -1\n', '    operation_count = tokens[2]\n'),
            ('            watermark = max(watermark, timestamp)\n            if timestamp >= watermark - lateness:\n                admitted.append((timestamp, amount))', '            admitted.append(amount)'),
            ('            for event_time, event_amount in admitted:\n                if timestamp - width < event_time <= timestamp:\n                    total += event_amount', '            for event_amount in admitted:\n                total += event_amount'),
        ],
        ("javascript", "streaming"): [
            ('    const [width, lateness, operationCount] = tokens;\n    let watermark = -1;', '    const operationCount = tokens[2];'),
            ('            watermark = Math.max(watermark, timestamp);\n            if (timestamp >= watermark - lateness) admitted.push([timestamp, amount]);', '            admitted.push(amount);'),
            ('            for (const [eventTime, eventAmount] of admitted) {\n                if (timestamp - width < eventTime && eventTime <= timestamp) total += eventAmount;\n            }', '            for (const eventAmount of admitted) total += eventAmount;'),
        ],
        ("rust", "streaming"): [
            ('    let width = tokens[0];\n    let lateness = tokens[1];\n', ''),
            ('    let mut watermark = -1;\n', ''),
            ('            watermark = watermark.max(timestamp);\n            if timestamp >= watermark - lateness { admitted.push((timestamp, amount)); }', '            admitted.push(amount);'),
            ('            for &(event_time, event_amount) in &admitted {\n                if timestamp - width < event_time && event_time <= timestamp { total += event_amount; }\n            }', '            for &event_amount in &admitted { total += event_amount; }'),
        ],
        ("c", "streaming"): [
            ('    long long width = tokens[0], lateness = tokens[1], watermark = -1;\n', ''),
            ('    long long event_times[100], event_amounts[100];', '    long long event_amounts[100];'),
            ('            if (timestamp > watermark) watermark = timestamp;\n            if (timestamp >= watermark - lateness) {\n                event_times[admitted_count] = timestamp;\n                event_amounts[admitted_count++] = amount;\n            }', '            event_amounts[admitted_count++] = amount;'),
            ('                if (timestamp - width < event_times[event_index] && event_times[event_index] <= timestamp) {\n                    total += event_amounts[event_index];\n                }', '                total += event_amounts[event_index];'),
        ],
        ("python", "inventory"): [
            ('receipt = min(stock, quantity)', 'receipt = quantity if stock >= quantity else 0'),
            ('        elif kind == 2:\n            receipt = reservations.pop(identity, 0)\n            stock += receipt\n', ''),
        ],
        ("javascript", "inventory"): [
            ('receipt = Math.min(stock, quantity)', 'receipt = stock >= quantity ? quantity : 0'),
            ('        } else if (kind === 2) {\n            receipt = reservations.get(identity) ?? 0;\n            reservations.delete(identity);\n            stock += receipt;', ''),
        ],
        ("rust", "inventory"): [
            ('receipt = stock.min(quantity)', 'receipt = if stock >= quantity { quantity } else { 0 }'),
            ('        } else if kind == 2 {\n            receipt = reservations[identity].take().unwrap_or(0);\n            stock += receipt;', ''),
        ],
        ("c", "inventory"): [
            ('receipt = stock < quantity ? stock : quantity', 'receipt = stock >= quantity ? quantity : 0'),
            ('        } else if (kind == 2) {\n            if (active[identity]) {\n                receipt = reservations[identity]; stock += receipt; active[identity] = 0;\n            }', ''),
        ],
        ("python", "cache"): [
            ('    values, expiries, accessed = {}, {}, {}', '    values, accessed = {}, {}'),
            ('        for stored_key in list(values):\n            if expiries[stored_key] <= now:\n                del values[stored_key]\n                del expiries[stored_key]\n                del accessed[stored_key]\n', ''),
            ('                del expiries[oldest]\n', ''),
            ('            expiries[key] = now + ttl\n', ''),
        ],
        ("javascript", "cache"): [
            ('values = new Map(), expiries = new Map(), accessed', 'values = new Map(), accessed'),
            ('        for (const storedKey of values.keys()) {\n            if (expiries.get(storedKey) <= now) {\n                values.delete(storedKey); expiries.delete(storedKey); accessed.delete(storedKey);\n            }\n        }\n', ''),
            ('values.delete(oldest); expiries.delete(oldest); accessed.delete(oldest);', 'values.delete(oldest); accessed.delete(oldest);'),
            ('values.set(key, value); expiries.set(key, now + ttl); accessed.set(key, operationIndex);', 'values.set(key, value); accessed.set(key, operationIndex);'),
        ],
        ("rust", "cache"): [
            ('    let mut expiries = [0; 16];\n', ''),
            ('        for stored_key in 0..16 {\n            if values[stored_key].is_some() && expiries[stored_key] <= now {\n                values[stored_key] = None;\n            }\n        }\n', ''),
            ('            expiries[key] = now + ttl;\n', ''),
        ],
        ("c", "cache"): [
            ('    long long ttl = tokens[1], values[16] = {0}, expiries[16] = {0};', '    long long values[16] = {0};'),
            ('        for (int stored_key = 0; stored_key < 16; stored_key++) {\n            if (active[stored_key] && expiries[stored_key] <= now) active[stored_key] = 0;\n        }\n', ''),
            ('active[key] = 1; values[key] = value; expiries[key] = now + ttl; accessed[key] = operation_index;', 'active[key] = 1; values[key] = value; accessed[key] = operation_index;'),
        ],
        ("python", "workflow"): [
            ('"pending" if attempts[job] < max_attempts else "failed"', '"failed"'),
            ('        elif kind == 3 and states[job] in ("pending", "running"):\n            states[job] = "cancelled"\n', ''),
        ],
        ("javascript", "workflow"): [
            ('attempts[job] < maxAttempts ? "pending" : "failed"', '"failed"'),
            ('        } else if (kind === 3 && ["pending", "running"].includes(states[job])) states[job] = "cancelled";', '        }'),
        ],
        ("rust", "workflow"): [
            ('if attempts[job] < max_attempts { "pending" } else { "failed" }', '"failed"'),
            ('        } else if kind == 3 && (states[job] == "pending" || states[job] == "running") {\n            states[job] = "cancelled";', ''),
        ],
        ("c", "workflow"): [
            ('attempts[job] < max_attempts ? 0 : 3', '3'),
            ('        else if (kind == 3 && (states[job] == 0 || states[job] == 1)) states[job] = 4;\n', ''),
        ],
    }
    source = reference
    if family == "expressions":
        starts = {"python": "    def power(self):", "javascript": "    function power() {",
                  "rust": "    fn power(&mut self)", "c": "static long long power(void)"}
        ends = {"python": "    def product(self):", "javascript": "    function product() {",
                "rust": "    fn product(&mut self)", "c": "static long long product(void)"}
        start, end = source.index(starts[language]), source.index(ends[language])
        source = source[:start] + source[end:]
        source = source.replace("self.power()", "self.atom()").replace("power()", "atom()")
        if language == "python":
            source = source.replace('    return str(Parser(line).addition())',
                '    parser = Parser(line)\n    value = parser.addition()\n    return str(value) if parser.cursor == len(line) else "ERROR"')
        elif language == "javascript":
            source = source.replace('    return String(addition());',
                '    const value = addition();\n    return cursor === line.length ? String(value) : "ERROR";')
        elif language == "rust":
            source = source.replace('    Parser { expression: line.as_bytes(), cursor: 0 }.addition().to_string()',
                '    let mut parser = Parser { expression: line.as_bytes(), cursor: 0 };\n    let value = parser.addition();\n    if parser.cursor == line.len() { value.to_string() } else { "ERROR".to_string() }')
        else:
            source = source.replace('    append_number(addition());',
                '    long long value = addition();\n    if (expression[cursor] == 0) append_number(value);\n    else strcpy(output, "ERROR");')
    else:
        for old, new in replacements[(language, family)]:
            assert old in source, (language, family, old)
            source = source.replace(old, new)
    assert source != reference
    return source


IDENTIFIERS = """tokens key_count layer_count values cursor layer_index entry_count entry_index key kind value
node_count edge_count edges edge_index before after completed ordering step candidate available predecessor selected node
width lateness operation_count watermark admitted answers operation_index timestamp amount total event_time event_amount
Parser expression start exponent power product addition atom stock reservations receipts identity quantity receipt
capacity ttl expiries accessed stored_key oldest operationCount oldestAge storedKey eventTime eventAmount
job_count max_attempts event_count states attempts event_index job state names text output parse append append_number
keyCount layerCount layerIndex entryCount entryIndex nodeCount edgeCount edgeIndex operationIndex eventCount jobCount
maxAttempts eventIndex operationCount event_times event_amounts admitted_count event_index power_index result active
count prior found entry age token part line parser layerIndex _layer_index _entry_index _step keyCount
""".split()
IDENTIFIERS = list(dict.fromkeys(IDENTIFIERS))
NAME_MAP = {identifier: "v" + str(index) for index, identifier in enumerate(IDENTIFIERS)}


def shorten(source, language):
    # Protect quoted text and comments; replace whole identifiers only. Built-in
    # property names and public solve remain outside NAME_MAP.
    pattern = r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])\'|//[^\n]*|#[^\n]*|\b[A-Za-z_][A-Za-z_0-9]*\b'
    def replace(match):
        token = match.group()
        previous = source[:match.start()].rstrip()
        following = source[match.end():].lstrip()
        if previous.endswith(".") and not previous.endswith("..") and token not in {"expression", "cursor", "atom", "power", "product", "addition"}:
            return token
        if language == "python" and token == "key" and following.startswith("="):
            return token
        return NAME_MAP.get(token, token)
    return re.sub(pattern, replace, source)


def authored_files():
    output = {}
    sources = {"python": PYTHON, "javascript": JAVASCRIPT, "rust": RUST, "c": C}
    extensions = {"python": "py", "javascript": "mjs", "rust": "rs", "c": "h"}
    for family in ORACLES:
        cases = cases_for(family)
        output[ROOT / family / "task.json"] = json.dumps({
            "id": family, "title": CONTRACTS[family].splitlines()[0][2:], "cases": cases,
        }, indent=2) + "\n"
        output[ROOT / family / "contract.md"] = CONTRACTS[family]
        for language, language_sources in sources.items():
            template_manifest = json.loads((ROOT / "ledger" / "variants" / language / "descriptive" / "variant.json").read_text())
            runner_path = ROOT / "ledger" / "variants" / language / "descriptive" / "starter" / ("runner." + {"c": "c"}.get(language, extensions[language]))
            runner = runner_path.read_text()
            if language == "c":
                runner = runner.replace('printf("%lld\\n", solve(line))', 'printf("%s\\n", solve(line))')
            reference = (C_PREFIX if language == "c" else "") + language_sources[family]
            starter = baseline(language, family, reference)
            for naming in ("descriptive", "short"):
                directory = ROOT / family / "variants" / language / naming
                manifest = {**template_manifest, "task": family, "naming": naming}
                output[directory / "variant.json"] = json.dumps(manifest, indent=2) + "\n"
                output[directory / "starter" / runner_path.name] = runner
                output[directory / "starter" / manifest["source"]] = shorten(starter, language) if naming == "short" else starter
                output[directory / "reference" / manifest["source"]] = shorten(reference, language) if naming == "short" else reference
    return output


def main():
    files = authored_files()
    if "--check" in sys.argv:
        changed = [str(path.relative_to(ROOT)) for path, content in files.items()
                   if not path.is_file() or path.read_text() != content]
        if changed:
            raise SystemExit("Authored fixtures differ: " + ", ".join(changed))
        print(f"Verified {len(files)} deterministic fixture files for seven added families.")
    else:
        for path, content in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        print(f"Wrote {len(files)} fixture files for seven added families.")


def ledger_oracle(line):
    tokens = line.split()
    events = [tuple(tokens[offset:offset + 3]) for offset in range(1, len(tokens), 3)]
    first = {}
    for position, event in enumerate(events):
        if event[1] not in first:
            first[event[1]] = position
    accepted = [(position, event) for position, event in enumerate(events)
                if first[event[1]] == position]
    # Sum surviving additions rather than updating the reference's running balance.
    return str(sum(int(amount) for position, (kind, identity, amount) in accepted
                   if kind == "A" and not any(later > position and operation == "R" and target == identity
                       for later, (operation, _, target) in accepted)))


def intervals_oracle(line):
    tokens = list(map(int, line.split()))
    count = tokens[0]
    available = set()
    for offset in range(1, count * 2 + 1, 2):
        available.update(range(tokens[offset], tokens[offset + 1]))
    excluded = set()
    for offset in range(count * 2 + 2, len(tokens), 2):
        excluded.update(range(tokens[offset], tokens[offset + 1]))
    return str(len(available - excluded))


def policy_oracle(line):
    tokens = line.split()
    action, resource = tokens[:2]
    requested = tuple(resource.split("/"))
    effects = []
    for offset in range(3, len(tokens), 3):
        effect, rule_action, scope = tokens[offset:offset + 3]
        scoped = tuple(scope.split("/"))
        descendant = scoped[-1] == "*" and len(requested) > len(scoped) - 1 and requested[:len(scoped)-1] == scoped[:-1]
        if rule_action in ("*", action) and (scope == "*" or scoped == requested or descendant):
            effects.append(effect)
    return str(int("allow" in effects and "deny" not in effects))


LEGACY_ORACLES = {"ledger": ledger_oracle, "intervals": intervals_oracle, "policy": policy_oracle}
ALL_ORACLES = {**LEGACY_ORACLES, **ORACLES}


if __name__ == "__main__":
    main()
