"""Evaluator-only deterministic challenge authoring; never exposed to implementers.

Synthetic service contracts, retained inputs, independent expected-result oracles,
native source emission, and known-wrong mutation witnesses. Native specimens are
executed only by the Docker validation tests. Run with --check to verify bytes.
"""
from __future__ import annotations

import ast
import itertools
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LEGACY = ROOT.parents[1] / "tasks"
SEED = 20261101
FAMILIES = ("transactional-kv", "resource-scheduler", "temporal-join",
            "expression-language", "optimal-allocation")
LANGUAGES = {"python": "py", "javascript": "mjs", "rust": "rs", "c": "h"}


class NativeEmitter:
    """Emit a small, integer-only imperative subset as native, inspectable source.

    This is authoring machinery, never a specimen dependency or runtime interpreter.
    The emitted implementation uses the same algorithm in every language; retained
    oracles below use different state representations or search algorithms.
    """

    def __init__(self, source, language, expression=False):
        self.tree = ast.parse(source)
        self.language = language
        self.expression = expression
        self.arrays = {}
        self.scalars = set()
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
                name = node.targets[0].id
                if isinstance(node.value, ast.BinOp) and isinstance(node.value.left, ast.List):
                    self.arrays[name] = ast.literal_eval(node.value.right)
                else:
                    self.scalars.add(name)
            if isinstance(node, ast.For):
                self.scalars.add(node.target.id)

    def value(self, node):
        language = self.language
        if isinstance(node, ast.Constant):
            return json.dumps(node.value)
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Subscript):
            index = self.value(node.slice)
            if language == "rust":
                index = f"({index}) as usize"
            return f"{self.value(node.value)}[{index}]"
        if isinstance(node, ast.UnaryOp):
            operation = {ast.USub: "-", ast.UAdd: "+", ast.Not: "!", ast.Invert: "~"}[type(node.op)]
            return f"({operation}{self.value(node.operand)})"
        if isinstance(node, ast.BinOp):
            operation = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/",
                         ast.FloorDiv: "/", ast.Mod: "%", ast.BitAnd: "&", ast.BitOr: "|",
                         ast.LShift: "<<", ast.RShift: ">>"}[type(node.op)]
            left, right = self.value(node.left), self.value(node.right)
            if isinstance(node.op, ast.FloorDiv) and language == "javascript":
                return f"Math.trunc({left} / {right})"
            return f"({left} {operation} {right})"
        if isinstance(node, ast.BoolOp):
            operation = " && " if isinstance(node.op, ast.And) else " || "
            return "(" + operation.join(self.value(value) for value in node.values) + ")"
        if isinstance(node, ast.Compare):
            operation = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=",
                         ast.Gt: ">", ast.GtE: ">="}[type(node.ops[0])]
            assert len(node.ops) == 1
            return f"({self.value(node.left)} {operation} {self.value(node.comparators[0])})"
        if isinstance(node, ast.Call):
            name = node.func.id
            arguments = [self.value(argument) for argument in node.args]
            if name == "len":
                return {"rust": "tokens.len() as i64", "c": "token_count",
                        "javascript": "tokens.length"}[language]
            if name in ("min", "max"):
                if language == "rust":
                    return f"({arguments[0]}).{name}({arguments[1]})"
                if language == "javascript":
                    return f"Math.{name}({', '.join(arguments)})"
                return f"number_{name}({', '.join(arguments)})"
            if name == "quotient" and language == "javascript":
                return f"Math.trunc({arguments[0]} / {arguments[1]})"
            if name == "quotient":
                return f"({arguments[0]} / {arguments[1]})"
            raise ValueError(ast.dump(node))
        raise ValueError(ast.dump(node))

    def block(self, statements, indent=1):
        result = []
        prefix = "    " * indent
        for node in statements:
            if isinstance(node, ast.Assign):
                name = node.targets[0]
                if isinstance(name, ast.Name) and name.id in self.arrays:
                    continue
                result.append(prefix + self.value(name) + " = " + self.value(node.value) + ";")
            elif isinstance(node, ast.AugAssign):
                operation = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.BitOr: "|"}[type(node.op)]
                result.append(prefix + self.value(node.target) + f" {operation}= " + self.value(node.value) + ";")
            elif isinstance(node, (ast.If, ast.While, ast.For)):
                if isinstance(node, ast.If):
                    opening = "if " + self.value(node.test)
                elif isinstance(node, ast.While):
                    opening = "while " + self.value(node.test)
                else:
                    args = node.iter.args
                    start, end = ("0", self.value(args[0])) if len(args) == 1 else map(self.value, args)
                    name = node.target.id
                    if self.language == "rust":
                        opening = f"for {name} in {start}..{end}"
                    else:
                        opening = f"for ({name} = {start}; {name} < {end}; {name}++)"
                result.append(prefix + opening + " {")
                result.extend(self.block(node.body, indent + 1))
                result.append(prefix + "}")
                if node.orelse:
                    result.append(prefix + "else {")
                    result.extend(self.block(node.orelse, indent + 1))
                    result.append(prefix + "}")
            elif isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
                call = node.value
                argument = self.value(call.args[0])
                if self.language == "c":
                    function = "emit_text" if call.func.id == "emit" else "emit_number"
                    result.append(prefix + f"{function}({argument});")
                elif self.language == "rust":
                    result.append(prefix + f"output.push(({argument}).to_string());")
                else:
                    result.append(prefix + f"output.push(String({argument}));")
            elif isinstance(node, ast.Return):
                result.append(prefix + {"c": "return output;", "rust": 'return output.join(" ");',
                                        "javascript": 'return output.join(" ");'}[self.language])
            elif isinstance(node, ast.Break):
                result.append(prefix + "break;")
            elif isinstance(node, ast.Continue):
                result.append(prefix + "continue;")
            else:
                raise ValueError(ast.dump(node))
        return result

    def emit(self):
        if self.language == "python":
            source = ast.unparse(self.tree)
            source = source.replace("emit_number(", "emit(")
            source = re.sub(r"\breturn(?=\n|$)", 'return " ".join(output)', source)
            prelude = 'def solve(line):\n    output = []\n    def emit(value):\n        output.append(str(value))\n'
            prelude += python_tokens(self.expression)
            prelude += "    def quotient(left, right):\n        return int(left / right)\n"
            return prelude + "\n".join("    " + line for line in source.splitlines()) + '\n    return " ".join(output)\n'
        language = self.language
        if language == "javascript":
            lines = ["export function solve(line) {", "    const output = [];"]
            lines.extend(javascript_tokens(self.expression))
            lines.extend(f"    let {name} = 0;" for name in sorted(self.scalars))
            lines.extend(f"    const {name} = Array({size}).fill(0);" for name, size in self.arrays.items())
            ending = '    return output.join(" ");'
        elif language == "rust":
            lines = ["pub fn solve(line: &str) -> String {", "    let mut output: Vec<String> = Vec::new();"]
            lines.extend(rust_tokens(self.expression))
            lines.extend(f"    let mut {name}: i64 = 0;" for name in sorted(self.scalars))
            lines.extend(f"    let mut {name}: Vec<i64> = vec![0; {size}];" for name, size in self.arrays.items())
            ending = '    output.join(" ")'
        else:
            lines = [C_PRELUDE, "static char *solve(const char *line) {", '    output[0] = 0;']
            lines.extend(c_tokens(self.expression))
            lines.extend(f"    long long {name} = 0;" for name in sorted(self.scalars))
            lines.extend(f"    long long {name}[{size}] = {{0}};" for name, size in self.arrays.items())
            ending = "    return output;"
        lines.extend(self.block(self.tree.body))
        lines.extend([ending, "}", ""])
        return "\n".join(lines)


SYMBOLS = {"+": 1, "-": 2, "*": 3, "/": 4, "%": 5, "<": 6, "<=": 7,
           ">": 8, ">=": 9, "==": 10, "!=": 11, "&&": 12, "||": 13,
           "!": 14, "(": 15, ")": 16, "x": 1001, "y": 1002, "z": 1003}


def python_tokens(expression):
    if not expression:
        return "    tokens = list(map(int, line.split()))\n"
    return ("    parts = line.split()\n    tokens = list(map(int, parts[:3]))\n"
            f"    symbols = {SYMBOLS!r}\n"
            "    tokens += [10000 + int(part) if part.isascii() and part.isdecimal() else symbols.get(part, 999) for part in parts[3:]]\n")


def javascript_tokens(expression):
    if not expression:
        return ['    const tokens = line.trim().split(/\\s+/).map(Number);']
    return [f"    const symbols = {json.dumps(SYMBOLS)};",
            '    const tokens = line.trim().split(/\\s+/).map((part, index) => index < 3 ? Number(part) : /^\\d+$/.test(part) ? 10000 + Number(part) : (symbols[part] ?? 999));']


def rust_tokens(expression):
    if not expression:
        return ['    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();']
    matches = " ".join(f'{json.dumps(symbol)} => {code},' for symbol, code in SYMBOLS.items())
    return ['    let tokens: Vec<i64> = line.split_whitespace().enumerate().map(|(index, part)| {',
            '        if index < 3 { return part.parse::<i64>().unwrap(); }',
            '        if part.bytes().all(|byte| byte.is_ascii_digit()) { return 10000 + part.parse::<i64>().unwrap(); }',
            f'        match part {{ {matches} _ => 999 }}', '    }).collect();']


