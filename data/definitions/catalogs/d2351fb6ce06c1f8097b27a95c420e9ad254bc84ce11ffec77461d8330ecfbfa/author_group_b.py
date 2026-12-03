"""Evaluator-only challenge authoring, independent oracles, and retained fault mutations.

Run from the repository root with --check to verify exact authored bytes. The small
syntax renderer emits ordinary explicit-flow native specimens from a single reviewed
algorithm; expected outputs come from separately written set/enumeration oracles.
No authoring file, gold source, mutation, or hidden input is materialized for a solver.
"""
from __future__ import annotations

import ast
import importlib.util
import itertools
import json
import random
import sys
import textwrap
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
SEED = 20261031
FAMILIES = ("interval-pipeline", "reservation-engine", "inherited-policy", "causal-set", "dependency-resolution")


def numbers(line):
    return list(map(int, line.split()))


def encode(values):
    return " ".join(map(str, values))


def canonical_ranges(points):
    ordered = sorted(points)
    runs = []
    for point in ordered:
        if runs and runs[-1][1] == point:
            runs[-1][1] = point + 1
        else:
            runs.append([point, point + 1])
    return [len(runs), *[part for run in runs for part in run]]


def union_ranges(ranges):
    merged = []
    for low, high in sorted(ranges):
        if low == high:
            continue
        if merged and low <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], high)
        else:
            merged.append([low, high])
    return [len(merged), *[part for interval in merged for part in interval]]


def interval_oracle(line):
    data = iter(numbers(line))
    interval_count, stage_count, query_count = next(data), next(data), next(data)
    original = [tuple(next(data) for _ in range(2)) for _ in range(interval_count)]
    stages = [[tuple(next(data) for _ in range(3)) for _ in range(next(data))] for _ in range(stage_count)]
    targets = [tuple(next(data) for _ in range(2)) for _ in range(query_count)]
    # All possible cumulative shifts overapproximate reachable shifts. Pull every
    # downstream rule boundary back by each possible prefix shift. On each resulting
    # original-domain atom the complete composition is a single translation.
    critical = {value for interval in original for value in interval}
    possible_shifts = {0}
    for stage in stages:
        critical.update(boundary - shift for low, high, _ in stage for boundary in (low, high) for shift in possible_shifts)
        possible_shifts = {prior + shift for prior in possible_shifts for shift in {0, *[rule[2] for rule in stage]}}
    boundaries = sorted(critical)
    images, preimages = [], []
    for low, high in zip(boundaries, boundaries[1:]):
        if low == high or not any(start <= low and high <= end for start, end in original):
            continue
        mapped = low
        for stage in stages:
            mapped += next((shift for start, end, shift in stage if start <= mapped < end), 0)
        images.append((mapped, mapped + high - low))
        offset = mapped - low
        for start, end in targets:
            clipped_low, clipped_high = max(low, start - offset), min(high, end - offset)
            if clipped_low < clipped_high:
                preimages.append((clipped_low, clipped_high))
    return encode(union_ranges(images) + union_ranges(preimages))


def reservation_oracle(line):
    data = iter(numbers(line))
    asset_count, reservation_count, operation_count = next(data), next(data), next(data)
    pools = [list(range(next(data))) for _ in range(asset_count)]
    next_units = [len(pool) for pool in pools]
    reservations = {}
    seen = set()
    output = [operation_count + 1]

    def snapshot():
        return [len(pool) for pool in pools] + [reservations.get(identity, {"state": 0})["state"] for identity in range(reservation_count)]

    output += snapshot()
    for order in range(operation_count):
        kind, now, command, identity, priority, expiry = [next(data) for _ in range(6)]
        quantities = [next(data) for _ in range(asset_count)]
        for reservation in reservations.values():
            if reservation["state"] in (1, 2) and reservation["expiry"] <= now:
                if reservation["state"] == 2:
                    for asset, units in enumerate(reservation["units"]):
                        pools[asset].extend(units)
                reservation["state"] = 3
        if command not in seen:
            seen.add(command)
            current = reservations.get(identity)
            if kind == 0:
                for asset, quantity in enumerate(quantities):
                    pools[asset].extend(range(next_units[asset], next_units[asset] + quantity))
                    next_units[asset] += quantity
            elif kind == 1 and current is None:
                reservations[identity] = {"state": 1, "expiry": expiry, "priority": priority, "order": order, "quantities": quantities, "units": []}
            elif kind == 2 and current is not None and current["state"] in (1, 2):
                if current["state"] == 2:
                    for asset, units in enumerate(current["units"]):
                        pools[asset].extend(units)
                current["state"] = 4
            elif kind == 3 and current is not None and current["state"] == 2:
                current["state"] = 5
        pending = sorted((value for value in reservations.values() if value["state"] == 1), key=lambda value: (value["priority"], value["order"]))
        for reservation in pending:
            if all(len(pool) >= quantity for pool, quantity in zip(pools, reservation["quantities"])):
                reservation["units"] = []
                for asset, quantity in enumerate(reservation["quantities"]):
                    reservation["units"].append(pools[asset][:quantity])
                    del pools[asset][:quantity]
                reservation["state"] = 2
        output += snapshot()
    return encode(output)


def policy_oracle(line):
    data = iter(numbers(line))
    role_count, edge_count, rule_count, operation_count = [next(data) for _ in range(4)]
    parents = {role: set() for role in range(role_count)}
    for _ in range(edge_count):
        parents[next(data)].add(next(data))
    rules = []
    for identity in range(rule_count):
        role, effect, action, length = [next(data) for _ in range(4)]
        rules.append((role, effect, action, tuple(next(data) for _ in range(length))))
    active = set(range(rule_count))
    output = [0]
    query_count = 0

    def matches(pattern, path):
        @lru_cache(None)
        def visit(pattern_index, path_index):
            if pattern_index == len(pattern):
                return path_index == len(path)
            segment = pattern[pattern_index]
            if segment == 5:
                return any(visit(pattern_index + 1, next_index) for next_index in range(path_index, len(path) + 1))
            return path_index < len(path) and (segment == 4 or segment == path[path_index]) and visit(pattern_index + 1, path_index + 1)
        return visit(0, 0)

    for _ in range(operation_count):
        kind, left, right, length = [next(data) for _ in range(4)]
        path = tuple(next(data) for _ in range(length))
        if kind == 0:
            parents[left].add(right)
        elif kind == 1:
            parents[left].discard(right)
        elif kind == 2:
            active.add(left)
        elif kind == 3:
            active.discard(left)
        else:
            query_count += 1
            reachable, work = {left}, [left]
            while work:
                for parent in parents[work.pop()]:
                    if parent not in reachable:
                        reachable.add(parent)
                        work.append(parent)
            witnesses = [identity for identity, (role, effect, action, pattern) in enumerate(rules) if identity in active and role in reachable and action in (right, 3) and matches(pattern, path)]
            verdict = int(any(rules[identity][1] == 1 for identity in witnesses) and not any(rules[identity][1] == 0 for identity in witnesses))
            output += [verdict, len(witnesses), *witnesses]
    output[0] = query_count
    return encode(output)


def causal_oracle(line):
    data = iter(numbers(line))
    replica_count, operation_count = next(data), next(data)
    additions = [{} for _ in range(replica_count)]
    removed = [set() for _ in range(replica_count)]
    output = [0]
    query_count = 0

    def snapshot(replica):
        known = sorted(additions[replica])
        dead = sorted(removed[replica])
        visible = sorted({item for dot, item in additions[replica].items() if dot not in removed[replica]})
        return [replica, len(known), *[value for dot in known for value in (*dot, additions[replica][dot])], len(dead), *[value for dot in dead for value in dot], len(visible), *visible]

    for _ in range(operation_count):
        kind, replica = next(data), next(data)
        if kind == 0:
            actor, counter, item = next(data), next(data), next(data)
            additions[replica][actor, counter] = item
        elif kind == 1:
            for _ in range(next(data)):
                removed[replica].add((next(data), next(data)))
        elif kind == 2:
            item = next(data)
            removed[replica].update(dot for dot, value in additions[replica].items() if value == item and dot not in removed[replica])
        elif kind == 3:
            source = next(data)
            additions[replica].update(additions[source])
            removed[replica].update(removed[source])
        else:
            query_count += 1
            output += snapshot(replica)
    output[0] = query_count
    output.append(replica_count)
    for replica in range(replica_count):
        output += snapshot(replica)
    return encode(output)


def dependency_oracle(line):
    data = iter(numbers(line))
    package_count, root_count, rule_count = next(data), next(data), next(data)
    masks = [next(data) for _ in range(package_count)]
    roots = [tuple(next(data) for _ in range(3)) for _ in range(root_count)]
    rules = [tuple(next(data) for _ in range(6)) for _ in range(rule_count)]
    choices = [[0] + [version for version in range(1, 4) if mask & (1 << (version - 1))] for mask in masks]
    for assignment in itertools.product(*choices):
        if any(not low <= assignment[package] <= high for package, low, high in roots):
            continue
        edges = set()
        valid = True
        for source, version, kind, target, low, high in rules:
            if assignment[source] == version:
                inside = low <= assignment[target] <= high
                if (kind == 0 and not inside) or (kind == 1 and inside):
                    valid = False
                    break
                if kind == 0:
                    edges.add((target, source))
        if not valid:
            continue
        reachable = {package for package, _, _ in roots}
        while True:
            expanded = reachable | {dependency for dependency, owner in edges if owner in reachable}
            if expanded == reachable:
                break
            reachable = expanded
        selected = {package for package, version in enumerate(assignment) if version}
        if reachable != selected:
            continue
        # Enumerate order witnesses rather than the references' Kahn state machine.
        for ordering in itertools.permutations(sorted(selected)):
            positions = {package: index for index, package in enumerate(ordering)}
            if all(positions[left] < positions[right] for left, right in edges):
                return encode([1, *assignment, len(ordering), *ordering])
    return "0"


