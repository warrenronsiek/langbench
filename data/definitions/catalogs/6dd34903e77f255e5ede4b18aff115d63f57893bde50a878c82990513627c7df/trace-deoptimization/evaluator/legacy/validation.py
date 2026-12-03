"""Independent closed-schema validation of parsed finite trace data."""
from dataclasses import dataclass
import importlib.util
from pathlib import Path
import sys

_core_name = "_langbench_v8_trace_oracle_core"
if _core_name not in sys.modules:
    _spec = importlib.util.spec_from_file_location(_core_name, Path(__file__).with_name("oracle.py"))
    _core = importlib.util.module_from_spec(_spec)
    sys.modules[_core_name] = _core
    _spec.loader.exec_module(_core)
_core = sys.modules[_core_name]
Invalid, Reader, value = _core.Invalid, _core.Reader, _core.value


def require(condition, message):
    if not condition:
        raise Invalid(message)


def validate_functions(functions, globals_count):
    for f in functions:
        def reg(x): require(0 <= x < f.registers, "register")
        def pc(x): require(0 <= x <= len(f.code), "bytecode target")
        for op, a, b, c, d in f.code:
            require(0 <= op <= 17, "bytecode opcode")
            if op == 0: reg(a); require(c == d == 0, "unused operand")
            elif op == 1: reg(a); reg(b); require(c == d == 0, "unused operand")
            elif op in (2, 3, 4): reg(a); reg(b); reg(c); require(d == 0, "unused operand")
            elif op == 5: reg(a); reg(b); require(c == d == 0, "unused operand")
            elif op == 6: reg(a); reg(b); require(c in (0, 1) and d == 0, "field")
            elif op == 7: reg(a); reg(c); require(b in (0, 1) and d == 0, "field")
            elif op == 8: reg(a); require(0 <= b < globals_count and c == d == 0, "global")
            elif op == 9: reg(b); require(0 <= a < globals_count and c == d == 0, "global")
            elif op in (10, 14, 17): reg(a); require(b == c == d == 0, "unused operand")
            elif op == 11: pc(a); require(b == c == d == 0, "unused operand")
            elif op == 12: reg(a); pc(b); require(c == d == 0, "unused operand")
            elif op == 13:
                reg(a)
                require(0 <= b < len(functions) and 0 <= c and 0 <= d <= 8 and c + d <= f.registers, "call range")
                require(d == functions[b].arity, "call arity")
            elif op == 15: pc(a); reg(b); require(c == d == 0, "unused operand")
            elif op == 16: require(a == b == c == d == 0, "unused operand")


def validate_frames(frames, functions):
    require(1 <= len(frames) <= 16, "frame count")
    for index, frame in enumerate(frames):
        require(0 <= frame.function < len(functions), "frame function")
        f = functions[frame.function]
        require(len(frame.locals) == f.registers and 0 <= frame.pc <= len(f.code), "frame shape")
        require(frame.destination == 0 if index == 0 else 0 <= frame.destination < len(frames[index - 1].locals), "return destination")
        for target, destination in frame.handlers:
            require(0 <= target <= len(f.code) and 0 <= destination < f.registers, "handler shape")


def validate_state(state, functions, entry=False):
    validate_functions(functions, len(state.globals))
    validate_frames(state.frames, functions)
    if entry: require(state.pending == 0, "trace entry pending action")


def validate_source(expr, state, late_count, defined=None, entry=False):
    kind, x, y = expr
    if kind == 0: require(y == 0, "literal source")
    elif kind == 1:
        require(not entry and y == 0 and 0 <= x <= 31 and (defined is None or x in defined), "SSA source")
    elif kind == 2:
        require(0 <= x < len(state.frames) and 0 <= y < len(state.frames[x].locals), "saved entry source")
    elif kind == 3: require(y == 0 and 0 <= x < late_count, "late source")
    else: raise Invalid("source kind")