def c_tokens(expression):
    lines = ['    long long tokens[4096] = {0};', '    long long token_count = 0;',
             '    char input[16384];', '    strcpy(input, line);',
             '    char *part = strtok(input, " \\t\\r\\n");', '    while (part != NULL) {']
    if expression:
        lines.extend(['        long long code = 999;', '        if (token_count < 3) code = strtoll(part, NULL, 10);',
                      '        else if (strspn(part, "0123456789") == strlen(part)) code = 10000 + strtoll(part, NULL, 10);'])
        lines.extend(f'        else if (strcmp(part, {json.dumps(symbol)}) == 0) code = {code};' for symbol, code in SYMBOLS.items())
        lines.append('        tokens[token_count++] = code;')
    else:
        lines.append('        tokens[token_count++] = strtoll(part, NULL, 10);')
    lines.extend(['        part = strtok(NULL, " \\t\\r\\n");', '    }'])
    return lines


C_PRELUDE = '''#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char output[131072];
static void emit_text(const char *text) {
    if (output[0] != 0) strcat(output, " ");
    strcat(output, text);
}
static void emit_number(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    emit_text(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }
'''


def shorten(source, program):
    names = {node.id for node in ast.walk(ast.parse(program)) if isinstance(node, ast.Name)}
    names -= {"range", "len", "min", "max", "quotient", "emit", "emit_number"}
    names |= {"tokens", "output", "emit_text", "emit_number"}
    mapping = {name: f"v{index}" for index, name in enumerate(sorted(names))}
    pattern = r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|\b[A-Za-z_][A-Za-z_0-9]*\b'
    return re.sub(pattern, lambda match: mapping.get(match.group(), match.group()), source)


PROGRAMS = {}
BASELINES = {}
CONTRACTS = {}
ORACLES = {}
CASES = {}
MUTATIONS = {}


PROGRAMS["transactional-kv"] = '''
key_count = tokens[0]
operation_count = tokens[1]
committed = [0] * 8
versions = [0] * 8
base_versions = [0] * 8
views = [0] * 32
reads = [0] * 32
writes = [0] * 32
saved_values = [0] * 128
saved_reads = [0] * 128
saved_writes = [0] * 128
save_orders = [0] * 16
save_clocks = [0] * 4
for key in range(key_count):
    committed[key] = tokens[2 + key]
depth = 0
cursor = 2 + key_count
for operation_index in range(operation_count):
    kind = tokens[cursor]
    argument = tokens[cursor + 1]
    value = tokens[cursor + 2]
    cursor += 3
    frame = depth - 1
    if kind == 0:
        emit("G")
        if depth == 0:
            emit_number(committed[argument])
        else:
            reads[frame * 8 + argument] = 1
            emit_number(views[frame * 8 + argument])
    elif kind == 1:
        if depth == 0:
            committed[argument] = value
            versions[argument] += 1
        else:
            views[frame * 8 + argument] = value
            writes[frame * 8 + argument] = 1
        emit("W")
    elif kind == 2:
        if depth == 4:
            emit("LIMIT")
        else:
            for key in range(key_count):
                destination = depth * 8 + key
                if depth == 0:
                    views[destination] = committed[key]
                    base_versions[key] = versions[key]
                else:
                    views[destination] = views[frame * 8 + key]
                reads[destination] = 0
                writes[destination] = 0
            for name in range(4):
                save_orders[depth * 4 + name] = 0
            save_clocks[depth] = 0
            depth += 1
            emit("B")
    elif kind == 3:
        if depth == 0:
            emit("NONE")
        elif depth > 1:
            for key in range(key_count):
                child = frame * 8 + key
                parent = (frame - 1) * 8 + key
                views[parent] = views[child]
                reads[parent] = max(reads[parent], reads[child])
                writes[parent] = max(writes[parent], writes[child])
            depth -= 1
            emit("C")
        else:
            conflict = 0
            for key in range(key_count):
                if reads[key] + writes[key] > 0 and versions[key] != base_versions[key]:
                    conflict = 1
            if conflict == 1:
                emit("CONFLICT")
            else:
                for key in range(key_count):
                    if writes[key] == 1:
                        committed[key] = views[key]
                        versions[key] += 1
                emit("C")
            depth = 0
    elif kind == 4:
        if depth == 0:
            emit("NONE")
        else:
            depth -= 1
            emit("R")
    elif kind == 5:
        if depth == 0:
            emit("NONE")
        else:
            slot = frame * 4 + argument
            save_clocks[frame] += 1
            save_orders[slot] = save_clocks[frame]
            for key in range(key_count):
                destination = slot * 8 + key
                source = frame * 8 + key
                saved_values[destination] = views[source]
                saved_reads[destination] = reads[source]
                saved_writes[destination] = writes[source]
            emit("S")
    elif kind == 6:
        if depth == 0:
            emit("NONE")
        else:
            slot = frame * 4 + argument
            if save_orders[slot] == 0:
                emit("MISS")
            else:
                order = save_orders[slot]
                for key in range(key_count):
                    destination = frame * 8 + key
                    source = slot * 8 + key
                    views[destination] = saved_values[source]
                    reads[destination] = saved_reads[source]
                    writes[destination] = saved_writes[source]
                for name in range(4):
                    if save_orders[frame * 4 + name] > order:
                        save_orders[frame * 4 + name] = 0
                emit("R")
    elif kind == 7:
        committed[argument] = value
        versions[argument] += 1
        emit("W")
emit("|")
for key in range(key_count):
    emit_number(committed[key])
'''

BASELINES["transactional-kv"] = '''
key_count = tokens[0]
operation_count = tokens[1]
committed = [0] * 8
snapshot = [0] * 8
for key in range(key_count):
    committed[key] = tokens[2 + key]
active = 0
cursor = 2 + key_count
for operation_index in range(operation_count):
    kind = tokens[cursor]
    argument = tokens[cursor + 1]
    value = tokens[cursor + 2]
    cursor += 3
    if kind == 0:
        emit("G")
        if active == 1:
            emit_number(snapshot[argument])
        else:
            emit_number(committed[argument])
    elif kind == 1:
        if active == 1:
            snapshot[argument] = value
        else:
            committed[argument] = value
        emit("W")
    elif kind == 2:
        if active == 1:
            emit("BUSY")
        else:
            for key in range(key_count):
                snapshot[key] = committed[key]
            active = 1
            emit("B")
    elif kind == 3:
        if active == 0:
            emit("NONE")
        else:
            for key in range(key_count):
                committed[key] = snapshot[key]
            active = 0
            emit("C")
    elif kind == 4:
        if active == 0:
            emit("NONE")
        else:
            active = 0
            emit("R")
    elif kind == 7:
        committed[argument] = value
        emit("W")
    else:
        emit("NONE")
emit("|")
for key in range(key_count):
    emit_number(committed[key])
'''


def transactional_oracle(line, mutation=None):
    values = list(map(int, line.split()))
    keys, count = values[:2]
    committed = dict(enumerate(values[2:2 + keys]))
    version = dict.fromkeys(committed, 0)
    stack, receipts, base = [], [], {}
    for offset in range(2 + keys, 2 + keys + count * 3, 3):
        kind, argument, value = values[offset:offset + 3]
        if kind == 0:
            if stack:
                stack[-1]["reads"].add(argument)
            receipts.extend(["G", str((stack[-1]["view"] if stack else committed)[argument])])
        elif kind in (1, 7):
            if kind == 1 and stack:
                stack[-1]["view"][argument] = value
                stack[-1]["writes"].add(argument)
            else:
                committed[argument] = value
                version[argument] += 1
            receipts.append("W")
        elif kind == 2:
            if len(stack) == 4:
                receipts.append("LIMIT")
                continue
            if not stack:
                base = version.copy()
            stack.append({"view": (stack[-1]["view"] if stack else committed).copy(),
                          "reads": set(), "writes": set(), "saves": {}, "clock": 0})
            receipts.append("B")
        elif kind == 3:
            if not stack:
                receipts.append("NONE")
                continue
            child = stack.pop()
            if stack:
                stack[-1]["view"] = child["view"]
                stack[-1]["reads"] |= child["reads"]
                stack[-1]["writes"] |= child["writes"]
                receipts.append("C")
            else:
                checked = child["writes"] if mutation == "ignore-read-conflict" else child["reads"] | child["writes"]
                if any(version[key] != base[key] for key in checked):
                    receipts.append("CONFLICT")
                else:
                    for key in child["writes"]:
                        committed[key] = child["view"][key]
                        version[key] += 1
                    receipts.append("C")
        elif kind == 4:
            receipts.append("R" if stack else "NONE")
            if stack:
                stack.pop()
        elif kind == 5:
            if not stack:
                receipts.append("NONE")
                continue
            frame = stack[-1]
            frame["clock"] += 1
            frame["saves"][argument] = (frame["clock"], frame["view"].copy(),
                                        frame["reads"].copy(), frame["writes"].copy())
            receipts.append("S")
        elif kind == 6:
            if not stack:
                receipts.append("NONE")
                continue
            frame = stack[-1]
            if argument not in frame["saves"]:
                receipts.append("MISS")
                continue
            order, view, read, write = frame["saves"][argument]
            frame["view"], frame["reads"], frame["writes"] = view.copy(), read.copy(), write.copy()
            if mutation != "retain-later-savepoints":
                frame["saves"] = {name: saved for name, saved in frame["saves"].items() if saved[0] <= order}
            receipts.append("R")
    return " ".join(receipts + ["|"] + [str(committed[key]) for key in range(keys)])