ORACLES = dict(zip(FAMILIES, (interval_oracle, reservation_oracle, policy_oracle, causal_oracle, dependency_oracle)))


class NativeRenderer:
    """Render the reviewed integer/array algorithm into transparent native source."""

    def __init__(self, body, language):
        self.body = textwrap.dedent(body).strip() + "\n"
        self.language = language
        self.tree = ast.parse(self.body)
        self.arrays = {}
        self.scalars = set()
        self.loops = {node.target.id for node in ast.walk(self.tree) if isinstance(node, ast.For)}
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
                name = node.targets[0].id
                if isinstance(node.value, ast.BinOp) and isinstance(node.value.left, ast.List):
                    self.arrays[name] = node.value.right.value
                elif name != "answers":
                    self.scalars.add(name)

    def condition(self, node):
        result = self.expression(node)
        return result if isinstance(node, (ast.Compare, ast.BoolOp, ast.UnaryOp)) and (not isinstance(node, ast.UnaryOp) or isinstance(node.op, ast.Not)) else f"({result} != 0)"

    def expression(self, node):
        language = self.language
        if isinstance(node, ast.Constant):
            return str(node.value)
        if isinstance(node, ast.Name):
            return "package_id" if self.language == "javascript" and node.id == "package" else node.id
        if isinstance(node, ast.Subscript):
            index = self.expression(node.slice)
            return f"{self.expression(node.value)}[({index}) as usize]" if language == "rust" else f"{self.expression(node.value)}[{index}]"
        if isinstance(node, ast.BinOp):
            left, right = self.expression(node.left), self.expression(node.right)
            symbols = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.FloorDiv: "/", ast.Mod: "%", ast.BitAnd: "&", ast.BitOr: "|", ast.LShift: "<<", ast.RShift: ">>"}
            value = f"({left} {symbols[type(node.op)]} {right})"
            return f"Math.floor({value})" if language == "javascript" and isinstance(node.op, ast.FloorDiv) else value
        if isinstance(node, ast.Compare):
            assert len(node.ops) == 1
            symbol = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">="}[type(node.ops[0])]
            return f"({self.expression(node.left)} {symbol} {self.expression(node.comparators[0])})"
        if isinstance(node, ast.BoolOp):
            return "(" + (" && " if isinstance(node.op, ast.And) else " || ").join(self.condition(value) for value in node.values) + ")"
        if isinstance(node, ast.UnaryOp):
            return ("!" + self.condition(node.operand)) if isinstance(node.op, ast.Not) else "(-" + self.expression(node.operand) + ")"
        if isinstance(node, ast.IfExp):
            test, yes, no = self.condition(node.test), self.expression(node.body), self.expression(node.orelse)
            return f"(if {test} {{ {yes} }} else {{ {no} }})" if language == "rust" else f"({test} ? {yes} : {no})"
        if isinstance(node, ast.Call):
            assert isinstance(node.func, ast.Name)
            name, arguments = node.func.id, [self.expression(argument) for argument in node.args]
            if name == "len":
                return f"({arguments[0]}.len() as i64)" if language == "rust" else "answer_count" if language == "c" and arguments[0] == "answers" else f"{arguments[0]}.length"
            assert name in ("min", "max")
            if language == "javascript":
                return f"Math.{name}({', '.join(arguments)})"
            if language == "rust":
                return f"({arguments[0]}).{name}({arguments[1]})"
            return f"({arguments[0]} {'<' if name == 'min' else '>'} {arguments[1]} ? {arguments[0]} : {arguments[1]})"
        raise ValueError(ast.dump(node))

    def statements(self, nodes, depth=1):
        output = []
        for node in nodes:
            prefix = "    " * depth
            if isinstance(node, ast.Assign):
                target = node.targets[0]
                if isinstance(target, ast.Name) and target.id == "answers" and isinstance(node.value, ast.List):
                    continue
                if isinstance(target, ast.Name) and target.id in self.arrays and isinstance(node.value, ast.BinOp) and isinstance(node.value.left, ast.List):
                    name = target.id
                    output.append(prefix + (f"memset({name}, 0, sizeof({name}));" if self.language == "c" else f"{name}.fill(0);"))
                else:
                    output.append(prefix + self.expression(target) + " = " + self.expression(node.value) + ";")
            elif isinstance(node, ast.AugAssign):
                output.append(prefix + self.expression(node.target) + (" += " if isinstance(node.op, ast.Add) else " -= ") + self.expression(node.value) + ";")
            elif isinstance(node, ast.Expr):
                call = node.value
                assert isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and call.func.attr == "append"
                argument = self.expression(call.args[0])
                output.append(prefix + (f"answers[answer_count++] = {argument};" if self.language == "c" else f"answers.{'push' if self.language in ('rust', 'javascript') else 'append'}({argument});"))
            elif isinstance(node, (ast.If, ast.While, ast.For)):
                if isinstance(node, ast.For):
                    assert isinstance(node.iter, ast.Call) and node.iter.func.id == "range"
                    values = node.iter.args
                    start, stop = ("0", self.expression(values[0])) if len(values) == 1 else (self.expression(values[0]), self.expression(values[1]))
                    variable = self.expression(node.target)
                    head = f"for {variable} in ({start})..({stop})" if self.language == "rust" else f"for ({'let' if self.language == 'javascript' else 'long long'} {variable} = {start}; {variable} < {stop}; {variable}++)"
                else:
                    condition = self.condition(node.test)
                    if self.language != "rust":
                        condition = "(" + condition + ")"
                    head = ("if " if isinstance(node, ast.If) else "while ") + condition
                output.append(prefix + head + " {")
                output += self.statements(node.body, depth + 1)
                output.append(prefix + "}")
                if node.orelse:
                    assert isinstance(node, ast.If)
                    output.append(prefix + "else {")
                    output += self.statements(node.orelse, depth + 1)
                    output.append(prefix + "}")
            elif isinstance(node, (ast.Break, ast.Continue)):
                output.append(prefix + ("break;" if isinstance(node, ast.Break) else "continue;"))
            else:
                raise ValueError(ast.dump(node))
        return output

    def source(self):
        if self.language == "python":
            return "def solve(line):\n    tokens = list(map(int, line.split()))\n" + textwrap.indent(self.body, "    ") + "    return ' '.join(map(str, answers))\n"
        if self.language == "javascript":
            head = ["export function solve(line) {", "    const tokens = line.trim().split(/\\s+/).map(Number);", "    const answers = [];"]
            head += [f"    let {'package_id' if name == 'package' else name} = 0;" for name in sorted(self.scalars)]
            head += [f"    const {name} = new Array({size}).fill(0);" for name, size in self.arrays.items()]
            end = "    return answers.join(' ');\n}\n"
        elif self.language == "rust":
            head = ["pub fn solve(line: &str) -> String {", "    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();", "    let mut answers: Vec<i64> = Vec::new();"]
            head += [f"    let mut {name}: i64 = 0;" for name in sorted(self.scalars)]
            head += [f"    let mut {name} = [0i64; {size}];" for name, size in self.arrays.items()]
            end = '    answers.iter().map(|value| value.to_string()).collect::<Vec<_>>().join(" ")\n}\n'
        else:
            head = ["#include <stdio.h>", "#include <stdlib.h>", "#include <string.h>", "char *solve(char *line) {", "    long long tokens[20000], answers[10000];", "    long long token_count = 0, answer_count = 0;", "    char *part = strtok(line, \" \\t\\r\\n\");", "    while (part) { tokens[token_count++] = atoll(part); part = strtok(NULL, \" \\t\\r\\n\"); }", "    static char output[65536];", "    output[0] = 0;"]
            head += [f"    long long {name} = 0;" for name in sorted(self.scalars)]
            head += [f"    long long {name}[{size}] = {{0}};" for name, size in self.arrays.items()]
            end = '    size_t used = 0;\n    for (long long index = 0; index < answer_count; index++) used += snprintf(output + used, sizeof(output) - used, "%s%lld", index ? " " : "", answers[index]);\n    return output;\n}\n'
        return "\n".join(head + self.statements(self.tree.body)) + "\n" + end


