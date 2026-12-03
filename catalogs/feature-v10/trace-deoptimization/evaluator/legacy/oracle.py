"""Independent bounded-data oracle: eager identities and source-level execution.

No native code or native gold is imported or executed. Heap records are immutable
field tuples replaced on writes; virtual and concrete allocations share one eager
logical identity domain. Compiled outcomes run the original source continuation
after independent symbolic path/capacity validation, not a copied trace compiler.
"""
from dataclasses import dataclass, replace
import copy
import hashlib
import json
from pathlib import Path


class Invalid(ValueError):
    pass


def _decimal(token, maximum_characters=None):
    if not token or (maximum_characters is not None and len(token) > maximum_characters):
        raise Invalid("decimal token length")
    negative = token[0] == '-'
    digits = token[1:] if token[0] in '+-' else token
    if not digits or any(not '0' <= c <= '9' for c in digits):
        raise Invalid("non-ASCII decimal token")
    significant = digits.lstrip('0') or '0'
    if len(significant) > 10:
        raise Invalid("integer range")
    result = int(significant) * (-1 if negative else 1)
    if not -(1 << 31) <= result <= (1 << 31) - 1:
        raise Invalid("integer range")
    return result


def numeric_tokens(text, extension=True):
    if not isinstance(text, str):
        raise Invalid("missing or nontext output")
    if not text.isascii():
        raise Invalid("non-ASCII numeric transport")
    if extension and len(text.rstrip('\r\n').encode('ascii')) > 4194304:
        raise Invalid("numeric transport line bound")
    tokens = text.split()
    if not tokens:
        raise Invalid("missing numeric packet")
    return [_decimal(token, 11 if extension else None) for token in tokens]


class Reader:
    def __init__(self, values):
        self.values = values
        self.position = 0

    def take(self, low=-(1 << 31), high=(1 << 31) - 1):
        if self.position >= len(self.values):
            raise Invalid("missing field")
        value = self.values[self.position]
        self.position += 1
        if not low <= value <= high:
            raise Invalid("field bound")
        return value

    def block(self):
        size = self.take(0, 1000000)
        start = self.position
        self.position += size
        if self.position > len(self.values):
            raise Invalid("short block")
        return Reader(self.values[start:self.position])

    def done(self):
        if self.position != len(self.values):
            raise Invalid("extra fields")


def value(r):
    return (r.take(0, 2), r.take())


def source(r):
    return (r.take(0, 3), r.take(), r.take())


@dataclass(frozen=True)
class Function:
    arity: int
    registers: int
    code: tuple


@dataclass(frozen=True)
class Frame:
    function: int
    pc: int
    destination: int
    locals: tuple
    handlers: tuple


@dataclass
class State:
    budget: int
    steps: int
    credit: int
    pending: int
    thrown: tuple
    heap: list
    globals: list
    emissions: list
    frames: list


def frames(r, local_reader=value, shapes=False):
    result = []
    for _ in range(r.take(1, 16)):
        f, pc, ret, count = r.take(0, 7), r.take(0, 96), r.take(0, 31), r.take(1, 32)
        locals_ = tuple(range(count)) if shapes else tuple(local_reader(r) for _ in range(count))
        handlers = tuple((r.take(0, 96), r.take(0, 31)) for _ in range(r.take(0, 2048)))
        result.append(Frame(f, pc, ret, locals_, handlers))
    if sum(len(f.handlers) for f in result) > 2048:
        raise Invalid("handler capacity")
    return result


def functions(r):
    result = []
    for _ in range(r.take(1, 8)):
        arity = r.take(0, 8)
        registers = r.take(max(1, arity), 32)
        code = tuple(tuple(r.take() for _ in range(5)) for _ in range(r.take(1, 96)))
        result.append(Function(arity, registers, code))
    if sum(len(f.code) for f in result) > 96:
        raise Invalid("code capacity")
    return result


def program(r):
    budget = r.take(1, 2048)
    globals_ = [r.take() for _ in range(r.take(0, 8))]
    funcs = functions(r)
    arguments = [r.take() for _ in range(r.take(0, 8))]
    if len(arguments) != funcs[0].arity:
        raise Invalid("entry arity")
    r.done()
    return budget, globals_, funcs, arguments