ORACLES["transactional-kv"] = transactional_oracle
MUTATIONS["transactional-kv"] = ("ignore-read-conflict", "retain-later-savepoints")
CONTRACTS["transactional-kv"] = '''# Snapshot transaction store

Extend a single-level key/value transaction store with nested transactions,
savepoints and optimistic conflict detection. All state resets for each line.
Input: `key_count operation_count`, initial values in key order, then command
triples `kind argument value`. Keys are 0..key_count-1; unused fields are ignored.
Commands: 0 GET key; 1 SET key value; 2 BEGIN; 3 COMMIT; 4 ROLLBACK;
5 SAVE name; 6 RESTORE name; 7 EXTERNAL_SET key value. Save names are 0..3.

GET returns `G value`. SET changes the innermost transaction view, or committed
state outside a transaction, and returns `W`. EXTERNAL_SET always changes committed
state and returns `W`, even during a transaction. Every committed write increments
that key's version, even when the value is unchanged. BEGIN copies the current
view and returns `B`; at depth four it returns `LIMIT` without changing anything.
Transactions retain their snapshot despite external writes.

An inner COMMIT merges its entire view and union of read/write sets into its
parent, returning `C`. Its savepoints do not merge. Outermost COMMIT checks every
key read or written since outer BEGIN against that BEGIN's committed versions.
Any changed version returns `CONFLICT` and discards the transaction; otherwise
apply only its written keys atomically and return `C`. Unrelated external writes
must survive. An outer transaction with no reads/writes never conflicts.
ROLLBACK discards only the current level and returns `R`. COMMIT/ROLLBACK without
a transaction return `NONE`. GET records a read; SET records a write.

SAVE replaces a named savepoint in the current level with its view and read/write
sets, returning `S`. RESTORE restores all three, returns `R`, and invalidates every
savepoint created/replaced later than the restored one; the named savepoint remains
usable. Restored-away reads/writes cannot cause conflicts. Missing names return
`MISS`; SAVE/RESTORE without a transaction return `NONE`. Parent savepoints survive
child commit/rollback. Open transactions at end are discarded, never auto-committed.

Output every receipt in command order, then `|` and all committed values in key
order, single-space separated. Bounds: 1..6 keys, 0..80 commands, values -50..50.
Inputs are valid and complete. Preserve ordinary single-level transactions.
'''


PROGRAMS["resource-scheduler"] = '''
job_count = tokens[0]
capacity_first = tokens[1]
capacity_second = tokens[2]
attempt_limit = tokens[3]
edge_count = tokens[4]
durations = [0] * 8
first_demand = [0] * 8
second_demand = [0] * 8
failures = [0] * 8
dependencies = [0] * 64
states = [0] * 8
attempts = [0] * 8
finishes = [0] * 8
log_jobs = [0] * 24
log_starts = [0] * 24
log_ends = [0] * 24
log_results = [0] * 24
cursor = 5
for job in range(job_count):
    durations[job] = tokens[cursor]
    first_demand[job] = tokens[cursor + 1]
    second_demand[job] = tokens[cursor + 2]
    failures[job] = tokens[cursor + 3]
    cursor += 4
for edge in range(edge_count):
    before = tokens[cursor]
    after = tokens[cursor + 1]
    dependencies[before * 8 + after] = 1
    cursor += 2
remaining = job_count
time = 0
used_first = 0
used_second = 0
log_count = 0
while remaining > 0:
    for job in range(job_count):
        if states[job] == 1 and finishes[job] == time:
            used_first -= first_demand[job]
            used_second -= second_demand[job]
            if attempts[job] <= failures[job]:
                if attempts[job] < attempt_limit:
                    states[job] = 0
                else:
                    states[job] = 3
                    remaining -= 1
            else:
                states[job] = 2
                remaining -= 1
    for propagation in range(job_count):
        for job in range(job_count):
            if states[job] == 0:
                blocked = 0
                for predecessor in range(job_count):
                    if dependencies[predecessor * 8 + job] == 1:
                        if states[predecessor] == 3 or states[predecessor] == 4:
                            blocked = 1
                if blocked == 1:
                    states[job] = 4
                    remaining -= 1
    for job in range(job_count):
        if states[job] == 0:
            ready = 1
            for predecessor in range(job_count):
                if dependencies[predecessor * 8 + job] == 1 and states[predecessor] != 2:
                    ready = 0
            if ready == 1 and used_first + first_demand[job] <= capacity_first and used_second + second_demand[job] <= capacity_second:
                states[job] = 1
                attempts[job] += 1
                finishes[job] = time + durations[job]
                used_first += first_demand[job]
                used_second += second_demand[job]
                log_jobs[log_count] = job
                log_starts[log_count] = time
                log_ends[log_count] = finishes[job]
                if attempts[job] <= failures[job]:
                    log_results[log_count] = 0
                else:
                    log_results[log_count] = 1
                log_count += 1
    if remaining == 0:
        break
    next_time = 10000
    for job in range(job_count):
        if states[job] == 1:
            next_time = min(next_time, finishes[job])
    time = next_time
emit("L")
emit_number(log_count)
for entry in range(log_count):
    emit_number(log_jobs[entry])
    emit_number(log_starts[entry])
    emit_number(log_ends[entry])
    if log_results[entry] == 1:
        emit("S")
    else:
        emit("F")
emit("|")
emit_number(time)
emit("|")
for job in range(job_count):
    if states[job] == 2:
        emit("S")
    elif states[job] == 3:
        emit("F")
    else:
        emit("B")
    emit_number(attempts[job])
'''

BASELINES["resource-scheduler"] = '''
job_count = tokens[0]
edge_count = tokens[4]
durations = [0] * 8
failures = [0] * 8
dependencies = [0] * 64
states = [0] * 8
log_jobs = [0] * 8
log_starts = [0] * 8
log_ends = [0] * 8
cursor = 5
for job in range(job_count):
    durations[job] = tokens[cursor]
    failures[job] = tokens[cursor + 3]
    cursor += 4
for edge in range(edge_count):
    dependencies[tokens[cursor] * 8 + tokens[cursor + 1]] = 1
    cursor += 2
time = 0
log_count = 0
for step in range(job_count):
    for propagation in range(job_count):
        for job in range(job_count):
            if states[job] == 0:
                for predecessor in range(job_count):
                    if dependencies[predecessor * 8 + job] == 1 and states[predecessor] >= 3:
                        states[job] = 4
    selected = -1
    for job in range(job_count):
        if states[job] == 0:
            ready = 1
            for predecessor in range(job_count):
                if dependencies[predecessor * 8 + job] == 1 and states[predecessor] != 2:
                    ready = 0
            if ready == 1 and selected == -1:
                selected = job
    if selected == -1:
        break
    log_jobs[log_count] = selected
    log_starts[log_count] = time
    time += durations[selected]
    log_ends[log_count] = time
    log_count += 1
    if failures[selected] > 0:
        states[selected] = 3
    else:
        states[selected] = 2
emit("L")
emit_number(log_count)
for entry in range(log_count):
    job = log_jobs[entry]
    emit_number(job)
    emit_number(log_starts[entry])
    emit_number(log_ends[entry])
    if states[job] == 2:
        emit("S")
    else:
        emit("F")
emit("|")
emit_number(time)
emit("|")
for job in range(job_count):
    if states[job] == 2:
        emit("S")
        emit_number(1)
    elif states[job] == 3:
        emit("F")
        emit_number(1)
    else:
        emit("B")
        emit_number(0)
'''


def scheduler_oracle(line, mutation=None):
    values = list(map(int, line.split()))
    count, cap_a, cap_b, limit, edge_count = values[:5]
    jobs = [values[5 + index * 4:9 + index * 4] for index in range(count)]
    predecessors = {job: set() for job in range(count)}
    for offset in range(5 + count * 4, len(values), 2):
        predecessors[values[offset + 1]].add(values[offset])
    assert sum(map(len, predecessors.values())) <= edge_count
    states, attempts, running, log = ["P"] * count, [0] * count, {}, []
    # Tick simulation and feasible-subset admission intentionally differ from
    # the native event-jump scheduler with mutable resource counters.
    for time in range(121):
        for job in sorted(list(running)):
            if running[job] != time:
                continue
            del running[job]
            if attempts[job] > jobs[job][3]:
                states[job] = "S"
            else:
                states[job] = "P" if attempts[job] < limit else "F"
        while any(states[job] == "P" and any(states[parent] in ("F", "B") for parent in predecessors[job]) for job in range(count)):
            for job in range(count):
                if states[job] == "P" and any(states[parent] in ("F", "B") for parent in predecessors[job]):
                    states[job] = "B"
        eligible = [job for job in range(count) if states[job] == "P" and all(states[parent] == "S" for parent in predecessors[job])]
        free_a = cap_a - sum(jobs[job][1] for job in running)
        free_b = cap_b - sum(jobs[job][2] for job in running)
        choices = itertools.product((1, 0), repeat=len(eligible))
        selected = ()
        for bits in choices:
            subset = [job for bit, job in zip(bits, eligible) if bit]
            if (sum(jobs[job][1] for job in subset) <= free_a and
                    (mutation == "ignore-second-resource" or sum(jobs[job][2] for job in subset) <= free_b)):
                selected = subset
                break
        if mutation == "reverse-ties":
            selected = []
            for job in reversed(eligible):
                if jobs[job][1] <= free_a and jobs[job][2] <= free_b:
                    selected.append(job)
                    free_a -= jobs[job][1]
                    free_b -= jobs[job][2]
        for job in selected:
            states[job] = "R"
            attempts[job] += 1
            running[job] = time + jobs[job][0]
            log.append((job, time, running[job], "S" if attempts[job] > jobs[job][3] else "F"))
        if all(state in ("S", "F", "B") for state in states):
            return " ".join(["L", str(len(log)), *[str(part) for entry in log for part in entry],
                             "|", str(time), "|", *[part for job in range(count) for part in (states[job], str(attempts[job]))]])
    raise AssertionError("scheduler bound exceeded")