# N<=4, S<=3, <=3 rules/stage: <=4*7**3=1372 segments;
# <=5*1372=6860 preimage clips. Buffers2048 and8192 cover the declared domain.
# At most134 critical original coordinates (8 endpoints +6*(1+4+16))
# yield <=133 atoms; canonical image<=133 ranges, preimage<=665 ranges.
# <=1598 output integers of <=8 chars each fit C answers10000/output65536.
# C runner uses getline; each input has <=51 integers, far below tokens20000.
INTERVAL = """
answers = []
interval_count = tokens[0]
stage_count = tokens[1]
query_count = tokens[2]
cursor = 3
segment_start = [0] * 2048
segment_end = [0] * 2048
segment_shift = [0] * 2048
next_start = [0] * 2048
next_end = [0] * 2048
next_shift = [0] * 2048
pending_start = [0] * 2048
pending_end = [0] * 2048
remaining_start = [0] * 2048
remaining_end = [0] * 2048
rule_count = [0] * 4
rule_start = [0] * 24
rule_end = [0] * 24
rule_shift = [0] * 24
query_start = [0] * 5
query_end = [0] * 5
range_low = [0] * 16384
range_high = [0] * 16384
range_counts = [0] * 2
merged_low = [0] * 8192
merged_high = [0] * 8192
segment_count = 0
for interval_index in range(interval_count):
    low = tokens[cursor]
    high = tokens[cursor + 1]
    cursor += 2
    if low < high:
        segment_start[segment_count] = low
        segment_end[segment_count] = high
        segment_count += 1
for stage_index in range(stage_count):
    rule_count[stage_index] = tokens[cursor]
    cursor += 1
    for rule_index in range(rule_count[stage_index]):
        slot = stage_index * 6 + rule_index
        rule_start[slot] = tokens[cursor]
        rule_end[slot] = tokens[cursor + 1]
        rule_shift[slot] = tokens[cursor + 2]
        cursor += 3
for query_index in range(query_count):
    query_start[query_index] = tokens[cursor]
    query_end[query_index] = tokens[cursor + 1]
    cursor += 2
for stage_index in range(stage_count):
    next_count = 0
    for segment_index in range(segment_count):
        old_shift = segment_shift[segment_index]
        pending_start[0] = segment_start[segment_index]
        pending_end[0] = segment_end[segment_index]
        pending_count = 1
        for rule_index in range(rule_count[stage_index]):
            slot = stage_index * 6 + rule_index
            remaining_count = 0
            for pending_index in range(pending_count):
                low = pending_start[pending_index]
                high = pending_end[pending_index]
                overlap_low = max(low, rule_start[slot] - old_shift)
                overlap_high = min(high, rule_end[slot] - old_shift)
                if overlap_low < overlap_high:
                    next_start[next_count] = overlap_low
                    next_end[next_count] = overlap_high
                    next_shift[next_count] = old_shift + rule_shift[slot]
                    next_count += 1
                    if low < overlap_low:
                        remaining_start[remaining_count] = low
                        remaining_end[remaining_count] = overlap_low
                        remaining_count += 1
                    if overlap_high < high:
                        remaining_start[remaining_count] = overlap_high
                        remaining_end[remaining_count] = high
                        remaining_count += 1
                else:
                    remaining_start[remaining_count] = low
                    remaining_end[remaining_count] = high
                    remaining_count += 1
            pending_count = remaining_count
            for pending_index in range(pending_count):
                pending_start[pending_index] = remaining_start[pending_index]
                pending_end[pending_index] = remaining_end[pending_index]
        for pending_index in range(pending_count):
            next_start[next_count] = pending_start[pending_index]
            next_end[next_count] = pending_end[pending_index]
            next_shift[next_count] = old_shift
            next_count += 1
    segment_count = next_count
    for segment_index in range(segment_count):
        segment_start[segment_index] = next_start[segment_index]
        segment_end[segment_index] = next_end[segment_index]
        segment_shift[segment_index] = next_shift[segment_index]
for segment_index in range(segment_count):
    low = segment_start[segment_index]
    high = segment_end[segment_index]
    shift = segment_shift[segment_index]
    slot = range_counts[0]
    range_low[slot] = low + shift
    range_high[slot] = high + shift
    range_counts[0] += 1
    for query_index in range(query_count):
        original_low = max(low, query_start[query_index] - shift)
        original_high = min(high, query_end[query_index] - shift)
        if original_low < original_high:
            slot = 8192 + range_counts[1]
            range_low[slot] = original_low
            range_high[slot] = original_high
            range_counts[1] += 1
for population in range(2):
    base = population * 8192
    count = range_counts[population]
    for sort_step in range(count):
        for range_index in range(count - 1):
            slot = base + range_index
            if range_low[slot] > range_low[slot + 1] or (range_low[slot] == range_low[slot + 1] and range_high[slot] > range_high[slot + 1]):
                temporary = range_low[slot]
                range_low[slot] = range_low[slot + 1]
                range_low[slot + 1] = temporary
                temporary = range_high[slot]
                range_high[slot] = range_high[slot + 1]
                range_high[slot + 1] = temporary
    merged_count = 0
    if count > 0:
        low = range_low[base]
        high = range_high[base]
        for range_index in range(1, count):
            slot = base + range_index
            if range_low[slot] <= high:
                high = max(high, range_high[slot])
            else:
                merged_low[merged_count] = low
                merged_high[merged_count] = high
                merged_count += 1
                low = range_low[slot]
                high = range_high[slot]
        merged_low[merged_count] = low
        merged_high[merged_count] = high
        merged_count += 1
    answers.append(merged_count)
    for range_index in range(merged_count):
        answers.append(merged_low[range_index])
        answers.append(merged_high[range_index])
"""


INTERVAL_STARTER = """
answers = []
interval_count = tokens[0]
stage_count = tokens[1]
query_count = tokens[2]
cursor = 3
source_low = [0] * 8
source_high = [0] * 8
rule_low = [0] * 6
rule_high = [0] * 6
rule_shift = [0] * 6
target_low = [0] * 5
target_high = [0] * 5
boundaries = [0] * 14
range_low = [0] * 2048
range_high = [0] * 2048
range_counts = [0] * 2
merged_low = [0] * 1024
merged_high = [0] * 1024
for source_index in range(interval_count):
    source_low[source_index] = tokens[cursor]
    source_high[source_index] = tokens[cursor + 1]
    cursor += 2
first_rule_count = 0
for stage_index in range(stage_count):
    count = tokens[cursor]
    cursor += 1
    if stage_index == 0:
        first_rule_count = count
    for rule_index in range(count):
        if stage_index == 0:
            rule_low[rule_index] = tokens[cursor]
            rule_high[rule_index] = tokens[cursor + 1]
            rule_shift[rule_index] = tokens[cursor + 2]
        cursor += 3
for target_index in range(query_count):
    target_low[target_index] = tokens[cursor]
    target_high[target_index] = tokens[cursor + 1]
    cursor += 2
for source_index in range(interval_count):
    low = source_low[source_index]
    high = source_high[source_index]
    boundary_count = 2
    boundaries[0] = low
    boundaries[1] = high
    for rule_index in range(first_rule_count):
        if low < rule_low[rule_index] and rule_low[rule_index] < high:
            boundaries[boundary_count] = rule_low[rule_index]
            boundary_count += 1
        if low < rule_high[rule_index] and rule_high[rule_index] < high:
            boundaries[boundary_count] = rule_high[rule_index]
            boundary_count += 1
    for sort_step in range(boundary_count):
        for boundary_index in range(boundary_count - 1):
            if boundaries[boundary_index] > boundaries[boundary_index + 1]:
                temporary = boundaries[boundary_index]
                boundaries[boundary_index] = boundaries[boundary_index + 1]
                boundaries[boundary_index + 1] = temporary
    for boundary_index in range(boundary_count - 1):
        atom_low = boundaries[boundary_index]
        atom_high = boundaries[boundary_index + 1]
        if atom_low < atom_high:
            shift = 0
            matched = 0
            for rule_index in range(first_rule_count):
                if not matched and rule_low[rule_index] <= atom_low and atom_low < rule_high[rule_index]:
                    shift = rule_shift[rule_index]
                    matched = 1
            slot = range_counts[0]
            range_low[slot] = atom_low + shift
            range_high[slot] = atom_high + shift
            range_counts[0] += 1
            for target_index in range(query_count):
                original_low = max(atom_low, target_low[target_index] - shift)
                original_high = min(atom_high, target_high[target_index] - shift)
                if original_low < original_high:
                    slot = 1024 + range_counts[1]
                    range_low[slot] = original_low
                    range_high[slot] = original_high
                    range_counts[1] += 1
for population in range(2):
    base = population * 1024
    count = range_counts[population]
    for sort_step in range(count):
        for range_index in range(count - 1):
            slot = base + range_index
            if range_low[slot] > range_low[slot + 1] or (range_low[slot] == range_low[slot + 1] and range_high[slot] > range_high[slot + 1]):
                temporary = range_low[slot]
                range_low[slot] = range_low[slot + 1]
                range_low[slot + 1] = temporary
                temporary = range_high[slot]
                range_high[slot] = range_high[slot + 1]
                range_high[slot + 1] = temporary
    merged_count = 0
    if count > 0:
        low = range_low[base]
        high = range_high[base]
        for range_index in range(1, count):
            slot = base + range_index
            if range_low[slot] <= high:
                high = max(high, range_high[slot])
            else:
                merged_low[merged_count] = low
                merged_high[merged_count] = high
                merged_count += 1
                low = range_low[slot]
                high = range_high[slot]
        merged_low[merged_count] = low
        merged_high[merged_count] = high
        merged_count += 1
    answers.append(merged_count)
    for range_index in range(merged_count):
        answers.append(merged_low[range_index])
        answers.append(merged_high[range_index])
"""