def snapshot(r):
    budget = r.take(1, 2048)
    steps = r.take(0, budget)
    credit, pending, thrown = r.take(0, 128), r.take(0, 1), value(r)
    heap = []
    for _ in range(r.take(0, 128)):
        kind = r.take(1, 2)
        heap.append((kind, tuple(value(r) for _ in range(2 if kind == 1 else 1))))
    globals_ = [value(r) for _ in range(r.take(0, 8))]
    emissions = [r.take() for _ in range(r.take(0, 2048))]
    active = frames(r)
    r.done()
    if len(heap) > credit or len(emissions) > steps or sum(len(f.handlers) for f in active) > steps:
        raise Invalid("state causal history")
    if pending == 0 and thrown != (0, 0):
        raise Invalid("pending none")
    state = State(budget, steps, credit, pending, thrown, heap, globals_, emissions, active)
    validate_references(state)
    return state


@dataclass(frozen=True)
class Trace:
    late_count: int
    bindings: tuple
    code: tuple
    maps: tuple
    continuation: tuple


def trace(r):
    late = r.take(0, 8)
    bindings = tuple((r.take(0, 31), source(r), source(r)) for _ in range(r.take(0, 32)))
    code = tuple(tuple(r.take() for _ in range(5)) for _ in range(r.take(1, 128)))
    maps = tuple(tuple(frames(r, source)) for _ in range(r.take(0, 128)))
    continuation = tuple(functions(r))
    r.done()
    return Trace(late, bindings, code, maps, continuation)


@dataclass(frozen=True)
class Description:
    late: int
    entry: tuple
    late_bindings: tuple
    loop_slots: tuple
    end: int
    path: tuple


def description(r):
    late = r.take(0, 8)
    entry = tuple(frames(r, shapes=True))
    bindings = tuple((r.take(0, 15), r.take(0, 31), r.take(0, 7)) for _ in range(r.take(0, 512)))
    slots = tuple((r.take(0, 15), r.take(0, 31)) for _ in range(r.take(0, 32)))
    end = r.take(0, 1)
    path = tuple((r.take(0, 1), r.take(0, 1)) for _ in range(r.take(0, 128)))
    r.done()
    if sum(len(f.handlers) for f in entry) + len(path) > 2048:
        raise Invalid("description history")
    return Description(late, entry, bindings, slots, end, path)


def parse_packet(line):
    if not isinstance(line, str) or not line.split():
        raise Invalid("missing input packet")
    selected_mode = _decimal(line.split()[0])
    r = Reader(numeric_tokens(line, extension=selected_mode != 0))
    mode = r.take(0, 4)
    if mode == 0:
        return mode, program(Reader(r.values[r.position:]))
    if mode in (1, 4):
        p, d, s = program(r.block()), description(r.block()), snapshot(r.block())
        late_a = tuple(r.take() for _ in range(r.take(0, 8)))
        late_b = tuple(r.take() for _ in range(r.take(0, 8))) if mode == 4 else None
        r.done()
        return mode, (p, d, s, late_a, late_b)
    if mode == 2:
        t, s = trace(r.block()), snapshot(r.block())
        late = tuple(r.take() for _ in range(r.take(0, 8)))
        r.done()
        return mode, (t, s, late)
    s, block = snapshot(r.block()), r.block()
    f = functions(block)
    block.done()
    r.done()
    return mode, (s, f)


def validate_references(state):
    vals = [state.thrown, *state.globals, *(v for f in state.frames for v in f.locals), *(v for _, fields in state.heap for v in fields)]
    for tag, index in vals:
        if tag and (not 0 <= index < len(state.heap) or state.heap[index][0] != tag):
            raise Invalid("heap reference")


class RuntimeFailure(Exception):
    def __init__(self, code):
        self.code = code