ORACLES["resource-scheduler"] = scheduler_oracle
MUTATIONS["resource-scheduler"] = ("ignore-second-resource", "reverse-ties")
CONTRACTS["resource-scheduler"] = '''# Resource constrained build scheduler

Extend a sequential single-attempt DAG scheduler to concurrent scheduling with
two renewable resources, retry limits, and failure propagation. Each line resets.
Input: `job_count capacity_A capacity_B max_attempts edge_count`, then each job's
`duration demand_A demand_B failures_before_success`, then `before after` edges.
Job IDs are input positions. Duplicate edges impose one dependency. Inputs form
a DAG. A job may start only after all predecessors have succeeded.

At time zero and after each completion time, first finish *all* due attempts in
ascending job ID and release their resources. Attempt k fails iff
k <= failures_before_success. A failed attempt returns to pending if
k < max_attempts, otherwise its job becomes terminal failed. Successful jobs are
terminal. Mark every pending descendant of failed/blocked jobs terminal blocked
before admitting new work. Blocked jobs run no further attempts.

Then scan pending jobs once in ascending ID. Start each eligible job whose two
demands both fit currently free capacities, reserving its resources immediately.
Skip a job that does not fit and continue scanning; admission is greedy, not a
makespan optimization. An exhausted failure blocks dependents, but an ordinary
retry does not. A retry competes by its job ID with other ready jobs. Attempts run
for exactly duration time units without preemption. Simultaneous completions all
precede admission, so resources released at t are reusable at t. Demand zero is
allowed; duration is positive. Finish when every job is succeeded, failed, or blocked.

Output `L attempt_count`, then one `job start end outcome` quadruple per attempt
in *start order*, outcome `S` or `F`; then `| makespan |`, then `state attempts`
for every job in ID order, state `S`, `F`, or `B`. Separate every token by one space.
An empty DAG returns `L 0 | 0 |`. Bounds: 0..8 jobs, capacities 1..4,
each demand 0..capacity, duration 1..5, failures 0..2, max_attempts 1..3,
0..64 edges. Every job demands a positive amount of at least one resource.
Preserve sequential successful schedules when each job consumes a full resource.
'''


PROGRAMS["temporal-join"] = '''
width = tokens[0]
lateness = tokens[1]
operation_count = tokens[2]
active = [0] * 32
event_keys = [0] * 32
event_times = [0] * 32
event_values = [0] * 32
watermarks = [0] * 2
watermarks[0] = -1000
watermarks[1] = -1000
query_count = 0
cursor = 3
for operation_index in range(operation_count):
    kind = tokens[cursor]
    side = tokens[cursor + 1]
    identity = tokens[cursor + 2]
    key = tokens[cursor + 3]
    timestamp = tokens[cursor + 4]
    value = tokens[cursor + 5]
    cursor += 6
    slot = side * 16 + identity
    if kind == 0:
        watermarks[side] = max(watermarks[side], timestamp)
        if timestamp >= watermarks[side] - lateness and active[slot] == 0:
            active[slot] = 1
            event_keys[slot] = key
            event_times[slot] = timestamp
            event_values[slot] = value
    elif kind == 1:
        active[slot] = 0
    else:
        query_count += 1
        pair_count = 0
        for left in range(16):
            if active[left] == 1 and timestamp - width < event_times[left] and event_times[left] <= timestamp:
                for right in range(16):
                    right_slot = 16 + right
                    if active[right_slot] == 1 and event_keys[left] == event_keys[right_slot]:
                        if timestamp - width < event_times[right_slot] and event_times[right_slot] <= timestamp:
                            pair_count += 1
        emit("Q")
        emit_number(pair_count)
        for left in range(16):
            if active[left] == 1 and timestamp - width < event_times[left] and event_times[left] <= timestamp:
                for right in range(16):
                    right_slot = 16 + right
                    if active[right_slot] == 1 and event_keys[left] == event_keys[right_slot]:
                        if timestamp - width < event_times[right_slot] and event_times[right_slot] <= timestamp:
                            emit_number(left)
                            emit_number(right)
                            emit_number(event_values[left] + event_values[right_slot])
if query_count == 0:
    emit("EMPTY")
'''

BASELINES["temporal-join"] = '''
operation_count = tokens[2]
active = [0] * 32
event_keys = [0] * 32
event_values = [0] * 32
query_count = 0
cursor = 3
for operation_index in range(operation_count):
    kind = tokens[cursor]
    side = tokens[cursor + 1]
    identity = tokens[cursor + 2]
    key = tokens[cursor + 3]
    value = tokens[cursor + 5]
    cursor += 6
    slot = side * 16 + identity
    if kind == 0 and active[slot] == 0:
        active[slot] = 1
        event_keys[slot] = key
        event_values[slot] = value
    elif kind == 2:
        query_count += 1
        pair_count = 0
        for left in range(16):
            for right in range(16):
                if active[left] == 1 and active[16 + right] == 1 and event_keys[left] == event_keys[16 + right]:
                    pair_count += 1
        emit("Q")
        emit_number(pair_count)
        for left in range(16):
            for right in range(16):
                if active[left] == 1 and active[16 + right] == 1 and event_keys[left] == event_keys[16 + right]:
                    emit_number(left)
                    emit_number(right)
                    emit_number(event_values[left] + event_values[16 + right])
if query_count == 0:
    emit("EMPTY")
'''


def temporal_oracle(line, mutation=None):
    values = list(map(int, line.split()))
    width, lateness, count = values[:3]
    events = [tuple(values[3 + index * 6:9 + index * 6]) for index in range(count)]
    receipts = []
    # Reconstruct active records from each prefix rather than maintaining the
    # native indexed state. Admission watermarks include rejected and duplicate puts.
    for query_index, (kind, _, _, _, timestamp, _) in enumerate(events):
        if kind != 2:
            continue
        watermarks = [-1000, -1000]
        history = []
        for position, (operation, side, identity, key, event_time, value) in enumerate(events[:query_index]):
            if operation == 0:
                watermarks[side] = max(watermarks[side], event_time)
                prior = next((record for record in reversed(history) if record[1:3] == (side, identity)), None)
                occupied = prior is not None and prior[0] == 0
                admitted = event_time >= watermarks[side] - lateness
                if mutation == "strict-lateness":
                    admitted = event_time > watermarks[side] - lateness
                if admitted and not occupied:
                    history.append((0, side, identity, key, event_time, value, position))
            elif operation == 1 and mutation != "ignore-retractions":
                history.append((1, side, identity, key, event_time, value, position))
        records = {}
        for record in history:
            records[record[1:3]] = record
        live = [record for record in records.values() if record[0] == 0 and
                timestamp - width < record[4] <= timestamp]
        pairs = sorted((left[2], right[2], left[5] + right[5])
                       for left in live for right in live
                       if left[1] == 0 and right[1] == 1 and left[3] == right[3])
        receipts.extend(["Q", str(len(pairs)), *[str(part) for pair in pairs for part in pair]])
    return " ".join(receipts) or "EMPTY"


ORACLES["temporal-join"] = temporal_oracle
MUTATIONS["temporal-join"] = ("strict-lateness", "ignore-retractions")
CONTRACTS["temporal-join"] = '''# Retractable event-time join

Extend an append-only keyed equijoin with bounded lateness, event-time query
windows and retractions. A line contains `window_width allowed_lateness count`,
then six-field commands `kind side id key timestamp value`. Sides are 0 (left)
and 1 (right); IDs are independently scoped to their side. Every line resets state.

Kind 0 inserts an event. First advance that side's watermark to the maximum
timestamp of *all* its insert commands seen, including rejected and duplicate
inserts. Admit the event iff timestamp >= watermark - allowed_lateness and its
ID is not currently active on that side. An active duplicate is ignored without
replacement. Rejected events do not reserve IDs. Accepted events remain stored
until retracted, even if later watermarks or query times would exclude them.

Kind 1 retracts the active event with that side/ID; unknown/repeated retractions
do nothing. Other fields are ignored, watermarks never change on retraction, and
the released ID may be inserted again. Kind 2 queries at its timestamp q; other
fields are ignored and queries never change watermarks. Join all currently active
left/right events of equal key with *both* timestamps in `(q-width, q]`. Queries
may move backward in event time. IDs are not deduplicated across sides. Signed
values and zero are ordinary data. Each pair contributes left.value + right.value.

For each query emit `Q pair_count`, then every `left_id right_id sum` triple sorted
by left ID then right ID. Concatenate all query records with single spaces; emit
`EMPTY` if no queries. Full pair witnesses are required, including repeated sums.
Bounds: width 1..40, lateness 0..40, 0..60 commands, side 0..1, ID 0..15,
key 0..3, timestamps 0..40, values -50..50. All inputs valid and complete.
Preserve append-only equijoins when every event is admitted and in the query window.
'''


PROGRAMS["optimal-allocation"] = '''
job_count = tokens[0]
worker_count = tokens[1]
budget = tokens[2]
capacities = [0] * 3
rewards = [0] * 8
demands = [0] * 8
allowed = [0] * 8
costs = [0] * 24
used = [0] * 3
assignment = [0] * 8
best_assignment = [0] * 8
for worker in range(worker_count):
    capacities[worker] = tokens[3 + worker]
cursor = 3 + worker_count
for job in range(job_count):
    rewards[job] = tokens[cursor]
    demands[job] = tokens[cursor + 1]
    allowed[job] = tokens[cursor + 2]
    cursor += 3
    for worker in range(worker_count):
        costs[job * 3 + worker] = tokens[cursor]
        cursor += 1
candidate_count = 1
for job in range(job_count):
    candidate_count *= worker_count + 1
best_reward = -1
best_cost = 0
for code in range(candidate_count):
    remainder = code
    for reverse_index in range(job_count):
        job = job_count - reverse_index - 1
        assignment[job] = remainder % (worker_count + 1)
        remainder = remainder // (worker_count + 1)
    for worker in range(worker_count):
        used[worker] = 0
    valid = 1
    reward = 0
    cost = 0
    for job in range(job_count):
        worker = assignment[job]
        if worker < worker_count:
            if (allowed[job] & (1 << worker)) == 0:
                valid = 0
            used[worker] += demands[job]
            if used[worker] > capacities[worker]:
                valid = 0
            reward += rewards[job]
            cost += costs[job * 3 + worker]
    if cost > budget:
        valid = 0
    if valid == 1:
        if reward > best_reward or (reward == best_reward and cost < best_cost):
            best_reward = reward
            best_cost = cost
            for job in range(job_count):
                best_assignment[job] = assignment[job]
emit_number(best_reward)
emit_number(best_cost)
emit("|")
for job in range(job_count):
    if best_assignment[job] == worker_count:
        emit("-")
    else:
        emit_number(best_assignment[job])
'''