RESERVATION = """
answers = []
asset_count = tokens[0]
reservation_count = tokens[1]
operation_count = tokens[2]
cursor = 3
stock = [0] * 3
states = [0] * 8
priorities = [0] * 8
submitted = [0] * 8
expiries = [0] * 8
requested = [0] * 24
seen_commands = [0] * 128
visited = [0] * 8
for asset_index in range(asset_count):
    stock[asset_index] = tokens[cursor]
    cursor += 1
answers.append(operation_count + 1)
for operation_index in range(-1, operation_count):
    if operation_index >= 0:
        kind = tokens[cursor]
        now = tokens[cursor + 1]
        command_id = tokens[cursor + 2]
        identity = tokens[cursor + 3]
        priority = tokens[cursor + 4]
        expiry = tokens[cursor + 5]
        cursor += 6
        for reservation_index in range(reservation_count):
            if (states[reservation_index] == 1 or states[reservation_index] == 2) and expiries[reservation_index] <= now:
                if states[reservation_index] == 2:
                    for asset_index in range(asset_count):
                        stock[asset_index] += requested[reservation_index * 3 + asset_index]
                states[reservation_index] = 3
        if not seen_commands[command_id]:
            seen_commands[command_id] = 1
            if kind == 0:
                for asset_index in range(asset_count):
                    stock[asset_index] += tokens[cursor + asset_index]
            if kind == 1 and states[identity] == 0:
                states[identity] = 1
                priorities[identity] = priority
                submitted[identity] = operation_index
                expiries[identity] = expiry
                for asset_index in range(asset_count):
                    requested[identity * 3 + asset_index] = tokens[cursor + asset_index]
            if kind == 2 and (states[identity] == 1 or states[identity] == 2):
                if states[identity] == 2:
                    for asset_index in range(asset_count):
                        stock[asset_index] += requested[identity * 3 + asset_index]
                states[identity] = 4
            if kind == 3 and states[identity] == 2:
                states[identity] = 5
        cursor += asset_count
        for reservation_index in range(reservation_count):
            visited[reservation_index] = 0
        for scheduling_step in range(reservation_count):
            selected = -1
            for candidate in range(reservation_count):
                if states[candidate] == 1 and not visited[candidate]:
                    if selected < 0 or priorities[candidate] < priorities[selected] or (priorities[candidate] == priorities[selected] and submitted[candidate] < submitted[selected]):
                        selected = candidate
            if selected >= 0:
                visited[selected] = 1
                fits = 1
                for asset_index in range(asset_count):
                    if requested[selected * 3 + asset_index] > stock[asset_index]:
                        fits = 0
                if fits:
                    for asset_index in range(asset_count):
                        stock[asset_index] -= requested[selected * 3 + asset_index]
                    states[selected] = 2
    for asset_index in range(asset_count):
        answers.append(stock[asset_index])
    for reservation_index in range(reservation_count):
        answers.append(states[reservation_index])
"""


POLICY = """
answers = []
answers.append(0)
role_count = tokens[0]
edge_count = tokens[1]
rule_count = tokens[2]
operation_count = tokens[3]
cursor = 4
parents = [0] * 36
reachable = [0] * 6
rule_role = [0] * 12
rule_effect = [0] * 12
rule_action = [0] * 12
pattern_length = [0] * 12
patterns = [0] * 60
active = [0] * 12
path = [0] * 6
matches = [0] * 12
dynamic = [0] * 49
for edge_index in range(edge_count):
    parents[tokens[cursor] * 6 + tokens[cursor + 1]] = 1
    cursor += 2
for rule_index in range(rule_count):
    rule_role[rule_index] = tokens[cursor]
    rule_effect[rule_index] = tokens[cursor + 1]
    rule_action[rule_index] = tokens[cursor + 2]
    pattern_length[rule_index] = tokens[cursor + 3]
    active[rule_index] = 1
    cursor += 4
    for pattern_index in range(pattern_length[rule_index]):
        patterns[rule_index * 5 + pattern_index] = tokens[cursor]
        cursor += 1
query_count = 0
for operation_index in range(operation_count):
    kind = tokens[cursor]
    left = tokens[cursor + 1]
    right = tokens[cursor + 2]
    path_length = tokens[cursor + 3]
    cursor += 4
    for path_index in range(path_length):
        path[path_index] = tokens[cursor]
        cursor += 1
    if kind == 0:
        parents[left * 6 + right] = 1
    if kind == 1:
        parents[left * 6 + right] = 0
    if kind == 2:
        active[left] = 1
    if kind == 3:
        active[left] = 0
    if kind == 4:
        query_count += 1
        for role_index in range(role_count):
            reachable[role_index] = 1 if role_index == left else 0
        for closure_step in range(role_count):
            for role_index in range(role_count):
                for parent_index in range(role_count):
                    if reachable[role_index] and parents[role_index * 6 + parent_index]:
                        reachable[parent_index] = 1
        allow = 0
        deny = 0
        witness_count = 0
        for rule_index in range(rule_count):
            matches[rule_index] = 0
            if active[rule_index] and reachable[rule_role[rule_index]] and (rule_action[rule_index] == right or rule_action[rule_index] == 3):
                for cell_index in range(49):
                    dynamic[cell_index] = 0
                pattern_index = pattern_length[rule_index]
                while pattern_index >= 0:
                    path_index = path_length
                    while path_index >= 0:
                        cell = pattern_index * 7 + path_index
                        if pattern_index == pattern_length[rule_index]:
                            dynamic[cell] = 1 if path_index == path_length else 0
                        else:
                            symbol = patterns[rule_index * 5 + pattern_index]
                            if symbol == 5:
                                dynamic[cell] = 1 if dynamic[(pattern_index + 1) * 7 + path_index] or (path_index < path_length and dynamic[cell + 1]) else 0
                            else:
                                dynamic[cell] = 1 if path_index < path_length and (symbol == 4 or symbol == path[path_index]) and dynamic[(pattern_index + 1) * 7 + path_index + 1] else 0
                        path_index -= 1
                    pattern_index -= 1
                if dynamic[0]:
                    matches[rule_index] = 1
                    witness_count += 1
                    if rule_effect[rule_index] == 1:
                        allow = 1
                    else:
                        deny = 1
        answers.append(1 if allow and not deny else 0)
        answers.append(witness_count)
        for rule_index in range(rule_count):
            if matches[rule_index]:
                answers.append(rule_index)
answers[0] = query_count
"""


CAUSAL_SNAPSHOT = """
answers.append(replica)
known_count = 0
removed_count = 0
for dot_index in range(24):
    if additions[replica * 24 + dot_index]:
        known_count += 1
    if tombstones[replica * 24 + dot_index]:
        removed_count += 1
answers.append(known_count)
for dot_index in range(24):
    if additions[replica * 24 + dot_index]:
        answers.append(dot_index // 8)
        answers.append(dot_index % 8 + 1)
        answers.append(additions[replica * 24 + dot_index] - 1)
answers.append(removed_count)
for dot_index in range(24):
    if tombstones[replica * 24 + dot_index]:
        answers.append(dot_index // 8)
        answers.append(dot_index % 8 + 1)
visible_count = 0
for item_index in range(6):
    visible[item_index] = 0
    for dot_index in range(24):
        if additions[replica * 24 + dot_index] == item_index + 1 and not tombstones[replica * 24 + dot_index]:
            visible[item_index] = 1
    visible_count += visible[item_index]
answers.append(visible_count)
for item_index in range(6):
    if visible[item_index]:
        answers.append(item_index)
"""

CAUSAL = """
answers = []
answers.append(0)
replica_count = tokens[0]
operation_count = tokens[1]
cursor = 2
additions = [0] * 72
tombstones = [0] * 72
visible = [0] * 6
query_count = 0
for operation_index in range(operation_count):
    kind = tokens[cursor]
    replica = tokens[cursor + 1]
    cursor += 2
    if kind == 0:
        actor = tokens[cursor]
        counter = tokens[cursor + 1]
        item = tokens[cursor + 2]
        cursor += 3
        dot = actor * 8 + counter - 1
        additions[replica * 24 + dot] = item + 1
    if kind == 1:
        removal_count = tokens[cursor]
        cursor += 1
        for removal_index in range(removal_count):
            dot = tokens[cursor] * 8 + tokens[cursor + 1] - 1
            cursor += 2
            tombstones[replica * 24 + dot] = 1
    if kind == 2:
        item = tokens[cursor]
        cursor += 1
        for dot_index in range(24):
            if additions[replica * 24 + dot_index] == item + 1:
                tombstones[replica * 24 + dot_index] = 1
    if kind == 3:
        source_replica = tokens[cursor]
        cursor += 1
        for dot_index in range(24):
            if additions[source_replica * 24 + dot_index]:
                additions[replica * 24 + dot_index] = additions[source_replica * 24 + dot_index]
            if tombstones[source_replica * 24 + dot_index]:
                tombstones[replica * 24 + dot_index] = 1
    if kind == 4:
        query_count += 1
""" + textwrap.indent(textwrap.dedent(CAUSAL_SNAPSHOT), "        ") + """
answers[0] = query_count
answers.append(replica_count)
for replica in range(replica_count):
""" + textwrap.indent(textwrap.dedent(CAUSAL_SNAPSHOT), "    ")