class LogicalMachine:
    def __init__(self, state, continuation):
        self.state = copy.deepcopy(state)
        self.continuation = continuation
        self.status = None
        self.result = (0, 0)

    def integer(self, item):
        if item[0] != 0:
            raise RuntimeFailure(1)
        return item[1]

    def field(self, item, field):
        if item[0] == 0 or (item[0] == 2 and field != 0):
            raise RuntimeFailure(1)
        return self.state.heap[item[1]][1][field]

    def store(self, item, field, content):
        self.field(item, field)
        kind, old = self.state.heap[item[1]]
        fields_ = list(old)
        fields_[field] = content
        self.state.heap[item[1]] = (kind, tuple(fields_))

    def allocate(self, kind, fields_):
        if self.state.credit == 128:
            raise RuntimeFailure(2)
        self.state.credit += 1
        reference = (kind, len(self.state.heap))
        self.state.heap.append((kind, tuple(fields_)))
        return reference

    def thrown(self, content):
        while self.state.frames:
            frame = self.state.frames[-1]
            if frame.handlers:
                target, destination = frame.handlers[-1]
                values = list(frame.locals)
                values[destination] = content
                self.state.frames[-1] = replace(frame, pc=target, handlers=frame.handlers[:-1], locals=tuple(values))
                return
            self.state.frames.pop()
        self.status, self.result = 1, content

    def finish(self, status, content):
        self.status, self.result = status, content

    def run(self):
        if self.state.pending:
            self.thrown(self.state.thrown)
            self.state.pending = 0
        while self.status is None:
            s = self.state
            if s.steps == s.budget:
                self.finish(3, (0, 0)); break
            frame = s.frames[-1]
            fn = self.continuation[frame.function]
            if frame.pc == len(fn.code):
                self.finish(2, (0, 4)); break
            op, a, b, c, d = fn.code[frame.pc]
            s.steps += 1
            s.frames[-1] = replace(frame, pc=frame.pc + 1)
            local = frame.locals
            produced = None
            try:
                if op == 0: produced = (0, b)
                elif op == 1: produced = local[b]
                elif op == 2: produced = (0, wrap(self.integer(local[b]) + self.integer(local[c])))
                elif op == 3: produced = (0, int(local[b] == local[c]))
                elif op == 4: produced = self.allocate(1, (local[b], local[c]))
                elif op == 5: produced = self.allocate(2, (local[b],))
                elif op == 6: produced = self.field(local[b], c)
                elif op == 7: self.store(local[a], b, local[c])
                elif op == 8: produced = s.globals[b]
                elif op == 9: s.globals[a] = local[b]
                elif op == 10: s.emissions.append(self.integer(local[a]))
                elif op == 11: s.frames[-1] = replace(s.frames[-1], pc=a)
                elif op == 12:
                    if self.integer(local[a]) != 0: s.frames[-1] = replace(s.frames[-1], pc=b)
                elif op == 13:
                    args = local[c:c+d]
                    if len(s.frames) == 16: raise RuntimeFailure(3)
                    values = [*args, *((0, 0) for _ in range(self.continuation[b].registers - d))]
                    s.frames.append(Frame(b, 0, a, tuple(values), ()))
                elif op == 14:
                    content = local[a]
                    s.frames.pop()
                    if not s.frames: self.finish(0, content)
                    else:
                        caller = s.frames[-1]
                        values = list(caller.locals); values[frame.destination] = content
                        s.frames[-1] = replace(caller, locals=tuple(values))
                elif op == 15: s.frames[-1] = replace(s.frames[-1], handlers=(*frame.handlers, (a, b)))
                elif op == 16: s.frames[-1] = replace(s.frames[-1], handlers=frame.handlers[:-1])
                elif op == 17: self.thrown(local[a])
                else: raise Invalid("legacy opcode")
                if produced is not None:
                    current = s.frames[-1]
                    values = list(current.locals); values[a] = produced
                    s.frames[-1] = replace(current, locals=tuple(values))
            except RuntimeFailure as failure:
                self.finish(2, (0, failure.code))
        return self.observable()

    def observable(self):
        names, queue = {}, []
        def renamed(item):
            tag, payload = item
            if tag:
                if payload not in names:
                    names[payload] = len(names); queue.append(payload)
                return tag, names[payload]
            return item
        result = renamed(self.result)
        globals_ = [renamed(v) for v in self.state.globals]
        records = []
        for identity in queue:
            kind, fields_ = self.state.heap[identity]
            records.append((kind, tuple(renamed(v) for v in fields_)))
        tokens = [self.status, self.state.steps, *result, len(self.state.emissions), *self.state.emissions, len(globals_), *(x for v in globals_ for x in v), len(records)]
        for kind, fields_ in records:
            tokens.extend([kind, *(x for v in fields_ for x in v)])
        return ' '.join(map(str, tokens))


def wrap(number):
    return ((number + (1 << 31)) % (1 << 32)) - (1 << 31)


def eval_source(expr, registers, entry, late):
    kind, x, y = expr
    return (0, x) if kind == 0 else registers[x] if kind == 1 else entry[x][y] if kind == 2 else (0, late[x])


