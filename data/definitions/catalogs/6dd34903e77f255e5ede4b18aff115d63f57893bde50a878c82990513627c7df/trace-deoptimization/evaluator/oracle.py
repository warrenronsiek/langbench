"""Independent V10 linked oracle: eager identities and selected SOURCE execution.

Direct traces are finite numeric data interpreted with eager logical objects.
Compiled nodes execute their original selected bytecode paths, without producing
Trace IR, SSA names, virtual descriptors or compiled exit maps. The retained old
oracle supplies primitive bytecode execution and independent capacity validation.
No native specimen, target submission, evaluator gold or author generator loads.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, replace
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
_NAME = '_langbench_v10_retained_independent_trace_core'
if _NAME not in sys.modules:
    _spec = importlib.util.spec_from_file_location(_NAME, HERE / 'legacy/oracle.py')
    _module = importlib.util.module_from_spec(_spec); sys.modules[_NAME] = _module; _spec.loader.exec_module(_module)
old = sys.modules[_NAME]
Invalid, Frame = old.Invalid, old.Frame


class Reader(old.Reader):
    """New bundle blocks retain the full published aggregate token domain."""
    def block(self):
        size = self.take(0, 1_100_000)
        start = self.position; self.position += size
        if self.position > len(self.values): raise Invalid('short linked block')
        return Reader(self.values[start:self.position])


def require(ok, message):
    if not ok: raise Invalid(message)


def shape(frames):
    return tuple((f.function, f.pc, f.destination, len(f.locals), f.handlers) for f in frames)


@dataclass(frozen=True)
class Route:
    label: int
    kind: int
    target: int


@dataclass(frozen=True)
class Node:
    entry: tuple
    direct: object | None
    description: object | None
    routes: tuple


@dataclass(frozen=True)
class Bundle:
    nodes: tuple
    entries: tuple
    functions: tuple
    program: object | None = None


def read_route(r, count):
    label, kind = r.take(0, 127), r.take(0, 2)
    return Route(label, kind, r.take(0, count - 1) if kind == 2 else r.take(0, 0))


def parse(line):
    require(isinstance(line, str) and line.isascii() and len(line.rstrip('\r\n').encode()) <= 16777216, 'linked transport')
    r = Reader([old._decimal(x, 11) for x in line.split()]); r.take(5, 5); action = r.take(0, 1)
    program = old.program(r.block()) if action else None
    b = r.block(); b.take(1, 1); count = b.take(1, 8); nodes = []
    for _ in range(count):
        if action:
            desc = old.description(b.block()); routes = []
            for _ in range(b.take(0, 128)):
                kind, index = b.take(0, 1), b.take(0, 127)
                require(kind == 0 or index == 0, 'final semantic site index')
                routes.append(((kind, index), read_route(b, count)))
            nodes.append(Node(desc.entry, None, desc, tuple(routes)))
        else:
            entry = tuple(old.frames(b, shapes=True)); trace = old.trace(b.block())
            routes = tuple(read_route(b, count) for _ in range(b.take(0, 128)))
            require(len(routes) == len(trace.maps), 'direct route count')
            nodes.append(Node(entry, trace, None, routes))
    entries = tuple(b.take(0, count - 1) for _ in range(b.take(0, count))); b.done()
    funcs = tuple(program[2]) if action else nodes[0].direct.continuation
    require(action or all(n.direct.continuation == funcs for n in nodes), 'common continuation')
    runs = []
    for _ in range(r.take(1, 2)):
        state = old.snapshot(r.block()); start = r.take(0, 1); target = r.take(0, count - 1) if start else r.take(0, 0)
        schedule_count = r.take(1, 16392)
        require(schedule_count == count * (state.budget - state.steps + 1), 'late schedule count')
        schedule = tuple(tuple(r.take() for _ in range(8)) for _ in range(schedule_count))
        runs.append((state, start, target, schedule))
    r.done()
    return Bundle(tuple(nodes), entries, funcs, program), tuple(runs)


def semantic_shapes(desc, funcs):
    """Control-only exit sites. No symbolic local values or generated IR/maps."""
    active = list(desc.entry); sites = {}; terminal = False
    for index, (branch, allocation) in enumerate(desc.path):
        frame = active[-1]; op, a, b, c, d = funcs[frame.function].code[frame.pc]
        active[-1] = replace(frame, pc=frame.pc + 1)
        if op == 12:
            opposite = active.copy()
            if not branch: opposite[-1] = replace(opposite[-1], pc=b)
            sites[(0, index)] = (shape(opposite), False)
            if branch: active[-1] = replace(active[-1], pc=b)
        elif op == 11: active[-1] = replace(active[-1], pc=a)
        elif op == 13:
            if len(active) == 16: terminal = True
            else: active.append(Frame(b, 0, a, ((0, 0),) * funcs[b].registers, ()))
        elif op == 14:
            if len(active) == 1: terminal = True
            else: active.pop()
        elif op == 15: active[-1] = replace(active[-1], handlers=(*frame.handlers, (a, b)))
        elif op == 16: active[-1] = replace(active[-1], handlers=frame.handlers[:-1])
        elif op == 17:
            sites[(0, index)] = (shape(active), True); terminal = True
        if terminal: break
    if not terminal and not desc.end: sites[(1, 0)] = (shape(active), False)
    return sites


def zero_cycles(edges):
    members = set()
    for start in range(len(edges)):
        path = []; current = start
        while current is not None and current not in path:
            path.append(current); current = edges[current]
        if current is not None: members.update(path[path.index(current):])
    return members


def compile_error(bundle):
    if bundle.program is None: return None
    # Every old compile error wins over every new link/registration/cycle error.
    for index, node in enumerate(bundle.nodes):
        error = old.compilation_error(bundle.program, node.description)
        if error is not None: return index, error
    for index, node in enumerate(bundle.nodes):
        sites = semantic_shapes(node.description, bundle.functions)
        keys = [key for key, _ in node.routes]; labels = [route.label for _, route in node.routes]
        if set(keys) != set(sites) or len(set(keys)) != len(keys) or len(set(labels)) != len(labels): return index, 5
        for key, route in node.routes:
            mapped_shape, raising = sites[key]
            if raising and route.kind == 2: return index, 5
            if route.kind == 2 and mapped_shape != shape(bundle.nodes[route.target].entry): return index, 5
    seen = set()
    for index in bundle.entries:
        key = shape(bundle.nodes[index].entry)
        if key in seen: return index, 7
        seen.add(key)
    registered = {shape(bundle.nodes[i].entry): i for i in bundle.entries}; edges = [None] * len(bundle.nodes)
    for index, node in enumerate(bundle.nodes):
        if node.description.path: continue  # Every source instruction charges.
        mapped_shape, _ = semantic_shapes(node.description, bundle.functions)[(1, 0)]
        route = dict(node.routes)[(1, 0)]
        edges[index] = route.target if route.kind == 2 else registered.get(mapped_shape) if route.kind == 1 else None
    cyclic = zero_cycles(edges)
    return (min(cyclic), 6) if cyclic else None


class LogicalMachine(old.LogicalMachine):
    def one_bytecode(self):
        """Use the retained interpreter for one instruction, preserving its state.

        A temporary one-instruction budget makes the old deterministic interpreter
        stop without introducing a new engine implementation. Its intermediate
        LIMIT is discarded; the linked boundary performs the real budget check.
        Real RETURN/THROW/runtime terminal statuses remain terminal.
        """
        budget = self.state.budget
        require(self.state.pending == 0 and self.state.steps < budget, 'single-step precondition')
        state = copy.deepcopy(self.state); state.budget = state.steps + 1
        inner = old.LogicalMachine(state, self.continuation); inner.run()
        inner.state.budget = budget
        self.state = inner.state
        self.status, self.result = (None, (0, 0)) if inner.status == 3 else (inner.status, inner.result)
        self.state.pending, self.state.thrown = 0, (0, 0)

    def pending_throw(self):
        if self.state.pending:
            value = self.state.thrown
            self.state.pending, self.state.thrown = 0, (0, 0)
            self.thrown(value)

    def budget_stop(self):
        if self.status is None and self.state.steps == self.state.budget: self.finish(3, (0, 0))
        return self.status is not None


def advance_direct(machine, trace, late):
    state = machine.state; saved = tuple(f.locals for f in state.frames)
    names = {dest: old.eval_source(expr, {}, saved, late) for dest, expr, _ in trace.bindings}; pc = 0
    while not machine.budget_stop():
        if pc == len(trace.code): machine.finish(2, (0, 4)); break
        op, a, b, c, d = trace.code[pc]; pc += 1
        if op != 12: state.steps += 1
        produced = exit_index = pending = None
        try:
            if op == 0: produced = (0, b)
            elif op == 1: produced = names[b]
            elif op == 2: produced = (0, old.wrap(machine.integer(names[b]) + machine.integer(names[c])))
            elif op == 3: produced = (0, int(names[b] == names[c]))
            elif op in (4, 16): produced = machine.allocate(1, (names[b], names[c]))
            elif op in (5, 17): produced = machine.allocate(2, (names[b],))
            elif op == 6: produced = machine.field(names[b], c)
            elif op == 7: machine.store(names[a], b, names[c])
            elif op == 8: produced = state.globals[b]
            elif op == 9: state.globals[a] = names[b]
            elif op == 10: state.emissions.append(machine.integer(names[a]))
            elif op == 11:
                if (machine.integer(names[a]) != 0) != bool(b): exit_index = c
            elif op == 12: exit_index = a
            elif op == 13: machine.finish(0, names[a])
            elif op == 14:
                names = {dest: old.eval_source(expr, names, saved, late) for dest, _, expr in trace.bindings}; pc = 0
            elif op == 15: pass
            elif op == 18:
                if names[a][0] != b: exit_index = c
            elif op == 19: pending, exit_index = names[a], b
            elif op == 20:
                if int(names[a] == names[b]) != c: exit_index = d
            elif op == 21: machine.finish(2, (0, a))
            else: raise Invalid('trace opcode')
            if produced is not None: names[a] = produced
            if exit_index is not None:
                mapped = [replace(f, locals=tuple(old.eval_source(src, names, saved, late) for src in f.locals)) for f in trace.maps[exit_index]]
                require(sum(len(f.handlers) for f in mapped) <= state.steps, 'mapped handler causal history')
                state.frames = mapped
                state.pending, state.thrown = (0, (0, 0)) if pending is None else (1, pending)
                return exit_index
        except old.RuntimeFailure as failure: machine.finish(2, (0, failure.code))
    return None


def advance_source(machine, description, late):
    # Execute the source path directly. This never constructs the lowering's IR.
    for f, local, index in description.late_bindings:
        frame = machine.state.frames[f]; values = list(frame.locals); values[local] = (0, late[index])
        machine.state.frames[f] = replace(frame, locals=tuple(values))
    while True:
        for index, (branch, allocation) in enumerate(description.path):
            if machine.budget_stop(): return None
            state = machine.state; frame = state.frames[-1]
            op, a, b, c, d = machine.continuation[frame.function].code[frame.pc]
            if op == 17:
                content = frame.locals[a]
                state.frames[-1] = replace(frame, pc=frame.pc + 1)
                state.steps += 1; state.pending, state.thrown = 1, content
                return 0, index
            if op == 12:
                try: chosen = int(machine.integer(frame.locals[a]) != 0)
                except old.RuntimeFailure as error:
                    state.steps += 1; state.frames[-1] = replace(frame, pc=frame.pc + 1); machine.finish(2, (0, error.code)); return None
            machine.one_bytecode()
            if machine.status is not None: return None
            if op == 12 and chosen != branch: return 0, index
        if description.end: continue
        if machine.budget_stop(): return None  # Budget wins over appended EXIT.
        return 1, 0


def run_bundle(bundle, state, start, target, schedule):
    machine = LogicalMachine(state, bundle.functions); events = []; cursor = 0
    registered = {shape(bundle.nodes[i].entry): i for i in bundle.entries}
    forced = target if start else None; policy = 0
    while machine.status is None:
        machine.pending_throw()
        if machine.budget_stop(): break
        node_id = forced if forced is not None else registered.get(shape(machine.state.frames)) if policy == 0 else None
        forced = None
        if node_id is None:
            machine.one_bytecode(); policy = 0; continue
        node = bundle.nodes[node_id]
        require(shape(machine.state.frames) == shape(node.entry), 'actual entry shape')
        require(cursor < len(schedule), 'proven sufficient schedule exhausted')
        batch = schedule[cursor]; events.append((0, node_id, cursor)); cursor += 1
        if node.direct is not None:
            exit_index = advance_direct(machine, node.direct, batch[:node.direct.late_count])
            selected_route = None if exit_index is None else node.routes[exit_index]
        else:
            semantic_site = advance_source(machine, node.description, batch[:node.description.late])
            selected_route = None if semantic_site is None else dict(node.routes)[semantic_site]
        if selected_route is None:
            require(machine.status is not None, 'nonterminal activation without exit'); break
        events.append((1, node_id, selected_route.label))
        if selected_route.kind == 2: forced = selected_route.target; policy = 0
        else: policy = 1 if selected_route.kind == 0 else 0
    return dict(observable=machine.observable(), late_used=cursor, events=events)


def output(answer):
    if 'compile_error' in answer: return '1 ' + ' '.join(map(str, answer['compile_error']))
    numbers = [0, len(answer['runs'])]
    for run in answer['runs']:
        observable = list(map(int, run['observable'].split()))
        linked = [len(observable), *observable, run['late_used'], len(run['events']), *(v for e in run['events'] for v in e)]
        numbers.extend([len(linked), *linked])
    return ' '.join(map(str, numbers))


def derive(stdin):
    mode = old._decimal(stdin.split()[0])
    if mode != 5:
        answer = old.derive(stdin)
        require(mode == 0, 'held legacy population is mode0')
        return dict(mode=mode, stdout=answer['observables'][0], legacy=answer)
    bundle, runs = parse(stdin); error = compile_error(bundle)
    if error is not None: answer = dict(mode=5, compile_error=error)
    else: answer = dict(mode=5, runs=[run_bundle(bundle, *r) for r in runs])
    answer['stdout'] = output(answer)
    return answer