CAUSAL_STARTER = """
answers = []
answers.append(0)
replica_count = tokens[0]
operation_count = tokens[1]
cursor = 2
additions = [0] * 24
tombstones = [0] * 24
visible = [0] * 6
query_count = 0
for operation_index in range(operation_count):
    kind = tokens[cursor]
    replica = tokens[cursor + 1]
    cursor += 2
    if kind == 0:
        actor = tokens[cursor]
        counter = tokens[cursor + 1]
        item = tokens[cursor + 2]
        cursor += 3
        dot = actor * 8 + counter - 1
        additions[dot] = item + 1
    if kind == 1:
        removal_count = tokens[cursor]
        cursor += 1
        for removal_index in range(removal_count):
            dot = tokens[cursor] * 8 + tokens[cursor + 1] - 1
            cursor += 2
            if additions[dot]:
                tombstones[dot] = 1
    if kind == 2:
        item = tokens[cursor]
        cursor += 1
        for dot_index in range(24):
            if additions[dot_index] == item + 1:
                tombstones[dot_index] = 1
    if kind == 3:
        cursor += 1
    if kind == 4:
        query_count += 1

        answers.append(replica)
        known_count = 0
        removed_count = 0
        for dot_index in range(24):
            if additions[dot_index]:
                known_count += 1
            if tombstones[dot_index]:
                removed_count += 1
        answers.append(known_count)
        for dot_index in range(24):
            if additions[dot_index]:
                answers.append(dot_index // 8)
                answers.append(dot_index % 8 + 1)
                answers.append(additions[dot_index] - 1)
        answers.append(removed_count)
        for dot_index in range(24):
            if tombstones[dot_index]:
                answers.append(dot_index // 8)
                answers.append(dot_index % 8 + 1)
        visible_count = 0
        for item_index in range(6):
            visible[item_index] = 0
            for dot_index in range(24):
                if additions[dot_index] == item_index + 1 and not tombstones[dot_index]:
                    visible[item_index] = 1
            visible_count += visible[item_index]
        answers.append(visible_count)
        for item_index in range(6):
            if visible[item_index]:
                answers.append(item_index)
answers[0] = query_count
answers.append(replica_count)
for replica in range(replica_count):

    answers.append(replica)
    known_count = 0
    removed_count = 0
    for dot_index in range(24):
        if additions[dot_index]:
            known_count += 1
        if tombstones[dot_index]:
            removed_count += 1
    answers.append(known_count)
    for dot_index in range(24):
        if additions[dot_index]:
            answers.append(dot_index // 8)
            answers.append(dot_index % 8 + 1)
            answers.append(additions[dot_index] - 1)
    answers.append(removed_count)
    for dot_index in range(24):
        if tombstones[dot_index]:
            answers.append(dot_index // 8)
            answers.append(dot_index % 8 + 1)
    visible_count = 0
    for item_index in range(6):
        visible[item_index] = 0
        for dot_index in range(24):
            if additions[dot_index] == item_index + 1 and not tombstones[dot_index]:
                visible[item_index] = 1
        visible_count += visible[item_index]
    answers.append(visible_count)
    for item_index in range(6):
        if visible[item_index]:
            answers.append(item_index)"""

DEPENDENCY_PARSE = """
answers = []
package_count = tokens[0]
root_count = tokens[1]
rule_count = tokens[2]
cursor = 3
masks = [0] * 6
root_low = [0] * 6
root_high = [0] * 6
rule_source = [0] * 30
rule_version = [0] * 30
rule_kind = [0] * 30
rule_target = [0] * 30
rule_low = [0] * 30
rule_high = [0] * 30
assignment = [0] * 6
reachable = [0] * 6
edges = [0] * 36
built = [0] * 6
ordering = [0] * 6
for package_index in range(package_count):
    masks[package_index] = tokens[cursor]
    root_high[package_index] = 3
    cursor += 1
for root_index in range(root_count):
    package = tokens[cursor]
    root_low[package] = max(root_low[package], tokens[cursor + 1])
    root_high[package] = min(root_high[package], tokens[cursor + 2])
    cursor += 3
for rule_index in range(rule_count):
    rule_source[rule_index] = tokens[cursor]
    rule_version[rule_index] = tokens[cursor + 1]
    rule_kind[rule_index] = tokens[cursor + 2]
    rule_target[rule_index] = tokens[cursor + 3]
    rule_low[rule_index] = tokens[cursor + 4]
    rule_high[rule_index] = tokens[cursor + 5]
    cursor += 6
"""

DEPENDENCY_WITNESS = """
for package_index in range(package_count):
    reachable[package_index] = 1 if root_low[package_index] > 0 else 0
    built[package_index] = 0
for edge_index in range(36):
    edges[edge_index] = 0
for rule_index in range(rule_count):
    source = rule_source[rule_index]
    target = rule_target[rule_index]
    if assignment[source] == rule_version[rule_index] and rule_kind[rule_index] == 0:
        edges[target * 6 + source] = 1
for closure_step in range(package_count):
    for dependency in range(package_count):
        for owner in range(package_count):
            if reachable[owner] and edges[dependency * 6 + owner]:
                reachable[dependency] = 1
selected_count = 0
for package_index in range(package_count):
    if assignment[package_index] > 0:
        selected_count += 1
        if not reachable[package_index]:
            valid = 0
order_count = 0
for build_step in range(selected_count):
    selected = -1
    for candidate in range(package_count):
        if assignment[candidate] > 0 and not built[candidate]:
            available = 1
            for predecessor in range(package_count):
                if edges[predecessor * 6 + candidate] and not built[predecessor]:
                    available = 0
            if available and selected < 0:
                selected = candidate
    if selected < 0:
        valid = 0
    else:
        built[selected] = 1
        ordering[order_count] = selected
        order_count += 1
"""

DEPENDENCY_EMIT = """
answers.append(1)
for package_index in range(package_count):
    answers.append(assignment[package_index])
answers.append(order_count)
for order_index in range(order_count):
    answers.append(ordering[order_index])
"""

DEPENDENCY = DEPENDENCY_PARSE + """
for package_index in range(package_count):
    assignment[package_index] = -1
depth = 0
found = 0
while depth >= 0:
    next_version = assignment[depth] + 1
    while next_version <= 3:
        if next_version == 0 or (masks[depth] & (1 << (next_version - 1))):
            break
        next_version += 1
    if next_version > 3:
        assignment[depth] = -1
        depth -= 1
        continue
    assignment[depth] = next_version
    valid = 1
    for package_index in range(depth + 1):
        if root_low[package_index] > 0 and (assignment[package_index] < root_low[package_index] or assignment[package_index] > root_high[package_index]):
            valid = 0
    for rule_index in range(rule_count):
        source = rule_source[rule_index]
        target = rule_target[rule_index]
        if source <= depth and target <= depth and assignment[source] == rule_version[rule_index]:
            inside = 1 if rule_low[rule_index] <= assignment[target] and assignment[target] <= rule_high[rule_index] else 0
            if (rule_kind[rule_index] == 0 and not inside) or (rule_kind[rule_index] == 1 and inside):
                valid = 0
    if not valid:
        continue
    if depth + 1 < package_count:
        depth += 1
        assignment[depth] = -1
        continue
""" + textwrap.indent(textwrap.dedent(DEPENDENCY_WITNESS), "    ") + """
    if valid:
        found = 1
""" + textwrap.indent(textwrap.dedent(DEPENDENCY_EMIT), "        ") + """
        break
if not found:
    answers.append(0)
"""

DEPENDENCY_STARTER = DEPENDENCY_PARSE + """
valid = 1
for package_index in range(package_count):
    if root_low[package_index] > 0:
        assignment[package_index] = 1
for closure_step in range(package_count):
    for rule_index in range(rule_count):
        if assignment[rule_source[rule_index]] == 1 and rule_version[rule_index] == 1 and rule_kind[rule_index] == 0:
            assignment[rule_target[rule_index]] = 1
for package_index in range(package_count):
    if assignment[package_index] and not (masks[package_index] & 1):
        valid = 0
    if root_low[package_index] > 0 and not (root_low[package_index] <= assignment[package_index] and assignment[package_index] <= root_high[package_index]):
        valid = 0
for rule_index in range(rule_count):
    if assignment[rule_source[rule_index]] == rule_version[rule_index]:
        inside = 1 if rule_low[rule_index] <= assignment[rule_target[rule_index]] and assignment[rule_target[rule_index]] <= rule_high[rule_index] else 0
        if (rule_kind[rule_index] == 0 and not inside) or (rule_kind[rule_index] == 1 and inside):
            valid = 0
""" + DEPENDENCY_WITNESS + """
if valid:
""" + textwrap.indent(textwrap.dedent(DEPENDENCY_EMIT), "    ") + """
else:
    answers.append(0)
"""

REFERENCES = dict(zip(FAMILIES, (INTERVAL, RESERVATION, POLICY, CAUSAL, DEPENDENCY)))


def starter_body(family):
    body = REFERENCES[family]
    if family == "interval-pipeline":
        return INTERVAL_STARTER
    if family == "reservation-engine":
        start = body.index("        for reservation_index in range(reservation_count):\n            if (states")
        end = body.index("        if not seen_commands[command_id]:", start)
        body = body[:start] + body[end:]
        start = body.index("        if not seen_commands[command_id]:")
        end = body.index("        cursor += asset_count", start)
        command = body[start:end].splitlines()[2:]
        body = body[:start] + "\n".join(line[4:] for line in command) + "\n" + body[end:]
        body = body.replace("seen_commands = [0] * 128\n", "")
        body = body.replace("priorities[candidate] < priorities[selected] or (priorities[candidate] == priorities[selected] and submitted[candidate] < submitted[selected])", "submitted[candidate] < submitted[selected]")
        for unused in ("priorities = [0] * 8\n", "expiries = [0] * 8\n", "            priorities[identity] = priority\n", "            expiries[identity] = expiry\n"):
            body = body.replace(unused, "")
        return body
    if family == "inherited-policy":
        start = body.index("        for closure_step in range(role_count):")
        end = body.index("        allow = 0", start)
        body = body[:start] + body[end:]
        start = body.index("                            if symbol == 5:")
        end = body.index("                        path_index -= 1", start)
        regular = body[start:end].split("                            else:\n")[1]
        return body[:start] + textwrap.indent(textwrap.dedent(regular), "                            ") + body[end:]
    if family == "causal-set":
        return CAUSAL_STARTER
    return DEPENDENCY_STARTER