def run_trace(t, state, late):
    machine = LogicalMachine(state, t.continuation)
    s = machine.state
    entry = tuple(f.locals for f in s.frames)
    registers = {dest: eval_source(expr, {}, entry, late) for dest, expr, _ in t.bindings}
    pc = 0
    while machine.status is None:
        if s.steps == s.budget:
            machine.finish(3, (0, 0)); break
        if pc == len(t.code):
            machine.finish(2, (0, 4)); break
        op, a, b, c, d = t.code[pc]
        pc += 1
        if op != 12: s.steps += 1
        produced, exit_index, pending = None, None, None
        try:
            if op == 0: produced = (0, b)
            elif op == 1: produced = registers[b]
            elif op == 2: produced = (0, wrap(machine.integer(registers[b]) + machine.integer(registers[c])))
            elif op == 3: produced = (0, int(registers[b] == registers[c]))
            elif op in (4, 16): produced = machine.allocate(1, (registers[b], registers[c]))
            elif op in (5, 17): produced = machine.allocate(2, (registers[b],))
            elif op == 6: produced = machine.field(registers[b], c)
            elif op == 7: machine.store(registers[a], b, registers[c])
            elif op == 8: produced = s.globals[b]
            elif op == 9: s.globals[a] = registers[b]
            elif op == 10: s.emissions.append(machine.integer(registers[a]))
            elif op == 11:
                if (machine.integer(registers[a]) != 0) != bool(b): exit_index = c
            elif op == 12: exit_index = a
            elif op == 13: machine.finish(0, registers[a])
            elif op == 14:
                registers = {dest: eval_source(expr, registers, entry, late) for dest, _, expr in t.bindings}
                pc = 0
            elif op == 15: pass
            elif op == 18:
                if registers[a][0] != b: exit_index = c
            elif op == 19: pending, exit_index = registers[a], b
            elif op == 20:
                if int(registers[a] == registers[b]) != c: exit_index = d
            elif op == 21: machine.finish(2, (0, a))
            else: raise Invalid("trace opcode")
            if produced is not None: registers[a] = produced
            if exit_index is not None:
                mapped = [replace(f, locals=tuple(eval_source(v, registers, entry, late) for v in f.locals)) for f in t.maps[exit_index]]
                if sum(len(f.handlers) for f in mapped) > s.steps:
                    raise Invalid("exit-map causal history")
                s.frames = mapped
                s.pending, s.thrown = (0, (0, 0)) if pending is None else (1, pending)
                return machine.run()
        except RuntimeFailure as failure:
            machine.finish(2, (0, failure.code))
    return machine.observable()


def compilation_error(p, desc):
    """Symbolic substitution validates path/shape and counts required SSA imports.

    No Trace, exit map or virtual descriptor is generated by this validator.
    """
    funcs = p[2]
    symbolic = [replace(f, locals=tuple((2, i, j) for j in range(len(f.locals)))) for i, f in enumerate(desc.entry)]
    for f, local, late in desc.late_bindings:
        values = list(symbolic[f].locals); values[local] = (3, late, 0)
        symbolic[f] = replace(symbolic[f], locals=tuple(values))
    original = copy.deepcopy(symbolic)
    name_count = len(desc.loop_slots)
    for name, (f, local) in enumerate(desc.loop_slots):
        values = list(symbolic[f].locals); values[local] = (1, name, 0)
        symbolic[f] = replace(symbolic[f], locals=tuple(values))
    imports = {}
    def operand(expr):
        nonlocal name_count
        if expr[0] != 1 and expr not in imports:
            imports[expr] = name_count; name_count += 1
    terminal = False
    last_instruction = None
    for position, (branch, allocation) in enumerate(desc.path):
        if terminal or not symbolic: return 1
        frame = symbolic[-1]
        code = funcs[frame.function].code
        if not 0 <= frame.pc < len(code): return 1
        op, a, b, c, d = code[frame.pc]
        last_instruction = (op, a, frame.function)
        if (op == 12 and allocation != 0) or (op in (4, 5) and branch != 0) or (op not in (4, 5, 12) and (branch != 0 or allocation != 0)):
            return 1
        symbolic[-1] = replace(frame, pc=frame.pc + 1)
        local = frame.locals
        result = None
        if op == 0: result = (0, b, 0)
        elif op == 1: result = local[b]
        elif op in (2, 3, 4):
            operand(local[b]); operand(local[c]); result = (1, name_count, 0); name_count += 1
        elif op in (5, 6):
            operand(local[b]); result = (1, name_count, 0); name_count += 1
        elif op == 7: operand(local[a]); operand(local[c])
        elif op == 8: result = (1, name_count, 0); name_count += 1
        elif op == 9: operand(local[b])
        elif op == 10: operand(local[a])
        elif op == 11: symbolic[-1] = replace(symbolic[-1], pc=a)
        elif op == 12:
            operand(local[a])
            if branch: symbolic[-1] = replace(symbolic[-1], pc=b)
        elif op == 13:
            if len(symbolic) == 16: terminal = True
            else:
                args = local[c:c+d]
                symbolic.append(Frame(b, 0, a, (*args, *((0, 0, 0) for _ in range(funcs[b].registers - d))), ()))
        elif op == 14:
            if len(symbolic) == 1: operand(local[a]); terminal = True
            else:
                symbolic.pop(); caller = symbolic[-1]; values = list(caller.locals); values[frame.destination] = local[a]
                symbolic[-1] = replace(caller, locals=tuple(values))
        elif op == 15: symbolic[-1] = replace(symbolic[-1], handlers=(*frame.handlers, (a, b)))
        elif op == 16: symbolic[-1] = replace(symbolic[-1], handlers=frame.handlers[:-1])
        elif op == 17: operand(local[a]); terminal = True
        if result is not None:
            values = list(symbolic[-1].locals); values[a] = result
            symbolic[-1] = replace(symbolic[-1], locals=tuple(values))
        if desc.end and position == len(desc.path) - 1 and op == 11:
            terminal = True
    body_count = len(desc.path) + int(not terminal and not desc.end)
    if name_count > 32: return 2
    if body_count > 128: return 3
    if desc.end:
        if last_instruction != (11, desc.entry[-1].pc, desc.entry[-1].function): return 4
        if len(symbolic) != len(original): return 4
        for i, (current, before) in enumerate(zip(symbolic, original)):
            if (current.function, current.pc, current.destination, current.handlers) != (before.function, before.pc, before.destination, before.handlers): return 4
            for j, expr in enumerate(current.locals):
                if (i, j) not in desc.loop_slots and expr != before.locals[j]: return 4
    return None