BASELINES["optimal-allocation"] = '''
job_count = tokens[0]
worker_count = tokens[1]
budget = tokens[2]
capacities = [0] * 3
rewards = [0] * 8
demands = [0] * 8
allowed = [0] * 8
costs = [0] * 24
used = [0] * 3
assignment = [0] * 8
for worker in range(worker_count):
    capacities[worker] = tokens[3 + worker]
cursor = 3 + worker_count
for job in range(job_count):
    rewards[job] = tokens[cursor]
    demands[job] = tokens[cursor + 1]
    allowed[job] = tokens[cursor + 2]
    cursor += 3
    for worker in range(worker_count):
        costs[job * 3 + worker] = tokens[cursor]
        cursor += 1
reward = 0
cost = 0
for job in range(job_count):
    selected = worker_count
    selected_cost = 10000
    for worker in range(worker_count):
        if (allowed[job] & (1 << worker)) != 0 and used[worker] + demands[job] <= capacities[worker]:
            charge = costs[job * 3 + worker]
            if cost + charge <= budget and charge < selected_cost:
                selected = worker
                selected_cost = charge
    assignment[job] = selected
    if selected < worker_count:
        used[selected] += demands[job]
        reward += rewards[job]
        cost += selected_cost
emit_number(reward)
emit_number(cost)
emit("|")
for job in range(job_count):
    if assignment[job] == worker_count:
        emit("-")
    else:
        emit_number(assignment[job])
'''


def allocation_oracle(line, mutation=None):
    values = list(map(int, line.split()))
    count, workers, budget = values[:3]
    capacities = tuple(values[3:3 + workers])
    size = 3 + workers
    jobs = [values[3 + workers + index * size:3 + workers + (index + 1) * size] for index in range(count)]
    if mutation == "greedy-input-order":
        used, total_reward, total_cost, witness = [0] * workers, 0, 0, []
        for reward, demand, mask, *costs in jobs:
            feasible = [worker for worker in range(workers) if mask & (1 << worker) and
                        used[worker] + demand <= capacities[worker] and total_cost + costs[worker] <= budget]
            worker = min(feasible, key=lambda worker: (costs[worker], worker)) if feasible else workers
            witness.append(worker)
            if worker < workers:
                used[worker] += demand
                total_reward += reward
                total_cost += costs[worker]
    else:
        # Dynamic programming over occupied capacity and exact cost, independent
        # of native full-assignment enumeration in lexicographic numeric order.
        states = {(tuple(0 for _ in capacities), 0): (0, ())}
        for reward, demand, mask, *costs in jobs:
            following = {}
            for (used, cost), (prior_reward, prior_witness) in states.items():
                for worker in range(workers + 1):
                    occupancy = list(used)
                    charge, gain = 0, 0
                    if worker < workers:
                        if not mask & (1 << worker):
                            continue
                        occupancy[worker] += demand
                        charge, gain = costs[worker], reward
                        if occupancy[worker] > capacities[worker]:
                            continue
                    if cost + charge > budget:
                        continue
                    key = (tuple(occupancy), cost + charge)
                    candidate = (prior_reward + gain, prior_witness + (worker,))
                    existing = following.get(key)
                    if existing is None or candidate[0] > existing[0] or (candidate[0] == existing[0] and
                            ((candidate[1] > existing[1]) if mutation == "reverse-lex-tie" else (candidate[1] < existing[1]))):
                        following[key] = candidate
            states = following
        candidates = [(reward, cost, witness) for (_, cost), (reward, witness) in states.items()]
        if mutation == "reverse-lex-tie":
            total_reward, total_cost, witness = min(candidates, key=lambda item: (-item[0], item[1], tuple(-value for value in item[2])))
        else:
            total_reward, total_cost, witness = min(candidates, key=lambda item: (-item[0], item[1], item[2]))
    return " ".join([str(total_reward), str(total_cost), "|", *["-" if worker == workers else str(worker) for worker in witness]])


ORACLES["optimal-allocation"] = allocation_oracle
MUTATIONS["optimal-allocation"] = ("greedy-input-order", "reverse-lex-tie")
CONTRACTS["optimal-allocation"] = '''# Globally optimal bounded job allocation

Replace input-order cheapest-fit assignment with a globally optimal assignment.
Input: `job_count worker_count budget`, each worker's capacity, then each job's
`reward demand allowed_worker_mask cost_for_worker_0 ... cost_for_worker_M-1`.
Jobs and workers use ascending input-position IDs. A mask bit 1<<w permits worker w.
Each job is either assigned to exactly one allowed worker or left unassigned.
Assigned jobs consume demand capacity only on their chosen worker, incur that
worker's cost, and earn reward exactly once. Total cost must not exceed budget;
each worker's total demand must not exceed its capacity. Unassigned jobs consume
and earn nothing. A mask of zero, zero capacity, zero cost and zero reward are valid.

Choose the assignment maximizing total reward. Among equal rewards minimize total
cost. Among equal reward/cost choose the lexicographically smallest complete job
assignment vector: worker IDs 0..M-1 sort before unassigned, which sorts as M.
These priorities are strict; a cheaper assignment with lower reward loses. Job
order affects only this final tie break, not greedy admission. Leaving a zero-reward
job unassigned can be necessary to minimize cost or free capacity for another job.

Return `total_reward total_cost |` followed by one token per job in ID order:
its worker ID or `-` for unassigned. The full witness is graded, not just its totals.
For zero jobs return `0 0 |`. All state resets per line. Bounds: 0..8 jobs,
1..3 workers, capacities 0..6, budget 0..20, rewards 0..20, demands 1..4,
costs 0..9. Inputs are valid, bounded, and complete. Preserve independent positive
jobs with a unique permitted worker when all jobs fit capacities and budget.
'''


PROGRAMS["expression-language"] = '''
precedence = [0] * 40
precedence[13] = 1
precedence[12] = 2
precedence[10] = 3
precedence[11] = 3
for operator in range(6, 10):
    precedence[operator] = 4
precedence[1] = 5
precedence[2] = 5
for operator in range(3, 6):
    precedence[operator] = 6
precedence[21] = 7
precedence[22] = 7
precedence[34] = 7
operators = [0] * 512
operands = [0] * 512
node_kinds = [0] * 512
node_left = [0] * 512
node_right = [0] * 512
node_values = [0] * 512
operator_count = 0
operand_count = 0
node_count = 0
expect_operand = 1
parse_error = 0
for token_index in range(3, len(tokens) + 1):
    token = 0
    if token_index < len(tokens):
        token = tokens[token_index]
    if token >= 10000 or (token >= 1001 and token <= 1003):
        if expect_operand == 0:
            parse_error = 1
            break
        node_kinds[node_count] = 0
        if token >= 10000:
            node_values[node_count] = token - 10000
        else:
            node_values[node_count] = tokens[token - 1001]
        operands[operand_count] = node_count
        operand_count += 1
        node_count += 1
        expect_operand = 0
        continue
    if token == 15:
        if expect_operand == 0:
            parse_error = 1
            break
        operators[operator_count] = 15
        operator_count += 1
        continue
    if token >= 1 and token <= 14 and expect_operand == 1:
        if token == 1 or token == 2 or token == 14:
            operators[operator_count] = token + 20
            operator_count += 1
            continue
        parse_error = 1
        break
    mode = 0
    if token == 0:
        mode = 3
    elif token == 16:
        mode = 2
    elif token >= 1 and token <= 13:
        mode = 1
    else:
        parse_error = 1
        break
    if expect_operand == 1:
        parse_error = 1
        break
    matched = 0
    while operator_count > 0:
        operator = operators[operator_count - 1]
        if operator == 15:
            if mode == 2:
                operator_count -= 1
                matched = 1
            elif mode == 3:
                parse_error = 1
            break
        if mode == 1 and precedence[operator] < precedence[token]:
            break
        operator_count -= 1
        needed = 2
        if operator >= 20:
            needed = 1
        if operand_count < needed:
            parse_error = 1
            break
        node_kinds[node_count] = operator
        if needed == 1:
            operand_count -= 1
            node_left[node_count] = operands[operand_count]
        else:
            operand_count -= 1
            node_right[node_count] = operands[operand_count]
            operand_count -= 1
            node_left[node_count] = operands[operand_count]
        operands[operand_count] = node_count
        operand_count += 1
        node_count += 1
    if parse_error == 1:
        break
    if mode == 2 and matched == 0:
        parse_error = 1
        break
    if mode == 1:
        operators[operator_count] = token
        operator_count += 1
        expect_operand = 1
    elif mode == 2:
        expect_operand = 0
if parse_error == 1 or operand_count != 1 or operator_count != 0:
    emit("PARSE")
    return
evaluation_nodes = [0] * 512
evaluation_phases = [0] * 512
evaluated = [0] * 512
evaluation_nodes[0] = operands[0]
evaluation_count = 1
runtime_error = 0
while evaluation_count > 0 and runtime_error == 0:
    position = evaluation_count - 1
    node = evaluation_nodes[position]
    operator = node_kinds[node]
    phase = evaluation_phases[position]
    if operator == 0:
        evaluated[node] = node_values[node]
        evaluation_count -= 1
        continue
    if phase == 0:
        evaluation_phases[position] = 1
        evaluation_nodes[evaluation_count] = node_left[node]
        evaluation_phases[evaluation_count] = 0
        evaluation_count += 1
        continue
    left = evaluated[node_left[node]]
    if operator >= 20:
        if operator == 21:
            evaluated[node] = left
        elif operator == 22:
            evaluated[node] = -left
        elif left == 0:
            evaluated[node] = 1
        else:
            evaluated[node] = 0
        evaluation_count -= 1
        continue
    if phase == 1:
        if operator == 12 and left == 0:
            evaluated[node] = 0
            evaluation_count -= 1
            continue
        if operator == 13 and left != 0:
            evaluated[node] = 1
            evaluation_count -= 1
            continue
        evaluation_phases[position] = 2
        evaluation_nodes[evaluation_count] = node_right[node]
        evaluation_phases[evaluation_count] = 0
        evaluation_count += 1
        continue
    right = evaluated[node_right[node]]
    result = 0
    if operator == 1:
        result = left + right
    elif operator == 2:
        result = left - right
    elif operator == 3:
        result = left * right
    elif operator == 4 or operator == 5:
        if right == 0:
            runtime_error = 1
        elif operator == 4:
            result = quotient(left, right)
        else:
            result = left - quotient(left, right) * right
    elif operator == 6:
        if left < right:
            result = 1
    elif operator == 7:
        if left <= right:
            result = 1
    elif operator == 8:
        if left > right:
            result = 1
    elif operator == 9:
        if left >= right:
            result = 1
    elif operator == 10:
        if left == right:
            result = 1
    elif operator == 11:
        if left != right:
            result = 1
    elif operator == 12 or operator == 13:
        if right != 0:
            result = 1
    evaluated[node] = result
    evaluation_count -= 1
if runtime_error == 1:
    emit("DIV0")
else:
    emit_number(evaluated[operands[0]])
'''