CONTRACTS = {
"interval-pipeline": """# Piecewise translation pipeline and source preimages

Extend a one-stage interval translation service to compose every supplied stage.
One line contains N S Q, N source intervals (low high), then S stages. Each stage
starts with a rule count followed by (low high shift) triples in priority order.
Finally there are Q target intervals. All intervals are half-open [low,high).
A stage translates a value x by the shift of its FIRST rule containing x; if no
rule matches, x stays unchanged. Later stages receive the previous stage's value.
Rules may overlap, shifts may be negative, and distinct sources may share an image.
Source intervals form a set: overlaps and duplicates never multiply coverage.

Return two canonical interval sets: (1) the forward image of the entire source set;
(2) ORIGINAL source values whose final mapped value belongs to the target union.
For each set emit its interval count followed by low high pairs, in ascending order,
with overlapping or adjacent intervals coalesced. Concatenate the two encodings with
single spaces. Empty sets are encoded by 0. Preserve one-stage behavior.

N is 0..4, S is 1..3, Q is 0..5. Source endpoints are integers in -1000000..1000000.
Each stage has 0..3 rules with endpoints in -5000000..5000000 and shifts in
-1000000..1000000. Target endpoints are in -5000000..5000000. Every low <= high. Integers represent continuous
interval boundaries; there are no fractional endpoints. Each line is independent,
valid, and complete. Identity gaps are mapped through every subsequent stage too.
""",
"reservation-engine": """# Atomic reservations with priorities, expiry, and command identity

Extend a FIFO multiasset reservation engine with priorities, absolute expiry, and
idempotent commands. A line begins A R N, then A initial available stock values,
then N records: kind time command_id reservation_id priority expiry q0 ... q(A-1).
Kinds are 0 restock, 1 submit, 2 cancel, 3 commit, 4 observe. Times never decrease.
Before EACH record, expire pending/allocated reservations with expiry <= time.
An allocated expiry returns every reserved asset; pending expiry returns nothing.
Then apply only the FIRST occurrence of command_id (even an ineffective command
consumes its ID). Duplicates still advance expiry and scheduling and produce a snapshot.

Restock adds the q vector. Submit accepts only a never-before-used reservation ID,
stores its q vector/priority/expiry, and makes it pending. Cancel changes pending or
allocated to cancelled, restoring assets only if allocated. Commit changes allocated
to committed and permanently consumes its reserved assets. Other state/action pairs
are ignored. Reservation IDs are never reused, including after expiry/cancel/commit.
Observe performs no command mutation. For nonsubmit/nonrestock operations the q vector
is ignored; priority/expiry are ignored except on the first accepted submit.

AFTER the command, scan pending reservations by ascending priority (0 highest), then
original accepted-submit order. Allocate each atomically if ALL assets fit; otherwise
leave it pending and continue to lower-priority requests. No partial consumption or
preemption is allowed. Zero-quantity requests may allocate. Expiry precedes a commit
at the same time. Command duplicates do not reset priority, expiry, or submit order.

Emit N+1 then N+1 snapshots: initial state, followed by state after each record's
scheduling. A snapshot is A available stocks followed by R states in ascending ID.
State codes: 0 unseen, 1 pending, 2 allocated, 3 expired, 4 cancelled, 5 committed.
Use decimal integers and single spaces. Preserve FIFO behavior when all priorities
are equal, no command IDs repeat, and no reservation has expired.

A is 1..3, R 1..8, N 0..80. Stocks and quantities are 0..15. Times are 0..200,
command IDs 0..127, reservation IDs 0..R-1, priorities 0..3, expiry 0..240.
Every submit record has expiry > its time. All input is valid, independent, complete.
""",
"inherited-policy": """# Revocable inherited policies with anchored segment globs

Extend the direct-role policy service with transitive inheritance and ** globs.
A line begins R E K N, then E child parent edges, then K rule definitions in ID order.
A rule is role effect action L followed by L pattern segments. Rule IDs are 0..K-1;
all rules start enabled. Effects are 0 deny, 1 allow. Actions 0..2 are literal, 3 any.
Pattern segments 0..3 are literal, 4 is * (exactly one segment), 5 is ** (zero or more).
Matching is anchored to the WHOLE path. An empty pattern matches only an empty path;
** can match empty; consecutive ** are legal. No wildcard is a substring matcher.

Then N operations are kind left right L followed by L path segments (each 0..3).
Kind 0 attaches child=left to parent=right; kind 1 removes that edge. Duplicate attach
and absent detach are no-ops. Kind 2 enables rule left; kind 3 disables rule left.
For kinds 0..3 L=0 and unused right is 0 for rule toggles. Kind 4 queries role=left,
action=right, and the following path. A role inherits itself and every reachable
parent at query time. Cycles/self-edges are legal and must terminate. Edge and rule
changes take effect on subsequent queries; an alternative inheritance path survives
removal of another edge. Disabled deny rules have no effect.

For each query find ALL enabled rules on inherited roles with matching action/path.
Any matching deny wins; else any allow grants; otherwise deny. Return query_count,
then for each query: decision (0/1), witness_count, and every matching rule ID sorted
ascending, including overridden allow/deny rules. No queries returns 0. Preserve
direct-role literal/* behavior when the inheritance graph is empty and no ** occurs.

R is 1..6, E 0..12, K 0..12, N 0..60. Patterns have 0..5 segments; query paths 0..6.
Roles/actions/IDs are in range; toggle operations exist only when K>0. Each line is
independent, valid, complete. A query does not modify the graph or rule activation.
""",
"causal-set": """# Observed-remove set with causal delivery and state merge

Extend an ordered single-replica observed-remove set to robust replicated delivery.
A line begins R N then N variable records. A dot is (actor,counter), actor 0..2,
counter 1..8. Its item is 0..5. Every delivery of the same dot has the SAME item.
Each replica starts with an empty map of known additions and an empty tombstone set.

0 replica actor counter item: deliver an add, retaining its dot/item even if tombstoned.
1 replica D (actor counter)*D: deliver a removal context; tombstone EVERY listed dot,
including unknown dots whose additions may arrive later. Duplicates are idempotent.
2 replica item: local observed removal; tombstone all currently known visible dots
for that item, but not unseen/concurrent dots. No new dot is created by a removal.
3 destination source: state merge; union BOTH addition maps and tombstone sets into
destination only. Source is unchanged; self-merge and repeated merge are idempotent.
4 replica: query without mutation. Delivery order may be arbitrary and tags sparse.
A visible item has at least one known add dot not in that replica's tombstones.

Return query_count, followed by each query's full snapshot, then R followed by final
snapshots for replicas 0..R-1. Snapshot format: replica, known_count, sorted known
triples actor counter item, tombstone_count, sorted tombstone pairs actor counter,
visible_count, sorted unique visible items. Sort dots by actor then counter. Retain
known tombstoned additions and tombstones without known additions in the snapshot.
Use single spaces. Preserve ordered single-replica behavior when each removed context
contains only already known dots and no state merges occur.

R is 1..3, N 0..60, D 0..24; replica IDs are in range. Records may duplicate existing
deliveries and removal dots. All input is valid and complete; each line resets state.
""",
"dependency-resolution": """# Versioned dependencies with exclusions and canonical build witness

Extend a single-version package resolver to choose among versions 1..3 with backtracking.
A line begins P B C, then P availability masks. Bit (version-1) indicates that version
is available; 0 means no available versions. Then B root constraints package low high,
then C conditional rules: source source_version kind target low high. Kind 0 requires
target to be installed in the inclusive version interval; kind 1 excludes target
versions in that interval (an absent target is allowed). A rule applies only when its
source is installed at exactly source_version. Multiple root/rule constraints combine.

Assignment entries are 0 absent or 1..3 installed. All roots must be installed within
every root interval. Every installed package must be reachable from a root by following
active kind-0 dependency edges; unrelated extras are forbidden. Active dependency edges
must be acyclic, including no self-dependency. Cycles in inactive versions do not matter.
Repeated constraints/edges do not change meaning. Exclusions create no dependency edges.

Choose the lexicographically SMALLEST complete assignment vector in package-ID order
under 0<1<2<3. This is not minimum version sum or minimum package count. If impossible,
emit 0. Otherwise emit 1, all P assignment entries, installed_count, then the
lexicographically smallest topological build order of installed package IDs: dependencies
before dependents, choosing the smallest currently buildable ID each step. Empty roots
produce the all-absent assignment and empty order. Preserve single-version behavior.

P is 1..6, B 0..8, C 0..30. Availability masks 0..7, IDs 0..P-1, versions and interval
bounds 1..3 with low<=high. All input is independent, valid, and complete. This contract
requires an exact satisfiability/optimality decision; a locally greedy choice may fail.
""",
}