def derive(line):
    mode, data = parse_packet(line)
    if mode == 0:
        budget, globals_, funcs, args = data
        locals_ = tuple((0, x) for x in args) + ((0, 0),) * (funcs[0].registers - len(args))
        state = State(budget, 0, 0, 0, (0, 0), [], [(0, x) for x in globals_], [], [Frame(0, 0, 0, locals_, ())])
        return {"mode": mode, "observables": [LogicalMachine(state, funcs).run()]}
    if mode in (1, 4):
        p, desc, state, late_a, late_b = data
        error = compilation_error(p, desc)
        if error is not None: return {"mode": mode, "compile_error": error}
        observables = []
        for late in [late_a] if mode == 1 else [late_a, late_b]:
            copied = copy.deepcopy(state)
            for f, local, index in desc.late_bindings:
                frame = copied.frames[f]; values = list(frame.locals); values[local] = (0, late[index])
                copied.frames[f] = replace(frame, locals=tuple(values))
            observables.append(LogicalMachine(copied, p[2]).run())
        return {"mode": mode, "observables": observables}
    if mode == 2:
        return {"mode": mode, "observables": [run_trace(*data)]}
    state, funcs = data
    return {"mode": mode, "observables": [LogicalMachine(state, funcs).run()]}


def main():
    here = Path(__file__).resolve().parent
    manual = json.loads((here / "manual-witnesses.json").read_text())
    manual_rows = []
    for case in manual:
        answer = derive(case["input"])
        expected = [case["expected_observable"]] if "expected_observable" in case else [case["expected_observable_a"], case["expected_observable_b"]]
        manual_rows.append({"id": case["id"], "answer": answer, "hand_expected": expected, "match": answer.get("observables") == expected})
    (here / "manual-comparison-first.json").write_text(json.dumps(manual_rows, indent=2) + "\n")
    assert all(c["match"] for c in manual_rows), "manual disagreement retained"
    proposal_path = here.parent / "trace-feature/input-proposal.json"
    proposal = json.loads(proposal_path.read_text())
    rows = [{**case, **derive(case["input"])} for case in [*proposal["hidden"], *proposal["public"]]]
    result = {"status": "INDEPENDENT_OBSERVABLE_ANSWER_HOLD", "feature_gold_read": False,
              "proposal_sha256": hashlib.sha256(proposal_path.read_bytes()).hexdigest(),
              "oracle_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "rows": rows}
    (here / "answers-first.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"manual_match": len(manual_rows), "cases": len(rows), "compile_errors": sum("compile_error" in r for r in rows)}))


if __name__ == "__main__":
    main()