# The prior evaluator has the complete arithmetic parser, variables, unary +/-
# and division errors, but no comparison/Boolean syntax. New branches are removed
# rather than hidden behind unconditional conditions or feature constants.
BASELINES["expression-language"] = PROGRAMS["expression-language"]
for old in ["precedence[13] = 1\nprecedence[12] = 2\nprecedence[10] = 3\nprecedence[11] = 3\nfor operator in range(6, 10):\n    precedence[operator] = 4\n",
            "precedence[34] = 7\n",
            "        elif left == 0:\n            evaluated[node] = 1\n        else:\n            evaluated[node] = 0\n",
            "        if operator == 12 and left == 0:\n            evaluated[node] = 0\n            evaluation_count -= 1\n            continue\n        if operator == 13 and left != 0:\n            evaluated[node] = 1\n            evaluation_count -= 1\n            continue\n"]:
    assert old in BASELINES["expression-language"]
    BASELINES["expression-language"] = BASELINES["expression-language"].replace(old, "")
BASELINES["expression-language"] = BASELINES["expression-language"].replace("token == 1 or token == 2 or token == 14", "token == 1 or token == 2")
BASELINES["expression-language"] = BASELINES["expression-language"].replace("elif token >= 1 and token <= 13:", "elif token >= 1 and token <= 5:")
start = BASELINES["expression-language"].index("    elif operator == 6:\n")
end = BASELINES["expression-language"].index("    evaluated[node] = result\n", start)
BASELINES["expression-language"] = BASELINES["expression-language"][:start] + BASELINES["expression-language"][end:]


def expression_oracle(line, mutation=None):
    parts = line.split()
    variables = dict(zip("xyz", map(int, parts[:3])))
    expression = parts[3:]
    priorities = {"||": 1, "&&": 2, "==": 3, "!=": 3, "<": 4, "<=": 4,
                  ">": 4, ">=": 4, "+": 5, "-": 5, "*": 6, "/": 6, "%": 6}
    cursor = 0

    # Pratt parsing builds tuples; native references use shunting yard arrays.
    def parse(minimum=1):
        nonlocal cursor
        if cursor >= len(expression):
            raise ValueError("missing operand")
        token = expression[cursor]
        cursor += 1
        if token in ("+", "-", "!"):
            left = ("unary" + token, parse(7))
        elif token == "(":
            left = parse()
            if cursor >= len(expression) or expression[cursor] != ")":
                raise ValueError("missing close")
            cursor += 1
        elif token in variables:
            left = ("value", variables[token])
        elif token.isascii() and token.isdecimal():
            left = ("value", int(token))
        else:
            raise ValueError("unknown operand")
        while cursor < len(expression) and priorities.get(expression[cursor], 0) >= minimum:
            operator = expression[cursor]
            cursor += 1
            left = (operator, left, parse(priorities[operator] + 1))
        return left

    try:
        tree = parse()
        if cursor != len(expression):
            return "PARSE"
    except ValueError:
        return "PARSE"

    def evaluate(tree):
        operator = tree[0]
        if operator == "value":
            return tree[1]
        left = evaluate(tree[1])
        if operator.startswith("unary"):
            return left if operator == "unary+" else -left if operator == "unary-" else int(left == 0)
        if mutation != "eager-boolean":
            if operator == "&&" and left == 0:
                return 0
            if operator == "||" and left != 0:
                return 1
        right = evaluate(tree[2])
        if operator == "+": return left + right
        if operator == "-": return left - right
        if operator == "*": return left * right
        if operator in ("/", "%"):
            quotient = left // right if mutation == "floor-negative-division" else (abs(left) // abs(right)) * (-1 if (left < 0) != (right < 0) else 1)
            return quotient if operator == "/" else left - quotient * right
        if operator == "<": return int(left < right)
        if operator == "<=": return int(left <= right)
        if operator == ">": return int(left > right)
        if operator == ">=": return int(left >= right)
        if operator == "==": return int(left == right)
        if operator == "!=": return int(left != right)
        if operator == "&&": return int(left != 0 and right != 0)
        if operator == "||": return int(left != 0 or right != 0)
        raise AssertionError(operator)

    try:
        return str(evaluate(tree))
    except ZeroDivisionError:
        return "DIV0"


ORACLES["expression-language"] = expression_oracle
MUTATIONS["expression-language"] = ("eager-boolean", "floor-negative-division")
CONTRACTS["expression-language"] = '''# Lazy integer rule expression language

Extend an arithmetic rule evaluator with comparisons, Boolean operators and lazy
evaluation. Each input line starts with three signed integer variable values
`x y z`, followed by an expression whose *every token is whitespace separated*.
The expression grammar admits unsigned decimal literals, variables x/y/z,
parentheses, prefix unary `+ - !`, and binary `+ - * / % < <= > >= == != && ||`.
Whitespace separates tokens, so `x+1` is an unknown token, not three tokens.

Precedence from tightest to loosest: unary operators (right associative),
`* / %`, `+ -`, `< <= > >=`, `== !=`, `&&`, `||`. All binary levels are left
associative, including chained comparisons. A comparison or Boolean result is
exactly 0 or 1; any nonzero integer is true. Unary ! returns 1 iff its operand is
zero. Division truncates toward zero; remainder is `a - trunc(a/b)*b` and keeps
the dividend's sign. Parentheses override precedence.

Parse the *entire* expression before evaluating it. Return `PARSE` on unknown
tokens, missing operands/operators, empty groups, or unmatched parentheses;
parse errors take priority even in unevaluated branches. Otherwise evaluate
left to right within each operator: `a && b` evaluates b only when a is nonzero;
`a || b` evaluates b only when a is zero. No division/remainder error may arise
from a skipped branch. Evaluated division/remainder by zero returns `DIV0`.
Otherwise return the exact signed integer result. Variables are read-only.

Bounds: 3 variable values -100..100, 1..200 expression tokens, literals 0..1000,
nesting <=40. Header values are always valid; expressions may be malformed.
Every intermediate value in any evaluated, well-formed expression is within
-1000000..1000000. Each line is independent. Preserve arithmetic-only behavior,
including unary +/-, variables, parse errors, and truncating division/remainder.
'''


def encode_transactions(initial, operations):
    return " ".join(map(str, [len(initial), len(operations), *initial,
                              *[part for operation in operations for part in operation]]))


def encode_schedule(jobs, capacities, limit, edges):
    return " ".join(map(str, [len(jobs), *capacities, limit, len(edges),
                              *[part for job in jobs for part in job],
                              *[part for edge in edges for part in edge]]))


def encode_join(width, lateness, operations):
    return " ".join(map(str, [width, lateness, len(operations),
                              *[part for operation in operations for part in operation]]))


def encode_allocation(capacities, budget, jobs):
    return " ".join(map(str, [len(jobs), len(capacities), budget, *capacities,
                              *[part for job in jobs for part in job]]))