def validate_trace(trace, state, late):
    validate_state(state, trace.continuation, entry=True)
    require(len(late) == trace.late_count, "late count")
    defined = set()
    for destination, entry, back in trace.bindings:
        require(destination not in defined, "duplicate header")
        defined.add(destination)
        validate_source(entry, state, trace.late_count, entry=True)
        validate_source(back, state, trace.late_count)
    for mapped in trace.maps:
        validate_frames(mapped, trace.continuation)
        for frame in mapped:
            for expr in frame.locals:
                validate_source(expr, state, trace.late_count)

    def use(index): require(index in defined, "undefined SSA operand")
    def dest(index): require(0 <= index <= 31 and index not in defined, "SSA destination")
    def exit_map(index):
        require(0 <= index < len(trace.maps), "exit map")
        for frame in trace.maps[index]:
            for expr in frame.locals:
                validate_source(expr, state, trace.late_count, defined)

    for op, a, b, c, d in trace.code:
        require(0 <= op <= 21, "trace opcode")
        producing = op in (0, 1, 2, 3, 4, 5, 6, 8, 16, 17)
        if producing: dest(a)
        if op == 0: require(c == d == 0, "unused trace operand")
        elif op in (1, 5, 17): use(b); require(c == d == 0, "unused trace operand")
        elif op in (2, 3, 4, 16): use(b); use(c); require(d == 0, "unused trace operand")
        elif op == 6: use(b); require(c in (0, 1) and d == 0, "trace field")
        elif op == 7: use(a); use(c); require(b in (0, 1) and d == 0, "trace field")
        elif op == 8: require(0 <= b < len(state.globals) and c == d == 0, "trace global")
        elif op == 9: use(b); require(0 <= a < len(state.globals) and c == d == 0, "trace global")
        elif op in (10, 13): use(a); require(b == c == d == 0, "unused trace operand")
        elif op == 11: use(a); require(b in (0, 1) and d == 0, "guard bit"); exit_map(c)
        elif op == 12: require(b == c == d == 0, "unused trace operand"); exit_map(a)
        elif op in (14, 15):
            require(a == b == c == d == 0, "unused trace operand")
            if op == 14:
                for _, _, back in trace.bindings: validate_source(back, state, trace.late_count, defined)
        elif op == 18: use(a); require(0 <= b <= 2 and d == 0, "guard tag"); exit_map(c)
        elif op == 19: use(a); require(c == d == 0, "unused trace operand"); exit_map(b)
        elif op == 20: use(a); use(b); require(c in (0, 1), "identity guard bit"); exit_map(d)
        elif op == 21: require(1 <= a <= 4 and b == c == d == 0, "fatal code")
        if producing: defined.add(a)


@dataclass(frozen=True)
class Observable:
    status: int
    steps: int
    result: tuple
    emissions: tuple
    globals: tuple
    heap: tuple
    tokens: tuple


def parse_observable(reader):
    start = reader.position
    status, steps = reader.take(0, 3), reader.take(0, 2048)
    result = value(reader)
    emissions = tuple(reader.take() for _ in range(reader.take(0, 2048)))
    globals_ = tuple(value(reader) for _ in range(reader.take(0, 8)))
    records = []
    for _ in range(reader.take(0, 128)):
        kind = reader.take(1, 2)
        records.append((kind, tuple(value(reader) for _ in range(2 if kind == 1 else 1))))
    tokens = tuple(reader.values[start:reader.position])
    require(len(emissions) <= steps, "observable causal history")
    require(status != 2 or (result[0] == 0 and 1 <= result[1] <= 4), "fatal result")
    require(status != 3 or result == (0, 0), "limit result")
    values = [result, *globals_, *(v for _, fields in records for v in fields)]
    for tag, index in values:
        require(tag == 0 or (0 <= index < len(records) and records[index][0] == tag), "observable reference")
    reachable = set()
    queue = [result, *globals_]
    for tag, identity in queue:
        if tag and identity not in reachable:
            reachable.add(identity)
            queue.extend(records[identity][1])
    require(len(reachable) == len(records), "extraneous unreachable output heap")
    return Observable(status, steps, result, emissions, globals_, tuple(records), tokens)


def observable(text):
    r = Reader([int(x) for x in text.strip().split()])
    result = parse_observable(r)
    r.done()
    return result


def same_behavior(left, right):
    """Simultaneous graph bijection, independently of BFS output ID spelling."""
    if left.status != right.status or left.emissions != right.emissions or len(left.globals) != len(right.globals):
        return False
    pending = [(left.result, right.result), *zip(left.globals, right.globals)]
    forward, reverse = {}, {}
    for (lt, lv), (rt, rv) in pending:
        if lt != rt: return False
        if lt == 0:
            if lv != rv: return False
        elif lv in forward:
            if forward[lv] != rv: return False
        else:
            if rv in reverse: return False
            forward[lv], reverse[rv] = rv, lv
            lk, lf = left.heap[lv]
            rk, rf = right.heap[rv]
            if lk != rk or len(lf) != len(rf): return False
            pending.extend(zip(lf, rf))
    return True
