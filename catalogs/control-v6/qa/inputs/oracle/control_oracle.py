"""Evaluator-only v6 oracle: immutable control frames, lexical locations and IR activations.

Authored from the semantic contract, independently of the native flat-array gold.
AST and IR execution deliberately share the value/apply/wind kernel; they are not
claimed to be independent semantic implementations. The canonical compiler uses
recursive lexical analysis and declarative capture sets, not native codegen tasks.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Value:
    kind: str
    data: tuple = ()
    size: int = 1


UNIT = Value("U")


@dataclass(frozen=True)
class Cell:
    identity: int


@dataclass(frozen=True)
class Frame:
    kind: str
    data: tuple
    parent: Frame | None


@dataclass(frozen=True)
class Wind:
    identity: int
    before: Value
    after: Value


@dataclass(frozen=True)
class Activation:
    function: int
    pc: int
    locals: tuple
    captures: tuple
    operands: tuple = ()


@dataclass(frozen=True)
class Function:
    source: int
    parameter: int
    locals: tuple[int, ...]
    captures: tuple[int, ...]
    code: tuple[tuple[int, int], ...]


@dataclass(frozen=True)
class IR:
    nodes: int
    fuel: int
    binders: dict[int, tuple[int, bool]]
    functions: tuple[Function, ...]


class SourceFailure(Exception):
    pass


class IRFailure(Exception):
    pass


def render(value):
    if value.kind == "P":
        return "P " + render(value.data[0]) + " " + render(value.data[1])
    if value.kind == "U":
        return "U"
    return value.kind + " " + str(value.data[0])


def parse_program(program):
    tokens = [int(t) for t in program.split()]
    n, fuel = tokens[:2]
    assert 1 <= n <= 48 and 0 <= fuel <= 300 and len(tokens) == 2 + 5 * n
    return tuple(tuple(tokens[2 + 5*i:7 + 5*i]) for i in range(n)), fuel


def parse_inputs(packet):
    tokens = tuple(map(int, packet.split()))
    assert tokens and 0 <= tokens[0] <= 8 and len(tokens) == tokens[0] + 1
    assert all(-1000 <= value <= 1000 for value in tokens[1:])
    return tokens[1:]


def split_program_packet(line):
    parts = line.split()
    length = 2 + 5 * int(parts[0])
    return " ".join(parts[:length]), " ".join(parts[length:])


def parse_ir(text):
    try:
        encoded = text.encode("utf8")
    except UnicodeEncodeError:
        raise IRFailure("TOKEN") from None
    if len(encoded) > 16384:
        raise IRFailure("SIZE")
    if any(c not in "0123456789- \t\r\n" for c in text):
        raise IRFailure("TOKEN")
    pieces = text.split()
    if len(pieces) > 8192:
        raise IRFailure("SIZE")
    if any(re.fullmatch(r"-?[0-9]{1,10}", p) is None for p in pieces):
        raise IRFailure("TOKEN")
    tokens = list(map(int, pieces))
    if any(abs(t) > 1000000000 for t in tokens):
        raise IRFailure("TOKEN")
    cursor = 0

    def take():
        nonlocal cursor
        if cursor == len(tokens):
            raise IRFailure("LENGTH")
        value = tokens[cursor]
        cursor += 1
        return value

    version, n, fuel, bcount, fcount = (take() for _ in range(5))
    if version != 2 or not 1 <= n <= 48 or not 0 <= fuel <= 300 or not 0 <= bcount <= 3*n or not 1 <= fcount <= n+1:
        raise IRFailure("HEADER")
    binders = {}
    for _ in range(bcount):
        identity, owner, boxed = take(), take(), take()
        if not 0 <= identity < 3*n or identity in binders or (binders and identity <= max(binders)) or not 0 <= owner < fcount or boxed not in (0, 1):
            raise IRFailure("BINDER")
        binders[identity] = owner, bool(boxed)
    functions = []
    local_total = capture_total = instruction_total = 0
    for fi in range(fcount):
        source, parameter, count = take(), take(), take()
        if count < 0 or count > bcount or local_total + count > 8192:
            raise IRFailure("FUNCTION")
        locals_ = tuple(take() for _ in range(count))
        local_total += count
        count = take()
        if count < 0 or count > bcount or capture_total + count > 8192:
            raise IRFailure("FUNCTION")
        captures = tuple(take() for _ in range(count))
        capture_total += count
        count = take()
        if not 1 <= count <= 4096 or instruction_total + count > 4096:
            raise IRFailure("FUNCTION")
        code = tuple((take(), take()) for _ in range(count))
        instruction_total += count
        if fi == 0:
            if source != -1 or parameter != -1 or captures:
                raise IRFailure("FUNCTION")
        elif not 0 <= source < n or (fi > 1 and source <= functions[-1].source) or parameter != 3*source or parameter not in locals_:
            raise IRFailure("FUNCTION")
        if tuple(sorted(set(locals_))) != locals_ or set(locals_) != {b for b, (owner, _) in binders.items() if owner == fi}:
            raise IRFailure("FUNCTION")
        if tuple(sorted(set(captures))) != captures or any(b not in binders or binders[b][0] == fi for b in captures):
            raise IRFailure("FUNCTION")
        if code[-1] != (30, 0):
            raise IRFailure("FUNCTION")
        for op, arg in code:
            if not 0 <= op <= 35:
                raise IRFailure("OPCODE")
            valid = True
            if op == 0: valid = 0 <= arg < n
            elif op == 1: valid = -1000 <= arg <= 1000
            elif op == 2: valid = arg in (0, 1)
            elif op in (4, 8, 9, 31):
                valid = 0 <= arg < len(locals_)
                if valid and op in (9, 31): valid = binders[locals_[arg]][1]
            elif op in (5, 10):
                valid = 0 <= arg < len(captures)
                if valid and op == 10: valid = binders[captures[arg]][1]
            elif op == 12: valid = 1 <= arg < fcount
            elif op in (20, 21): valid = 0 <= arg < len(code)
            elif op == 34: valid = 0 <= arg <= 7
            else: valid = arg == 0
            if not valid: raise IRFailure("OPERAND")
        functions.append(Function(source, parameter, locals_, captures, code))
    if cursor != len(tokens):
        raise IRFailure("LENGTH")
    return IR(n, fuel, binders, tuple(functions))


class Machine:
    """Persistent semantic continuations; mutable stores are explicitly outside them."""
    def __init__(self, fuel, inputs, nodes=(), ir=None):
        self.fuel, self.inputs, self.nodes, self.ir = fuel, inputs, nodes, ir
        self.cells, self.heap, self.trace = {}, [], []
        self.winds = ()
        self.k_count = self.w_count = 0
        self.value_count = 1
        self.capture_slots = self.dispatches = 0
        self.snapshot_frames = self.snapshot_locals = self.snapshot_operands = self.snapshot_winds = 0
        self.events = []

    def charge(self, event):
        if self.fuel == 0:
            raise SourceFailure("FUEL")
        self.fuel -= 1
        self.events.append(event)

    def value(self, kind, data=(), size=1):
        if self.value_count >= 131072:
            raise IRFailure("RESOURCE")
        self.value_count += 1
        return Value(kind, tuple(data), size)

    def cell(self, value=None):
        if self.value_count >= 131072:
            raise IRFailure("RESOURCE")
        self.value_count += 1
        cell = Cell(len(self.cells))
        self.cells[cell.identity] = value
        return cell

    def ordinary(self, value):
        if not isinstance(value, Value):
            raise IRFailure("STORAGE")
        return value

    def read_cell(self, cell):
        if not isinstance(cell, Cell) or self.cells.get(cell.identity) is None:
            raise IRFailure("STORAGE")
        return self.cells[cell.identity]

    def lookup(self, environment, name):
        for key, cell in reversed(environment):
            if key == name: return cell
        raise SourceFailure("UNBOUND")

    def capture(self, continuation):
        self.charge("CAPTURE")
        frames = locals_ = operands = 0
        current = continuation
        while current is not None:
            frames += 1
            if current.kind == "ir":
                activation = current.data[0]
                locals_ += len(activation.locals)
                operands += len(activation.operands)
            current = current.parent
        self.snapshot_frames += frames
        self.snapshot_locals += locals_
        self.snapshot_operands += operands
        self.snapshot_winds += len(self.winds)
        if self.k_count >= 1024 or self.snapshot_frames > 131072 or self.snapshot_locals > 8388608 or self.snapshot_operands > 2097152 or self.snapshot_winds > 131072:
            raise IRFailure("RESOURCE")
        value = self.value("K", (self.k_count, continuation, self.winds))
        self.k_count += 1
        return value

    def begin_wind(self, before, body, after, continuation):
        self.charge("WIND_ALLOC")
        if self.w_count >= 1024:
            raise IRFailure("RESOURCE")
        wind = Wind(self.w_count, before, after)
        self.w_count += 1
        return "apply", (before, UNIT, Frame("wind-before", (wind, body), continuation))

    def apply(self, callee, argument, continuation):
        self.ordinary(callee); self.ordinary(argument)
        self.charge("APPLY")
        if callee.kind == "K":
            return "transfer", (callee, argument)
        if callee.kind != "C":
            raise SourceFailure("TYPE")
        self.charge("PARAMETER")
        if callee.data[1] == "ast":
            _, _, parameter, body, environment = callee.data
            location = self.cell(argument)
            return "eval", (body, environment + ((parameter, location),), continuation)
        _, _, function, captures = callee.data
        descriptor = self.ir.functions[function]
        locals_ = [None] * len(descriptor.locals)
        slot = descriptor.locals.index(descriptor.parameter)
        locals_[slot] = self.cell(argument) if self.ir.binders[descriptor.parameter][1] else argument
        return "ir", (Activation(function, 0, tuple(locals_), captures), continuation)

    def transfer(self, target, argument):
        _, continuation, destination = target.data
        common = 0
        while common < min(len(self.winds), len(destination)) and self.winds[common].identity == destination[common].identity:
            common += 1
        if common < len(self.winds):
            leaving = self.winds[-1]
            self.winds = self.winds[:-1]
            return "apply", (leaving.after, UNIT, Frame("transfer-after", (target, argument), None))
        if common < len(destination):
            entering = destination[common]
            return "apply", (entering.before, UNIT, Frame("transfer-before", (entering, target, argument), None))
        self.charge("TRANSFER_COMMIT")
        return "return", (argument, continuation)

    def unary(self, operation, value):
        self.ordinary(value)
        if operation in (10, 11):
            if value.kind != "P": raise SourceFailure("TYPE")
            return value.data[operation - 10]
        if operation == 12:
            if len(self.heap) == 32: raise SourceFailure("HEAP")
            self.heap.append(value)
            return self.value("R", (len(self.heap)-1,))
        if operation == 13:
            if value.kind != "R": raise SourceFailure("TYPE")
            return self.heap[value.data[0]]
        if operation == 17:
            self.charge("EMIT")
            self.trace.append(value)
            return value
        if value.kind != "B": raise SourceFailure("TYPE")
        return self.value("B", (1-value.data[0],))

    def binary(self, operation, left, right):
        self.ordinary(left); self.ordinary(right)
        if operation == 9:
            size = 1 + left.size + right.size
            if size > 63: raise SourceFailure("VALUE")
            return self.value("P", (left, right), size)
        if operation == 14:
            if left.kind != "R": raise SourceFailure("TYPE")
            self.heap[left.data[0]] = right
            return UNIT
        if left.kind != "I" or right.kind != "I": raise SourceFailure("TYPE")
        a, b = left.data[0], right.data[0]
        if operation in (21, 22):
            return self.value("B", (int(a < b if operation == 21 else a == b),))
        return self.value("I", (max(-1000, min(1000, a+b if operation == 18 else a-b if operation == 19 else a*b)),))

    def evaluate(self, index, environment, continuation):
        self.charge("AST")
        operation, payload, a, b, c = self.nodes[index]
        if operation in (0, 1): return "return", (self.value("I" if operation == 0 else "B", (payload,)), continuation)
        if operation == 2: return "return", (UNIT, continuation)
        if operation == 3: return "return", (self.read_cell(self.lookup(environment, payload)), continuation)
        if operation == 4: return "return", (self.value("C", (index, "ast", payload, a, environment)), continuation)
        if operation == 26:
            if payload >= len(self.inputs): raise SourceFailure("INPUT")
            return "return", (self.value("I", (self.inputs[payload],)), continuation)
        if operation == 8:
            self.charge("REC_BIND"); first = self.cell()
            self.charge("REC_BIND"); second = self.cell()
            scope = environment + ((payload % 8, first), (payload // 8, second))
            return "eval", (a, scope, Frame("rec-first", (first, second, b, c, scope), continuation))
        if operation == 6: frame = Frame("let", (payload, b, environment), continuation)
        elif operation == 7: frame = Frame("assign", (payload, environment), continuation)
        elif operation == 15: frame = Frame("if", (b, c, environment), continuation)
        elif operation == 16: frame = Frame("seq", (b, environment), continuation)
        elif operation == 24: frame = Frame("callcc", (), continuation)
        elif operation == 25: frame = Frame("wind-operand", ((), (b, c), environment), continuation)
        elif operation in (10, 11, 12, 13, 17, 23): frame = Frame("unary", (operation,), continuation)
        else: frame = Frame("binary-left", (operation, b, environment), continuation)
        return "eval", (a, environment, frame)

    def returned(self, value, frame):
        self.ordinary(value)
        if frame is None: return "done", (value,)
        tag, data, tail = frame.kind, frame.data, frame.parent
        if tag == "ir":
            activation = data[0]
            return "ir", (replace(activation, operands=activation.operands+(value,)), tail)
        if tag == "unary": return "return", (self.unary(data[0], value), tail)
        if tag == "binary-left":
            operation, right, environment = data
            return "eval", (right, environment, Frame("binary-right", (operation, value), tail))
        if tag == "binary-right":
            operation, left = data
            return self.apply(left, value, tail) if operation == 5 else ("return", (self.binary(operation, left, value), tail))
        if tag == "let":
            name, body, environment = data
            self.charge("LET_BIND")
            return "eval", (body, environment+((name, self.cell(value)),), tail)
        if tag == "assign":
            self.cells[self.lookup(data[1], data[0]).identity] = value
            return "return", (UNIT, tail)
        if tag == "rec-first":
            first, second, right, body, environment = data
            self.cells[first.identity] = value
            return "eval", (right, environment, Frame("rec-second", (second, body, environment), tail))
        if tag == "rec-second":
            cell, body, environment = data
            self.cells[cell.identity] = value
            return "eval", (body, environment, tail)
        if tag == "seq": return "eval", (*data, tail)
        if tag == "if":
            if value.kind != "B": raise SourceFailure("TYPE")
            return "eval", (data[0] if value.data[0] else data[1], data[2], tail)
        if tag == "callcc": return self.apply(value, self.capture(tail), tail)
        if tag == "wind-operand":
            previous, remaining, environment = data
            values = previous+(value,)
            if remaining:
                return "eval", (remaining[0], environment, Frame(tag, (values, remaining[1:], environment), tail))
            return self.begin_wind(*values, tail)
        if tag == "wind-before":
            wind, body = data
            self.winds += (wind,)
            return "apply", (body, UNIT, Frame("wind-body", (wind,), tail))
        if tag == "wind-body":
            wind = data[0]
            if not self.winds or self.winds[-1].identity != wind.identity: raise IRFailure("STORAGE")
            self.winds = self.winds[:-1]
            return "apply", (wind.after, UNIT, Frame("wind-after", (value,), tail))
        if tag == "wind-after": return "return", (data[0], tail)
        if tag == "transfer-after": return "transfer", data
        if tag == "transfer-before":
            wind, target, argument = data
            self.winds += (wind,)
            return "transfer", (target, argument)
        raise AssertionError(tag)

    def ir_step(self, activation, continuation):
        self.dispatches += 1
        if self.dispatches > 4000000: raise IRFailure("GUARD")
        descriptor = self.ir.functions[activation.function]
        if not 0 <= activation.pc < len(descriptor.code): raise IRFailure("FUNCTION")
        op, arg = descriptor.code[activation.pc]
        next_ = replace(activation, pc=activation.pc+1)
        stack = activation.operands

        def pop(number):
            if len(stack) < number: raise IRFailure("STACK")
            return stack[-number:] if number else ()

        def proceed(stack_=stack, locals_=activation.locals):
            return "ir", (replace(next_, operands=stack_, locals=locals_), continuation)

        def pushed(value, consumed=0):
            return proceed((stack[:-consumed] if consumed else stack)+(value,))

        if op == 0: self.charge("AST"); return proceed()
        if op in (1, 2): return pushed(self.value("I" if op == 1 else "B", (arg,)))
        if op == 3: return pushed(UNIT)
        if op in (4, 5):
            value = (activation.locals if op == 4 else activation.captures)[arg]
            if value is None: raise IRFailure("STORAGE")
            return pushed(value)
        if op == 6: return pushed(self.read_cell(pop(1)[0]), 1)
        if op == 7: return pushed(self.cell(self.ordinary(pop(1)[0])), 1)
        if op == 8:
            value = pop(1)[0]
            if isinstance(value, Cell) != self.ir.binders[descriptor.locals[arg]][1]: raise IRFailure("STORAGE")
            local = list(activation.locals); local[arg] = value
            return proceed(stack[:-1], tuple(local))
        if op in (9, 10):
            value = self.ordinary(pop(1)[0]); target = (activation.locals if op == 9 else activation.captures)[arg]
            if not isinstance(target, Cell): raise IRFailure("STORAGE")
            self.cells[target.identity] = value
            return proceed(stack[:-1])
        if op == 11: raise SourceFailure("UNBOUND")
        if op == 12:
            function = self.ir.functions[arg]
            captures = pop(len(function.captures))
            for value, binder in zip(captures, function.captures):
                if isinstance(value, Cell) != self.ir.binders[binder][1]: raise IRFailure("STORAGE")
            self.capture_slots += len(captures)
            if self.capture_slots > 8192: raise IRFailure("RESOURCE")
            return pushed(self.value("C", (function.source, "ir", arg, captures)), len(captures))
        if op == 13:
            callee, argument = pop(2)
            return self.apply(callee, argument, Frame("ir", (replace(next_, operands=stack[:-2]),), continuation))
        if op in (14, 19, 24, 25, 26, 27, 28):
            left, right = pop(2)
            source = {14: 9, 19: 14, 24: 18, 25: 19, 26: 20, 27: 21, 28: 22}[op]
            return pushed(self.binary(source, left, right), 2)
        if op in (15, 16, 17, 18, 23, 29):
            return pushed(self.unary({15: 10, 16: 11, 17: 12, 18: 13, 23: 17, 29: 23}[op], pop(1)[0]), 1)
        if op == 20:
            value = self.ordinary(pop(1)[0])
            if value.kind != "B": raise SourceFailure("TYPE")
            next_ = replace(next_, pc=next_.pc if value.data[0] else arg)
            return proceed(stack[:-1])
        if op == 21:
            if arg == activation.pc: raise IRFailure("GUARD")
            return "ir", (replace(activation, pc=arg), continuation)
        if op == 22: pop(1); return proceed(stack[:-1])
        if op == 30:
            if len(stack) != 1: raise IRFailure("STACK")
            return "return", (self.ordinary(stack[0]), continuation)
        if op == 31:
            self.charge("REC_BIND"); local = list(activation.locals); local[arg] = self.cell()
            return proceed(locals_=tuple(local))
        if op == 32:
            procedure = self.ordinary(pop(1)[0])
            target = Frame("ir", (replace(next_, operands=stack[:-1]),), continuation)
            return self.apply(procedure, self.capture(target), target)
        if op == 33:
            before, body, after = pop(3)
            self.ordinary(before); self.ordinary(body); self.ordinary(after)
            return self.begin_wind(before, body, after, Frame("ir", (replace(next_, operands=stack[:-3]),), continuation))
        if op == 34:
            if arg >= len(self.inputs): raise SourceFailure("INPUT")
            return pushed(self.value("I", (self.inputs[arg],)))
        if op == 35: self.charge("LET_BIND"); return proceed()
        raise AssertionError(op)

    def check_active(self, action):
        kind, data = action
        current = data[-1] if kind in ("eval", "ir", "apply") else data[1] if kind == "return" else None
        frames = 1 if kind == "ir" else 0
        locals_ = len(data[0].locals) if kind == "ir" else 0
        operands = len(data[0].operands) if kind == "ir" else 0
        while isinstance(current, Frame):
            frames += 1
            if current.kind == "ir":
                activation = current.data[0]; locals_ += len(activation.locals); operands += len(activation.operands)
            current = current.parent
        if frames > 1024 or locals_ > 65536 or operands > 8192 or len(self.winds) > 1024:
            raise IRFailure("RESOURCE")

    def run(self, action):
        try:
            while action[0] != "done":
                self.check_active(action)
                kind, data = action
                if kind == "eval": action = self.evaluate(*data)
                elif kind == "return": action = self.returned(*data)
                elif kind == "apply": action = self.apply(*data)
                elif kind == "transfer": action = self.transfer(*data)
                elif kind == "ir": action = self.ir_step(*data)
                else: raise AssertionError(kind)
            prefix = "OK " + render(action[1][0])
        except SourceFailure as failure:
            prefix = "ERROR " + str(failure)
        output = [prefix, "F", str(self.fuel), "T", str(len(self.trace))]
        output.extend(render(value) for value in self.trace)
        output += ["H", str(len(self.heap))]
        for identity, value in enumerate(self.heap): output += [str(identity), render(value)]
        output += ["K", str(self.k_count), "W", str(self.w_count), "A", str(len(self.winds))]
        output.extend(str(w.identity) for w in self.winds)
        return " ".join(output)


def solve_control(line):
    program, packet = split_program_packet(line)
    nodes, fuel = parse_program(program)
    machine = Machine(fuel, parse_inputs(packet), nodes)
    return machine.run(("eval", (len(nodes)-1, (), None)))


def run_control_ir(ir, packet):
    try:
        parsed = parse_ir(ir)
        machine = Machine(parsed.fuel, parse_inputs(packet), ir=parsed)
        root = parsed.functions[0]
        return machine.run(("ir", (Activation(0, 0, (None,)*len(root.locals), ()), None)))
    except IRFailure as failure:
        return "IR_ERROR " + str(failure)


def compile_control(program):
    nodes, fuel = parse_program(program)
    lambdas = [index for index, node in enumerate(nodes) if node[0] == 4]
    functions = [-1] + lambdas
    function_id = {node: index for index, node in enumerate(functions)}
    owner, resolved, assigned, recursive = {}, {}, set(), set()
    children = {index: [] for index in range(len(functions))}
    direct = {index: set() for index in range(len(functions))}

    def walk(index, environment, fi):
        operation, payload, a, b, c = nodes[index]
        if operation in (3, 7):
            binding = environment.get(payload)
            resolved[index] = binding
            if binding is not None:
                if owner[binding] != fi: direct[fi].add(binding)
                if operation == 7: assigned.add(binding)
            if operation == 7: walk(a, environment, fi)
        elif operation == 4:
            child = function_id[index]; binding = 3*index
            children[fi].append(child); owner[binding] = child
            walk(a, {**environment, payload: binding}, child)
        elif operation == 6:
            walk(a, environment, fi); binding = 3*index; owner[binding] = fi
            walk(b, {**environment, payload: binding}, fi)
        elif operation == 8:
            first, second = 3*index+1, 3*index+2
            owner[first] = owner[second] = fi; recursive.update((first, second))
            scope = {**environment, payload % 8: first, payload // 8: second}
            for child in (a, b, c): walk(child, scope, fi)
        else:
            for child in (a, b, c):
                if child >= 0: walk(child, environment, fi)

    walk(len(nodes)-1, {}, 0)
    captures = {}

    def free(fi):
        needed = set(direct[fi])
        for child in children[fi]: needed.update(binding for binding in free(child) if owner[binding] != fi)
        captures[fi] = sorted(needed)
        return needed

    free(0)
    boxed = assigned | recursive
    locals_ = {fi: sorted(b for b in owner if owner[b] == fi) for fi in range(len(functions))}
    codes = {}
    for fi, source in enumerate(functions):
        code = []

        def emit(op, arg=0):
            code.append((op, arg)); return len(code)-1

        def raw(binding):
            emit(4, locals_[fi].index(binding)) if owner[binding] == fi else emit(5, captures[fi].index(binding))

        def expr(index):
            operation, payload, a, b, c = nodes[index]
            emit(0, index)
            if operation in (0, 1): emit(1+operation, payload)
            elif operation == 2: emit(3)
            elif operation == 3:
                binding = resolved[index]
                if binding is None: emit(11)
                else:
                    raw(binding)
                    if binding in boxed: emit(6)
            elif operation == 4:
                child = function_id[index]
                for binding in captures[child]: raw(binding)
                emit(12, child)
            elif operation == 6:
                expr(a); emit(35)
                if 3*index in boxed: emit(7)
                emit(8, locals_[fi].index(3*index)); expr(b)
            elif operation == 7:
                expr(a); binding = resolved[index]
                if binding is None: emit(11)
                else:
                    emit(9, locals_[fi].index(binding)) if owner[binding] == fi else emit(10, captures[fi].index(binding))
                    emit(3)
            elif operation == 8:
                first, second = 3*index+1, 3*index+2
                emit(31, locals_[fi].index(first)); emit(31, locals_[fi].index(second))
                expr(a); emit(9, locals_[fi].index(first)); expr(b); emit(9, locals_[fi].index(second)); expr(c)
            elif operation == 15:
                expr(a); branch = emit(20); expr(b); jump = emit(21)
                code[branch] = 20, len(code); expr(c); code[jump] = 21, len(code)
            elif operation == 16: expr(a); emit(22); expr(b)
            elif operation == 24: expr(a); emit(32)
            elif operation == 25: expr(a); expr(b); expr(c); emit(33)
            elif operation == 26: emit(34, payload)
            elif operation in (10, 11, 12, 13, 17, 23):
                expr(a); emit({10:15, 11:16, 12:17, 13:18, 17:23, 23:29}[operation])
            else:
                expr(a); expr(b); emit({5:13, 9:14, 14:19, 18:24, 19:25, 20:26, 21:27, 22:28}[operation])

        expr(len(nodes)-1 if fi == 0 else nodes[source][2]); emit(30)
        codes[fi] = code
    tokens = [2, len(nodes), fuel, len(owner), len(functions)]
    for binding in sorted(owner): tokens += [binding, owner[binding], int(binding in boxed)]
    for fi, source in enumerate(functions):
        tokens += [source, -1 if fi == 0 else 3*source, len(locals_[fi]), *locals_[fi], len(captures[fi]), *captures[fi], len(codes[fi])]
        for op, arg in codes[fi]: tokens += [op, arg]
    return " ".join(map(str, tokens))


def oracle(line):
    """New-mode dispatcher; old-mode expectations remain in the frozen v5 oracle."""
    mode, remainder = line.split(" ", 1)
    if mode == "2": return solve_control(remainder)
    if mode in ("3", "5"):
        program, packets = split_program_packet(remainder)
        ir = compile_control(program)
        if mode == "3":
            observed = run_control_ir(ir, packets)
            return observed if observed.startswith("IR_ERROR ") else "IR " + ir + " RUN " + observed
        pieces = packets.split(); first_length = int(pieces[0])+1
        first = run_control_ir(ir, " ".join(pieces[:first_length]))
        second = run_control_ir(ir, " ".join(pieces[first_length:]))
        if first.startswith("IR_ERROR "): return first
        if second.startswith("IR_ERROR "): return second
        return "IR " + ir + " RUN1 " + first + " RUN2 " + second
    if mode == "4":
        spans = list(re.finditer(r"[^ \t\r\n]+", remainder))
        count = int(spans[0].group())
        ir = remainder[spans[1].start():spans[count].end()] if count else ""
        packet = " ".join(span.group() for span in spans[count+1:])
        result = run_control_ir(ir, packet)
        return result if result.startswith("IR_ERROR ") else "IR " + " ".join(map(str, map(int, ir.split()))) + " RUN " + result
    raise ValueError("Use retained legacy oracle for modes0/1")