EXAMPLES = {
    "transactional-kv": [
        encode_transactions([3, 4], [(2, 0, 0), (1, 0, 8), (2, 0, 0), (1, 1, 9), (4, 0, 0), (3, 0, 0)]),
        encode_transactions([5], [(2, 0, 0), (0, 0, 0), (7, 0, 5), (3, 0, 0)]),
        encode_transactions([1], [(2, 0, 0), (5, 0, 0), (1, 0, 7), (6, 0, 0), (3, 0, 0)]),
    ],
    "resource-scheduler": [
        encode_schedule([(2, 1, 0, 0), (1, 0, 1, 0), (1, 1, 1, 0)], (1, 1), 1, [(0, 2), (1, 2)]),
        encode_schedule([(1, 1, 1, 1), (2, 1, 1, 0)], (1, 1), 2, [(0, 1)]),
        encode_schedule([(1, 1, 0, 2), (1, 0, 1, 0)], (1, 1), 1, [(0, 1)]),
    ],
    "temporal-join": [
        encode_join(5, 2, [(0, 0, 0, 1, 8, 4), (0, 1, 2, 1, 9, 7), (2, 0, 0, 0, 10, 0), (1, 0, 0, 0, 0, 0), (2, 0, 0, 0, 10, 0)]),
        encode_join(5, 1, [(0, 0, 0, 0, 10, 3), (0, 0, 1, 0, 8, 9), (0, 1, 0, 0, 10, 2), (2, 0, 0, 0, 10, 0)]),
        encode_join(3, 3, [(0, 0, 1, 2, 5, 0), (0, 1, 1, 2, 5, -2), (2, 0, 0, 0, 8, 0)]),
    ],
    "expression-language": ["2 -3 0 x > y && ! z", "0 1 2 x && ( 4 / 0 )", "0 1 2 1 || ( 4 + )"],
    "optimal-allocation": [
        encode_allocation([2], 5, [(2, 2, 1, 1), (8, 1, 1, 2), (7, 1, 1, 2)]),
        encode_allocation([1, 1], 2, [(5, 1, 3, 1, 1), (5, 1, 3, 1, 1)]),
        encode_allocation([0, 2], 0, [(0, 1, 3, 0, 0), (6, 1, 2, 0, 0)]),
    ],
}


def authored_inputs(family):
    rng = random.Random(SEED + sum(map(ord, family)))
    regression, feature = [], []
    if family == "transactional-kv":
        regression = [encode_transactions([0], []), encode_transactions([-3, 4], [(0, 0, 0), (1, 1, 0), (3, 0, 0)])]
        feature = [
            encode_transactions([0, 0], [(2, 0, 0), (1, 0, 4), (2, 0, 0), (1, 1, 8), (3, 0, 0), (0, 1, 0), (3, 0, 0)]),
            encode_transactions([2, 3], [(2, 0, 0), (0, 0, 0), (7, 0, 9), (1, 1, 7), (3, 0, 0)]),
            encode_transactions([1, 2], [(2, 0, 0), (5, 0, 0), (0, 0, 0), (7, 0, 8), (6, 0, 0), (1, 1, 9), (3, 0, 0)]),
            encode_transactions([0], [(2, 0, 0), (5, 0, 0), (1, 0, 5), (5, 1, 0), (6, 0, 0), (6, 1, 0), (3, 0, 0)]),
            encode_transactions([1, 2], [(2, 0, 0), (1, 0, 6), (7, 1, 8), (3, 0, 0)]),
            encode_transactions([0], [(2, 0, 0)] * 5 + [(1, 0, 8)] + [(3, 0, 0)] * 5),
            encode_transactions([0], [(2, 0, 0), (5, 0, 0), (2, 0, 0), (1, 0, 4), (3, 0, 0), (6, 0, 0), (3, 0, 0)]),
            encode_transactions(list(range(6)), [(index % 8, index % 4, index % 51 - 25) for index in range(80)]),
        ]
        while len(regression) < 20:
            initial = [rng.randint(-20, 20) for _ in range(rng.randint(1, 6))]
            operations, active = [], False
            for _ in range(rng.randrange(35)):
                kind = rng.choice([0, 1, 3, 4] if active else [0, 1, 2, 3, 4, 7])
                operations.append((kind, rng.randrange(len(initial)), rng.randint(-50, 50)))
                if kind == 2: active = True
                if kind in (3, 4): active = False
            regression.append(encode_transactions(initial, operations))
        while len(feature) < 90:
            initial = [rng.randint(-50, 50) for _ in range(rng.randint(1, 6))]
            operations = []
            for _ in range(rng.randint(20, 80)):
                kind = rng.randrange(8)
                argument = rng.randrange(4) if kind in (5, 6) else rng.randrange(len(initial))
                operations.append((kind, argument, rng.randint(-50, 50)))
            feature.append(encode_transactions(initial, operations))
    elif family == "resource-scheduler":
        regression = [encode_schedule([], (1, 1), 1, [])]
        feature = [
            encode_schedule([(2, 1, 1, 0), (2, 1, 1, 0), (1, 1, 1, 0)], (2, 1), 1, []),
            encode_schedule([(1, 1, 1, 1), (1, 1, 1, 0), (1, 1, 1, 0)], (1, 1), 2, []),
            encode_schedule([(1, 1, 0, 2), (1, 0, 1, 0), (1, 1, 0, 0)], (1, 1), 2, [(0, 1), (1, 2)]),
            encode_schedule([(2, 1, 0, 0), (2, 0, 1, 0), (1, 1, 1, 0)], (1, 1), 1, [(0, 2), (1, 2), (1, 2)]),
            encode_schedule([(5, 1, 1, 2)] * 8, (4, 4), 3, []),
        ]
        while len(regression) < 20:
            count, first, second = rng.randint(1, 8), rng.randint(1, 4), rng.randint(1, 4)
            jobs = [(rng.randint(1, 5), first, rng.randrange(second + 1), 0) for _ in range(count)]
            order = rng.sample(list(range(count)), count)
            edges = [(order[a], order[b]) for a in range(count) for b in range(a + 1, count) if rng.random() < .25]
            regression.append(encode_schedule(jobs, (first, second), 1, edges))
        while len(feature) < 90:
            count, first, second = rng.randint(1, 8), rng.randint(1, 4), rng.randint(1, 4)
            jobs = []
            for _ in range(count):
                a, b = rng.randrange(first + 1), rng.randrange(second + 1)
                if a == b == 0: a = 1
                jobs.append((rng.randint(1, 5), a, b, rng.randrange(3)))
            order = rng.sample(list(range(count)), count)
            edges = [(order[a], order[b]) for a in range(count) for b in range(a + 1, count) if rng.random() < .3]
            feature.append(encode_schedule(jobs, (first, second), rng.randint(1, 3), edges))
    elif family == "temporal-join":
        regression = [encode_join(40, 40, [])]
        feature = [
            encode_join(4, 2, [(0, 0, 0, 0, 10, 4), (0, 0, 1, 0, 8, 5), (0, 0, 2, 0, 7, 9), (0, 1, 0, 0, 10, 3), (2, 0, 0, 0, 10, 0)]),
            encode_join(4, 2, [(0, 0, 0, 0, 10, 4), (0, 1, 0, 0, 10, 3), (1, 0, 0, 0, 0, 0), (2, 0, 0, 0, 10, 0)]),
            encode_join(5, 5, [(0, 0, 2, 0, 5, -4), (0, 1, 3, 0, 10, 4), (2, 0, 0, 0, 10, 0), (2, 0, 0, 0, 9, 0)]),
            encode_join(40, 1, [(0, 0, 0, 0, 3, 1), (0, 0, 0, 2, 20, 9), (0, 0, 1, 0, 18, 4), (0, 1, 0, 0, 4, 2), (2, 0, 0, 0, 20, 0)]),
            encode_join(40, 40, [(0, 0, 1, 0, 1, 1), (0, 1, 1, 0, 1, 2), (1, 0, 1, 0, 0, 0), (0, 0, 1, 0, 2, 9), (2, 0, 0, 0, 2, 0)]),
        ]
        while len(regression) < 20:
            operations = [(0, rng.randrange(2), rng.randrange(16), rng.randrange(4), rng.randrange(21), rng.randint(-50, 50)) for _ in range(rng.randrange(30))]
            operations += [(2, 0, 0, 0, 25, 0)]
            regression.append(encode_join(40, 40, operations))
        while len(feature) < 90:
            operations = [(rng.choice([0, 0, 1, 2]), rng.randrange(2), rng.randrange(16), rng.randrange(4), rng.randrange(41), rng.randint(-50, 50)) for _ in range(rng.randint(10, 60))]
            operations.append((2, 0, 0, 0, rng.randrange(41), 0))
            if len(operations) > 60: operations.pop(0)
            feature.append(encode_join(rng.randint(1, 40), rng.randrange(41), operations))
    elif family == "expression-language":
        regression = ["1 2 3 x + y * z", "0 0 0 - 5 / 2", "0 0 0 - 5 % 2", "0 0 0 3 / 0", "0 0 0 ( 1 + )", "0 0 0 x+1", "0 0 0 + - + 4"]
        feature = ["0 0 0 0 && ( 1 / 0 )", "0 0 0 1 || ( 1 % 0 )", "0 0 0 0 && ( 1 + )",
                   "0 0 0 1 || 0 && 0", "0 0 0 ! ! - 5", "0 0 0 2 < 3 == 1",
                   "0 0 0 3 > 2 > 1", "-3 2 0 x <= y && x != z", "0 0 0 ! 0 + 2 * 3 >= 7",
                   "0 0 0 ( 1 || 0 ) + ( 0 && 3 )", "0 0 0 2 && - 4", "0 0 0 0 || - 4",
                   "0 0 0 " + "( " * 40 + "! 0" + " )" * 40,
                   "0 0 0 " + " + ".join(["1"] * 100)]
        def arithmetic(depth):
            if depth == 0: return rng.choice(["x", "y", "z", str(rng.randrange(6))])
            if rng.random() < .25: return rng.choice(["+ ", "- "]) + arithmetic(depth - 1)
            return "( " + arithmetic(depth - 1) + " " + rng.choice(["+", "-", "*", "/", "%"]) + " " + arithmetic(depth - 1) + " )"
        def logical(depth):
            if depth == 0: return rng.choice(["x", "y", "z", str(rng.randrange(6))])
            if rng.random() < .25: return rng.choice(["! ", "- ", "+ "]) + logical(depth - 1)
            return "( " + logical(depth - 1) + " " + rng.choice(list(SYMBOLS)[:14]) + " " + logical(depth - 1) + " )"
        while len(regression) < 20:
            regression.append(" ".join(map(str, [rng.randint(-5, 5) for _ in range(3)])) + " " + arithmetic(3))
        while len(feature) < 90:
            expression = logical(3)
            if rng.random() < .15: expression += " )"
            feature.append(" ".join(map(str, [rng.randint(-5, 5) for _ in range(3)])) + " " + expression)
    else:
        regression = [encode_allocation([0], 0, [])]
        feature = [
            encode_allocation([2], 5, [(3, 2, 1, 1), (9, 1, 1, 2), (8, 1, 1, 2)]),
            encode_allocation([1, 1], 4, [(5, 1, 3, 1, 1)]),
            encode_allocation([1, 1], 4, [(5, 1, 3, 1, 2), (8, 1, 1, 1, 0)]),
            encode_allocation([6], 3, [(1, 1, 1, 3), (8, 1, 1, 2), (8, 1, 1, 1)]),
            encode_allocation([1], 5, [(0, 1, 1, 1)]),
            encode_allocation([6, 6, 6], 20, [(index % 3 * 10, 1 + index % 4, 7, index % 10, (index + 2) % 10, (index + 4) % 10) for index in range(8)]),
        ]
        while len(regression) < 20:
            workers, count = rng.randint(1, 3), rng.randrange(7)
            assigned = [rng.randrange(workers) for _ in range(count)]
            capacities = [max(assigned.count(worker), rng.randrange(7)) for worker in range(workers)]
            jobs = [(rng.randint(1, 20), 1, 1 << worker, *[rng.randrange(4) for _ in range(workers)]) for worker in assigned]
            regression.append(encode_allocation(capacities, 20, jobs))
        while len(feature) < 90:
            workers, count = rng.randint(1, 3), rng.randint(1, 7)
            capacities = [rng.randrange(7) for _ in range(workers)]
            jobs = [(rng.randrange(21), rng.randint(1, 4), rng.randrange(1 << workers), *[rng.randrange(10) for _ in range(workers)]) for _ in range(count)]
            feature.append(encode_allocation(capacities, rng.randrange(21), jobs))
    if family == "resource-scheduler":
        dense = [(before, after) for before in range(8) for after in range(before + 1, 8)]
        dense = (dense * 3)[:64]
        feature[-1] = encode_schedule([(5, 4, 4, 2)] * 8, (4, 4), 3, dense)
    elif family == "temporal-join":
        maximal = [(0, side, identity, 0, 5, -50)
                   for side in range(2) for identity in range(16)]
        maximal += [(2, 0, 0, 0, 5, 0)] * 28
        feature[-2] = encode_join(1, 0, maximal)
        dense = [(0, side, identity, 0, 5, identity - 8)
                 for side in range(2) for identity in range(16)]
        dense += [(2, 0, 0, 0, 5, 0)]
        dense += [(1, 0, identity, 0, 0, 0) for identity in range(16)]
        dense += [(2, 0, 0, 0, 5, 0)]
        dense += [(0, 0, identity, 0, 5, 50) for identity in range(9)]
        dense += [(2, 0, 0, 0, 5, 0)]
        feature[-1] = encode_join(1, 0, dense)
    elif family == "expression-language":
        feature[-1] = "0 0 0 " + " + ".join(["1"] * 100) + " )"
    # Public examples are a separate visible split. Never reuse them as hidden tests.
    excluded = set(EXAMPLES[family])
    regression = list(dict.fromkeys(line for line in regression if line not in excluded))
    feature = list(dict.fromkeys(line for line in feature if line not in excluded and line not in regression))
    return regression, feature