def interval_input(intervals, stages, targets):
    return encode([len(intervals), len(stages), len(targets), *[value for pair in intervals for value in pair], *[value for stage in stages for value in [len(stage), *[part for rule in stage for part in rule]]], *[value for pair in targets for value in pair]])


def reservation_input(assets, reservations, stock, operations):
    return encode([assets, reservations, len(operations), *stock, *[value for operation in operations for value in operation]])


def policy_input(roles, edges, rules, operations):
    return encode([roles, len(edges), len(rules), len(operations), *[value for edge in edges for value in edge], *[value for role, effect, action, pattern in rules for value in [role, effect, action, len(pattern), *pattern]], *[value for kind, left, right, path in operations for value in [kind, left, right, len(path), *path]]])


def causal_input(replicas, operations):
    return encode([replicas, len(operations), *[value for operation in operations for value in operation]])


def dependency_input(masks, roots, rules):
    return encode([len(masks), len(roots), len(rules), *masks, *[value for root in roots for value in root], *[value for rule in rules for value in rule]])


PUBLIC = {
"interval-pipeline": [
    interval_input([(-2, 4)], [[(-2, 1, 4)], [(2, 5, -3)]], [(-1, 2)]),
    interval_input([(0, 3), (5, 8)], [[(5, 8, -5)], [(0, 2, 7)]], [(7, 9)]),
    interval_input([(-4, 5)], [[(-2, 3, 5), (0, 5, -2)], []], [(3, 8)]),
],
"reservation-engine": [
    reservation_input(2, 2, [1, 1], [(1, 0, 0, 0, 2, 3, 1, 1), (1, 0, 1, 1, 0, 8, 1, 0), (4, 3, 2, 0, 0, 0, 0, 0)]),
    reservation_input(1, 2, [0], [(1, 0, 0, 0, 3, 8, 1), (1, 0, 1, 1, 0, 8, 1), (0, 1, 2, 0, 0, 0, 1)]),
    reservation_input(1, 1, [0], [(0, 0, 5, 0, 0, 0, 2), (0, 1, 5, 0, 0, 0, 9), (1, 1, 6, 0, 0, 5, 2), (3, 5, 7, 0, 0, 0, 0)]),
],
"inherited-policy": [
    policy_input(2, [(0, 1), (1, 0)], [(1, 1, 3, [5])], [(4, 0, 1, []), (4, 0, 0, [1, 2])]),
    policy_input(1, [], [(0, 1, 0, [5]), (0, 0, 3, [1, 5])], [(4, 0, 0, [1]), (3, 1, 0, []), (4, 0, 0, [1])]),
    policy_input(3, [(0, 1), (0, 2), (2, 1)], [(1, 1, 1, [4, 5, 2])], [(1, 0, 1, []), (4, 0, 1, [0, 2]), (1, 2, 1, []), (4, 0, 1, [0, 2])]),
],
"causal-set": [
    causal_input(2, [(1, 0, 1, 0, 1), (0, 1, 0, 1, 3), (3, 1, 0), (4, 1)]),
    causal_input(2, [(0, 0, 0, 1, 2), (0, 1, 1, 1, 2), (2, 0, 2), (3, 0, 1), (4, 0)]),
    causal_input(1, [(0, 0, 0, 1, 4), (0, 0, 0, 1, 4), (2, 0, 4), (0, 0, 0, 1, 4), (4, 0)]),
],
"dependency-resolution": [
    dependency_input([3, 1], [(0, 1, 2)], [(0, 1, 0, 1, 2, 2)]),
    dependency_input([3, 3], [(0, 1, 2)], [(0, 1, 0, 1, 1, 1), (1, 1, 0, 0, 1, 1)]),
    dependency_input([7, 7, 1], [(0, 1, 3), (2, 1, 1)], [(0, 1, 1, 2, 1, 1), (0, 2, 0, 1, 2, 3)]),
],
}


def targeted_features(family):
    if family == "interval-pipeline":
        return [interval_input([(0, 4)], [[(0, 4, 3)], [(3, 7, 4)]], [(7, 11)]), interval_input([(0, 6)], [[(0, 5, 5), (2, 6, -2)], [(5, 10, -4)]], [(1, 4)]), interval_input([(-5, -1), (4, 8)], [[(4, 8, -9)], [], [(-5, -3, 6)]], [(1, 3)])]
    if family == "reservation-engine":
        return [reservation_input(1, 1, [2], [(1, 0, 0, 0, 0, 2, 2), (3, 2, 1, 0, 0, 0, 0)]), reservation_input(1, 1, [0], [(0, 0, 9, 0, 0, 0, 1), (0, 1, 9, 0, 0, 0, 1)]), reservation_input(1, 3, [0], [(1, 0, 0, 0, 3, 9, 2), (1, 0, 1, 1, 0, 9, 2), (0, 1, 2, 0, 0, 0, 2)])]
    if family == "inherited-policy":
        return [policy_input(3, [(0, 1), (1, 2), (2, 0)], [(2, 1, 0, [2])], [(4, 0, 0, [2])]), policy_input(1, [], [(0, 1, 3, [1, 5, 2])], [(4, 0, 1, [1, 2]), (4, 0, 2, [1, 0, 1, 2])]), policy_input(1, [], [(0, 1, 0, [4]), (0, 0, 3, [4])], [(4, 0, 0, [3])])]
    if family == "causal-set":
        return [causal_input(1, [(1, 0, 1, 2, 8), (0, 0, 2, 8, 1), (4, 0)]), causal_input(2, [(0, 0, 0, 2, 3), (0, 1, 0, 2, 3), (2, 0, 3), (3, 1, 0), (4, 1)]), causal_input(1, [(0, 0, 0, 3, 1), (0, 0, 1, 3, 2), (2, 0, 1), (4, 0)])]
    return [dependency_input([3, 1], [(0, 1, 2), (1, 1, 1)], [(0, 1, 1, 1, 1, 1)]), dependency_input([1, 1], [(0, 1, 1)], [(0, 1, 0, 1, 1, 1), (1, 1, 0, 0, 1, 1)]), dependency_input([7, 7], [], []),
        dependency_input([3, 3, 4, 7, 1, 1], [(0, 1, 2), (4, 1, 1)], [(0, 1, 0, 5, 2, 2), (0, 2, 0, 1, 1, 2), (1, 1, 1, 4, 1, 1), (1, 2, 0, 2, 3, 3)]),
        dependency_input([3, 1, 1], [(2, 1, 1)], [(2, 1, 0, 0, 1, 2), (0, 1, 0, 1, 1, 1)]),
        dependency_input([1, 1, 1, 7], [(0, 1, 1), (1, 1, 1)], [(0, 1, 0, 2, 1, 1), (1, 1, 0, 2, 1, 1)]),
    ]


def positive_dependency_input(rng, regression):
    packages = rng.randint(3, 6)
    if regression:
        roots = [(0, 1, 3)] + [(rng.randrange(packages), 1, 3) for _ in range(rng.randrange(4))]
        rules = [(source, 1, 0, target, 1, 1) for source in range(packages) for target in range(source + 1, packages) if rng.randrange(2)]
        return dependency_input([1] * packages, roots, rules)
    chosen = [rng.randint(1, 3) for _ in range(packages)]
    chosen[-1] = rng.randint(2, 3)
    masks = [rng.randrange(8) | (1 << (version - 1)) for version in chosen]
    roots = [(0, 1, 3), (packages - 1, chosen[-1], chosen[-1])]
    rules = []
    for source in range(packages - 1):
        for version in range(1, 4):
            if masks[source] & (1 << (version - 1)):
                if version == chosen[source]:
                    low, high = rng.randint(1, chosen[source + 1]), rng.randint(chosen[source + 1], 3)
                else:
                    low = rng.randint(1, 3)
                    high = rng.randint(low, 3)
                rules.append((source, version, 0, source + 1, low, high))
    for _ in range(rng.randrange(10)):
        source, target = rng.randrange(packages), rng.randrange(packages)
        forbidden = rng.choice([version for version in range(1, 4) if version != chosen[target]])
        rules.append((source, chosen[source], 1, target, forbidden, forbidden))
    return dependency_input(masks, roots, rules)