def cases_for(family):
    regression, feature = authored_inputs(family)
    return [{"id": f"{kind}-{index:03}", "kind": kind,
             "requirement": "preserved-prior-behavior" if kind == "regression" else family,
             "stdin": line, "stdout": ORACLES[family](line)}
            for kind, lines in (("regression", regression), ("feature", feature))
            for index, line in enumerate(lines)]


NATIVE_MUTATIONS = {
    "transactional-kv": ("ignore-read-conflict",
        "reads[key] + writes[key] > 0 and versions[key] != base_versions[key]",
        "writes[key] > 0 and versions[key] != base_versions[key]"),
    "resource-scheduler": ("ignore-second-resource",
        " and (used_second + second_demand[job] <= capacity_second)", ""),
    "temporal-join": ("reject-equal-lateness-boundary",
        "timestamp >= watermarks[side] - lateness", "timestamp > watermarks[side] - lateness"),
    "expression-language": ("reverse-and-short-circuit",
        "if operator == 12 and left == 0:", "if operator == 12 and left != 0:"),
    "optimal-allocation": ("prefer-more-expensive-equal-reward",
        "reward == best_reward and cost < best_cost", "reward == best_reward and cost > best_cost"),
}


def authored_files():
    files = {}
    for family in FAMILIES:
        examples = [{"id": f"public-{index:03}", "kind": "feature", "requirement": family,
                     "stdin": line, "stdout": ORACLES[family](line)}
                    for index, line in enumerate(EXAMPLES[family])]
        contract = CONTRACTS[family] + "\nVisible examples:\n" + "".join(
            f'- `{case["stdin"]}` => `{case["stdout"]}`\n' for case in examples)
        files[ROOT / family / "contract.md"] = contract
        files[ROOT / family / "task.json"] = json.dumps({"id": family,
            "title": CONTRACTS[family].splitlines()[0][2:], "cases": cases_for(family),
            "examples": examples}, indent=2) + "\n"
        hidden = cases_for(family)
        mutation_evidence = []
        for mutation in MUTATIONS[family]:
            killed = [(case, ORACLES[family](case["stdin"], mutation)) for case in hidden]
            killed = [(case, actual) for case, actual in killed if actual != case["stdout"]]
            assert killed, (family, mutation)
            mutation_evidence.append({"mutation": mutation, "killed_cases": len(killed),
                "case_ids": [case["id"] for case, _ in killed], "witnesses": [
                    {"case_id": case["id"], "stdin": case["stdin"],
                     "expected": case["stdout"], "mutated": actual}
                    for case, actual in killed[:2]]})
        files[ROOT / family / "provenance.json"] = json.dumps({
            "origin": "deterministic synthetic authoring before challenge-v2 implementer observations",
            "generator": "catalogs/challenge-v2/author_group_a.py",
            "seed": SEED + sum(map(ord, family)),
            "native_algorithm_shared_across_languages": True,
            "short_naming": "whole-identifier lexical replacement; quoted text and public solve preserved",
            "expected_result_source": ORACLES[family].__name__,
            "oracle_independence": {
                "transactional-kv": "dict/set frame replay versus flattened versioned native arrays",
                "resource-scheduler": "unit ticks and enumerated feasible admissions versus event jumps and resource counters",
                "temporal-join": "prefix history reconstruction versus mutable indexed active events",
                "expression-language": "Pratt tuple parser and recursive lazy evaluation versus shunting-yard AST arrays and explicit evaluation stack",
                "optimal-allocation": "capacity/cost dynamic programming versus lexicographic full-assignment enumeration",
            }[family],
            "hidden_cases": len(hidden), "public_examples": len(examples),
            "public_hidden_inputs_disjoint": True,
            "known_wrong_mutations": mutation_evidence,
            "executable_native_mutations": "mutations.json; independently Docker-graded against hidden cases by test_challenge_group_a.py",
            "limits": "Bounded synthetic excerpts, not production-derived or a representative sample of all programs. Oracle agreement and known-wrong checks do not prove correctness for all valid inputs.",
        }, indent=2) + "\n"
        mutation_id, old, new = NATIVE_MUTATIONS[family]
        native_reference = NativeEmitter(PROGRAMS[family], "python", family == "expression-language").emit()
        assert native_reference.count(old) == 1, (family, old)
        files[ROOT / family / "mutations.json"] = json.dumps([
            {"id": mutation_id, "language": "python", "old": old, "new": new}
        ], indent=2) + "\n"
        for language, extension in LANGUAGES.items():
            template = LEGACY / "workflow" / "variants" / language / "descriptive"
            manifest = json.loads((template / "variant.json").read_text())
            runner = template / "starter" / ("runner." + ("c" if language == "c" else extension))
            for naming in ("descriptive", "short"):
                destination = ROOT / family / "variants" / language / naming
                files[destination / "variant.json"] = json.dumps({**manifest, "task": family, "naming": naming}, indent=2) + "\n"
                files[destination / "starter" / runner.name] = runner.read_text()
                for role, program in (("reference", PROGRAMS[family]), ("starter", BASELINES[family])):
                    native = NativeEmitter(program, language, family == "expression-language").emit()
                    files[destination / role / manifest["source"]] = shorten(native, program) if naming == "short" else native
    return files


def main():
    files = authored_files()
    if "--check" in sys.argv:
        changed = [str(path.relative_to(ROOT)) for path, content in files.items()
                   if not path.is_file() or path.read_text() != content]
        if changed:
            raise SystemExit("Authored challenge A fixtures differ: " + ", ".join(changed))
        print(f"Verified {len(files)} deterministic Group A fixture files.")
    else:
        for path, content in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        print(f"Wrote {len(files)} deterministic Group A fixture files.")


if __name__ == "__main__":
    main()