def random_input(family, rng, regression):
    if family == "interval-pipeline":
        scale = rng.choice((1, 10000, 50000))
        intervals = [tuple(scale * value for value in sorted((rng.randint(-20, 20), rng.randint(-20, 20)))) for _ in range(rng.randrange(5))]
        stages = [[(*[scale * value for value in sorted((rng.randint(-45, 45), rng.randint(-45, 45)))], scale * rng.randint(-10, 10)) for _ in range(rng.randrange(4))] for _ in range(1 if regression else rng.randint(2, 3))]
        targets = [tuple(scale * value for value in sorted((rng.randint(-60, 60), rng.randint(-60, 60)))) for _ in range(rng.randrange(6))]
        return interval_input(intervals, stages, targets)
    if family == "reservation-engine":
        assets, reservations = rng.randint(1, 3), rng.randint(1, 8)
        stock = [rng.randint(0, 15) for _ in range(assets)]
        operations, now = [], 0
        for index in range(rng.randint(12, 60)):
            now += rng.randrange(3)
            kind = rng.randrange(5)
            operation = [kind, now, index if regression else rng.randrange(128), rng.randrange(reservations), 0 if regression else rng.randrange(4), 240 if regression else now + rng.randint(1, 35)]
            operation += [rng.randint(0, 8) for _ in range(assets)]
            operations.append(operation)
        return reservation_input(assets, reservations, stock, operations)
    if family == "inherited-policy":
        roles, count = rng.randint(1, 6), rng.randint(1, 12)
        edges = [] if regression else [(rng.randrange(roles), rng.randrange(roles)) for _ in range(rng.randrange(13))]
        rules = [(rng.randrange(roles), rng.randrange(2), rng.randrange(4), [rng.randrange(5 if regression else 6) for _ in range(rng.randrange(6))]) for _ in range(count)]
        operations = []
        for index in range(rng.randint(15, 60)):
            kind = rng.choice([2, 3, 4, 4, 4] if regression else [0, 1, 2, 3, 4, 4, 4])
            operations.append((kind, rng.randrange(count) if kind in (2, 3) else rng.randrange(roles), rng.randrange(3) if kind == 4 else rng.randrange(roles) if kind in (0, 1) else 0, [rng.randrange(4) for _ in range(rng.randrange(7))] if kind == 4 else []))
        return policy_input(roles, edges, rules, operations)
    if family == "causal-set":
        replicas = 1 if regression else rng.randint(2, 3)
        items = {dot: rng.randrange(6) for dot in itertools.product(range(3), range(1, 9))}
        operations, known = [], set()
        for index in range(rng.randint(20, 60)):
            kind = rng.choice([0, 0, 1, 2, 4] if regression else [0, 0, 1, 2, 3, 4])
            replica = rng.randrange(replicas)
            if kind == 0:
                dot = (rng.randrange(3), rng.randint(1, 8))
                known.add(dot)
                operation = (0, replica, *dot, items[dot])
            elif kind == 1:
                dots = rng.sample(sorted(known), rng.randrange(len(known) + 1)) if regression else [(rng.randrange(3), rng.randint(1, 8)) for _ in range(rng.randrange(8))]
                operation = (1, replica, len(dots), *[value for dot in dots for value in dot])
            elif kind == 2:
                operation = (2, replica, rng.randrange(6))
            elif kind == 3:
                operation = (3, replica, rng.randrange(replicas))
            else:
                operation = (4, replica)
            operations.append(operation)
        return causal_input(replicas, operations)
    if rng.random() < (0.65 if regression else 0.5):
        return positive_dependency_input(rng, regression)
    packages = rng.randint(2, 6)
    masks = [rng.randrange(2) if regression else rng.randrange(8) for _ in range(packages)]
    roots = [(rng.randrange(packages), 1 if regression else rng.randint(1, 3), 3) for _ in range(rng.randrange(9))]
    rules = []
    for _ in range(rng.randrange(31)):
        low = 1 if regression else rng.randint(1, 3)
        high = 1 if regression else rng.randint(low, 3)
        rules.append((rng.randrange(packages), 1 if regression else rng.randint(1, 3), rng.randrange(2), rng.randrange(packages), low, high))
    return dependency_input(masks, roots, rules)


def cases_for(family):
    rng = random.Random(SEED + sum(map(ord, family)))
    seen = set(PUBLIC[family])
    rows = []
    for kind, count in (("regression", 20), ("feature", 80)):
        candidates = [] if kind == "regression" else targeted_features(family)
        while len(candidates) < count:
            candidate = random_input(family, rng, kind == "regression")
            if candidate not in seen and candidate not in candidates:
                candidates.append(candidate)
        for index, line in enumerate(candidates):
            assert line not in seen
            seen.add(line)
            rows.append({"id": f"{kind}-{index:03}", "kind": kind, "requirement": family + "/" + ("prior-behavior" if kind == "regression" else "state-boundary-and-composition"), "stdin": line, "stdout": ORACLES[family](line)})
    return rows


def mutation_records(family, source):
    import re
    if family == "interval-pipeline":
        entries = [("first-stage-only", "for stage_index in range(stage_count):\n        next_count", "for stage_index in range(min(stage_count, 1)):\n        next_count"), ("forget-composed-offset", "old_shift + rule_shift[slot]", "rule_shift[slot]"), ("image-instead-of-source-preimage", "range_low[slot] = original_low", "range_low[slot] = original_low + shift")]
    elif family == "reservation-engine":
        entries = [("expiry-boundary", "expiries[reservation_index] <= now", "expiries[reservation_index] < now"), ("duplicate-command-reapplied", "if not seen_commands[command_id]:", "if 1:"), ("fifo-instead-of-priority", "priorities[candidate] < priorities[selected] or (priorities[candidate] == priorities[selected] and submitted[candidate] < submitted[selected])", "submitted[candidate] < submitted[selected]")]
    elif family == "inherited-policy":
        entries = [("ignore-inheritance", "if reachable[role_index] and parents[role_index * 6 + parent_index]:", "if 0:"), ("no-recursive-glob", "if symbol == 5:", "if symbol == 9:"), ("allow-overrides-deny", "1 if allow and not deny else 0", "1 if allow else 0")]
    elif family == "causal-set":
        entries = [("discard-unseen-tombstones", "tombstones[replica * 24 + dot] = 1", "tombstones[replica * 24 + dot] = 1 if additions[replica * 24 + dot] else 0"), ("merge-additions-only", "if tombstones[source_replica * 24 + dot_index]:", "if 0:"), ("remove-unrelated-items", "if additions[replica * 24 + dot_index] == item + 1:", "if additions[replica * 24 + dot_index]:")]
    else:
        cycle = re.search(r"if selected < 0:\n\s+valid = 0", source).group()
        entries = [("ignore-exclusions", "rule_kind[rule_index] == 1 and inside", "rule_kind[rule_index] == 9 and inside"), ("skip-absent-alternative", "next_version = assignment[depth] + 1", "next_version = assignment[depth] + 2"), ("accept-cyclic-assignment", cycle, cycle.replace("valid = 0", "valid = 1"))]
    records = []
    for identity, old, new in entries:
        assert source.count(old) == 1, (family, identity, source.count(old))
        records.append({"id": identity, "old": old, "new": new})
    return records


def authored_files():
    spec = importlib.util.spec_from_file_location("legacy_fixture_lexing", PROJECT / "tasks/author_expansion.py")
    legacy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(legacy)
    files = {}
    extensions = {"python": "py", "javascript": "mjs", "rust": "rs", "c": "h"}
    for family in FAMILIES:
        rows = cases_for(family)
        examples = [{"id": f"public-{index}", "kind": "feature", "requirement": family + "/public-example", "stdin": line, "stdout": ORACLES[family](line)} for index, line in enumerate(PUBLIC[family])]
        files[ROOT / family / "task.json"] = json.dumps({"id": family, "title": CONTRACTS[family].splitlines()[0][2:], "cases": rows, "examples": examples}, indent=2) + "\n"
        public_text = "\nPublic examples (complete input => complete output):\n" + "\n".join(f"- `{example['stdin']}` => `{example['stdout']}`" for example in examples) + "\n"
        files[ROOT / family / "contract.md"] = CONTRACTS[family] + public_text
        binding_names = sorted({node.id for node in ast.walk(ast.parse(textwrap.dedent(REFERENCES[family]))) if isinstance(node, ast.Name)} - {"min", "max", "range", "len"})
        binding_names = sorted(set(binding_names) | {node.id for node in ast.walk(ast.parse(textwrap.dedent(starter_body(family)))) if isinstance(node, ast.Name)} - {"min", "max", "range", "len"})
        legacy.NAME_MAP = {name: f"v{index}" for index, name in enumerate(binding_names)}
        if "package" in legacy.NAME_MAP:
            legacy.NAME_MAP["package_id"] = legacy.NAME_MAP["package"]
        for language, extension in extensions.items():
            reference = NativeRenderer(REFERENCES[family], language).source()
            starter = NativeRenderer(starter_body(family), language).source()
            assert reference != starter
            template = PROJECT / "tasks/ledger/variants" / language / "descriptive"
            manifest = json.loads((template / "variant.json").read_text())
            runner_name = "runner." + ("c" if language == "c" else extension)
            runner = (template / "starter" / runner_name).read_text()
            if language == "c":
                runner = runner.replace('printf("%lld\\n", solve(line))', 'printf("%s\\n", solve(line))')
            for naming in ("descriptive", "short"):
                directory = ROOT / family / "variants" / language / naming
                current = {**manifest, "task": family, "naming": naming}
                files[directory / "variant.json"] = json.dumps(current, indent=2) + "\n"
                files[directory / "starter" / runner_name] = runner
                files[directory / "starter" / current["source"]] = legacy.shorten(starter, language) if naming == "short" else starter
                files[directory / "reference" / current["source"]] = legacy.shorten(reference, language) if naming == "short" else reference
            if language == "python":
                files[ROOT / family / "mutations.json"] = json.dumps(mutation_records(family, reference), indent=2) + "\n"
    return files


def main():
    files = authored_files()
    if "--check" in sys.argv:
        different = [str(path.relative_to(ROOT)) for path, content in files.items() if not path.is_file() or path.read_text() != content]
        if different:
            raise SystemExit("Group B fixture drift: " + ", ".join(different))
        print(f"Verified {len(files)} Group B fixture files; 500 independent hidden expectations and 15 public examples.")
    else:
        for path, content in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        print(f"Wrote {len(files)} Group B fixture files.")


if __name__ == "__main__":
    main()
