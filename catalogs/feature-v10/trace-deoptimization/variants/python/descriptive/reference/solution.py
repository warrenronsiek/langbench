"""A bounded bytecode interpreter with mutable identity-bearing heap objects."""
from dataclasses import dataclass, field
from enum import IntEnum


class Tag(IntEnum):
    INTEGER = 0
    PAIR = 1
    CELL = 2


class Status(IntEnum):
    SUCCESS = 0
    THROWN = 1
    ERROR = 2
    LIMIT = 3


class Error(IntEnum):
    TYPE = 1
    HEAP = 2
    STACK = 3
    FALLTHROUGH = 4


@dataclass(frozen=True)
class Value:
    tag: Tag = Tag.INTEGER
    payload: int = 0


@dataclass
class HeapObject:
    tag: Tag
    fields: list[Value]


@dataclass(frozen=True)
class Instruction:
    opcode: int
    a: int
    b: int
    c: int
    d: int


@dataclass(frozen=True)
class Function:
    arity: int
    register_count: int
    code: list[Instruction]


@dataclass(frozen=True)
class Program:
    budget: int
    globals: list[Value]
    functions: list[Function]
    arguments: list[Value]

    @staticmethod
    def decode(packet: str) -> 'Program':
        tokens = iter(map(int, packet.split()))
        budget = next(tokens)
        globals_ = [Value(Tag.INTEGER, next(tokens)) for _ in range(next(tokens))]
        functions = []
        for _ in range(next(tokens)):
            arity, count, length = next(tokens), next(tokens), next(tokens)
            code = [Instruction(*(next(tokens) for _ in range(5))) for _ in range(length)]
            functions.append(Function(arity, count, code))
        arguments = [Value(Tag.INTEGER, next(tokens)) for _ in range(next(tokens))]
        return Program(budget, globals_, functions, arguments)


@dataclass(frozen=True)
class Handler:
    target: int
    destination: int


@dataclass
class Frame:
    function: int
    registers: list[Value]
    return_destination: int
    pc: int = 0
    handlers: list[Handler] = field(default_factory=list)


class Machine:
    def __init__(self, program: Program):
        self.program = program
        self.globals = list(program.globals)
        self.heap: list[HeapObject] = []
        self.frames: list[Frame] = []
        self.emissions: list[int] = []
        self.steps = 0
        self.allocation_credit = 0
        self.status: Status | None = None
        self.result = Value()
        self.push_frame(0, program.arguments, 0)

    def push_frame(self, function: int, arguments: list[Value], destination: int) -> None:
        registers = [Value() for _ in range(self.program.functions[function].register_count)]
        registers[:len(arguments)] = arguments
        self.frames.append(Frame(function, registers, destination))

    def finish(self, status: Status, result: Value) -> None:
        self.status, self.result = status, result

    def fail(self, error: Error) -> None:
        self.finish(Status.ERROR, Value(Tag.INTEGER, int(error)))

    def throw(self, value: Value) -> None:
        while self.frames:
            frame = self.frames[-1]
            if frame.handlers:
                handler = frame.handlers.pop()
                frame.registers[handler.destination] = value
                frame.pc = handler.target
                return
            self.frames.pop()
        self.finish(Status.THROWN, value)

    def run(self, boundary=None) -> 'Machine':
        while self.status is None:
            if self.steps == self.program.budget:
                self.finish(Status.LIMIT, Value())
                break
            if boundary is not None and boundary(self): break
            frame = self.frames[-1]
            code = self.program.functions[frame.function].code
            if frame.pc == len(code):
                self.fail(Error.FALLTHROUGH)
                break
            instruction = code[frame.pc]
            frame.pc += 1
            self.steps += 1
            op, a, b, c, d = (instruction.opcode, instruction.a, instruction.b,
                               instruction.c, instruction.d)
            registers = frame.registers
            if op == 0:
                registers[a] = Value(Tag.INTEGER, b)
            elif op == 1:
                registers[a] = registers[b]
            elif op == 2:
                left, right = registers[b], registers[c]
                if left.tag != Tag.INTEGER or right.tag != Tag.INTEGER:
                    self.fail(Error.TYPE)
                else:
                    result = (left.payload + right.payload + 2**31) % 2**32 - 2**31
                    registers[a] = Value(Tag.INTEGER, result)
            elif op == 3:
                registers[a] = Value(Tag.INTEGER, int(registers[b] == registers[c]))
            elif op in (4, 5):
                values = [registers[b], registers[c]] if op == 4 else [registers[b]]
                if self.allocation_credit == 128:
                    self.fail(Error.HEAP)
                else:
                    self.allocation_credit += 1
                    tag = Tag.PAIR if op == 4 else Tag.CELL
                    registers[a] = Value(tag, len(self.heap))
                    self.heap.append(HeapObject(tag, values))
            elif op in (6, 7):
                reference = registers[b if op == 6 else a]
                index = c if op == 6 else b
                if reference.tag == Tag.INTEGER or (reference.tag == Tag.CELL and index == 1):
                    self.fail(Error.TYPE)
                elif op == 6:
                    registers[a] = self.heap[reference.payload].fields[index]
                else:
                    self.heap[reference.payload].fields[index] = registers[c]
            elif op == 8:
                registers[a] = self.globals[b]
            elif op == 9:
                self.globals[a] = registers[b]
            elif op == 10:
                value = registers[a]
                if value.tag != Tag.INTEGER:
                    self.fail(Error.TYPE)
                else:
                    self.emissions.append(value.payload)
            elif op == 11:
                frame.pc = a
            elif op == 12:
                value = registers[a]
                if value.tag != Tag.INTEGER:
                    self.fail(Error.TYPE)
                elif value.payload != 0:
                    frame.pc = b
            elif op == 13:
                arguments = list(registers[c:c+d])
                if len(self.frames) == 16:
                    self.fail(Error.STACK)
                else:
                    self.push_frame(b, arguments, a)
            elif op == 14:
                result = registers[a]
                destination = frame.return_destination
                self.frames.pop()
                if self.frames:
                    self.frames[-1].registers[destination] = result
                else:
                    self.finish(Status.SUCCESS, result)
            elif op == 15:
                frame.handlers.append(Handler(a, b))
            elif op == 16:
                if frame.handlers:
                    frame.handlers.pop()
            elif op == 17:
                self.throw(registers[a])
        return self

    def output(self) -> str:
        identities: dict[int, int] = {}
        queue: list[int] = []

        def normalized(value: Value) -> list[int]:
            if value.tag == Tag.INTEGER:
                return [0, value.payload]
            if value.payload not in identities:
                identities[value.payload] = len(queue)
                queue.append(value.payload)
            return [int(value.tag), identities[value.payload]]

        result = normalized(self.result)
        globals_ = [normalized(value) for value in self.globals]
        records = []
        position = 0
        while position < len(queue):
            obj = self.heap[queue[position]]
            record = [int(obj.tag)]
            for value in obj.fields:
                record += normalized(value)
            records += record
            position += 1
        output = [int(self.status), self.steps, *result, len(self.emissions),
                  *self.emissions, len(self.globals)]
        for value in globals_:
            output += value
        return ' '.join(map(str, output + [len(queue)] + records))


def solve(packet: str) -> str:
    return Machine(Program.decode(packet)).run().output()

# Portable trace and snapshot records.
import copy


@dataclass(frozen=True)
class Source:
    kind: int
    x: int
    y: int = 0


@dataclass
class Binding:
    destination: int
    entry_source: Source
    backedge_source: Source


TraceInstruction = Instruction


@dataclass
class FrameMap:
    function: int
    pc: int
    return_destination: int
    registers: list[Source]
    handlers: list[Handler]


@dataclass
class ExitMap:
    frames: list[FrameMap]


@dataclass
class Continuation:
    functions: list[Function]


@dataclass
class Trace:
    late_count: int
    bindings: list[Binding]
    code: list[TraceInstruction]
    exits: list[ExitMap]
    continuation: Continuation


@dataclass
class Snapshot:
    budget: int
    steps: int
    allocation_credit: int
    pending_kind: int
    pending_value: Value
    heap: list[HeapObject]
    globals: list[Value]
    emissions: list[int]
    frames: list[Frame]


@dataclass
class FrameShape:
    function: int
    pc: int
    return_destination: int
    register_count: int
    handlers: list[Handler]


@dataclass
class TraceDescription:
    late_count: int
    entry_frames: list[FrameShape]
    late_bindings: list[tuple[int, int, int]]
    loop_slots: list[tuple[int, int]]
    end_kind: int
    path: list[tuple[int, int]]


@dataclass(frozen=True)
class CompileError:
    code: int


@dataclass
class Observable:
    status: Status
    steps: int
    result: Value
    emissions: list[int]
    globals: list[Value]
    heap: list[HeapObject]

    def output(self) -> str:
        return Machine.output(self)

    @staticmethod
    def machine(machine: Machine) -> 'Observable':
        return Observable(machine.status, machine.steps, machine.result,
                          machine.emissions, machine.globals, machine.heap)


class NumericReader:
    def __init__(self, values: list[int]):
        self.values, self.position = values, 0

    def take(self) -> int:
        result = self.values[self.position]
        self.position += 1
        return result

    def block(self) -> 'NumericReader':
        length = self.take()
        result = NumericReader(self.values[self.position:self.position+length])
        self.position += length
        return result

    def value(self) -> Value:
        return Value(Tag(self.take()), self.take())

    def source(self) -> Source:
        return Source(self.take(), self.take(), self.take())

    def handlers(self) -> list[Handler]:
        return [Handler(self.take(), self.take()) for _ in range(self.take())]

    def continuation(self) -> Continuation:
        functions = []
        for _ in range(self.take()):
            arity, registers, length = self.take(), self.take(), self.take()
            code = [Instruction(*(self.take() for _ in range(5))) for _ in range(length)]
            functions.append(Function(arity, registers, code))
        return Continuation(functions)

    def snapshot(self) -> Snapshot:
        budget, steps, credit, pending = self.take(), self.take(), self.take(), self.take()
        pending_value = self.value()
        heap = []
        for _ in range(self.take()):
            tag = Tag(self.take())
            heap.append(HeapObject(tag, [self.value() for _ in range(2 if tag == Tag.PAIR else 1)]))
        globals_ = [self.value() for _ in range(self.take())]
        emissions = [self.take() for _ in range(self.take())]
        frames = []
        for _ in range(self.take()):
            function, pc, destination, count = self.take(), self.take(), self.take(), self.take()
            registers = [self.value() for _ in range(count)]
            frames.append(Frame(function, registers, destination, pc, self.handlers()))
        return Snapshot(budget, steps, credit, pending, pending_value, heap, globals_, emissions, frames)

    def frame_map(self) -> FrameMap:
        function, pc, destination, count = self.take(), self.take(), self.take(), self.take()
        registers = [self.source() for _ in range(count)]
        return FrameMap(function, pc, destination, registers, self.handlers())

    def trace(self) -> Trace:
        late = self.take()
        bindings = [Binding(self.take(), self.source(), self.source()) for _ in range(self.take())]
        code = [Instruction(*(self.take() for _ in range(5))) for _ in range(self.take())]
        exits = [ExitMap([self.frame_map() for _ in range(self.take())]) for _ in range(self.take())]
        return Trace(late, bindings, code, exits, self.continuation())

    def description(self) -> TraceDescription:
        late = self.take()
        frames = []
        for _ in range(self.take()):
            f, pc, dest, count = self.take(), self.take(), self.take(), self.take()
            frames.append(FrameShape(f, pc, dest, count, self.handlers()))
        late_bindings = [(self.take(), self.take(), self.take()) for _ in range(self.take())]
        loop_slots = [(self.take(), self.take()) for _ in range(self.take())]
        end = self.take()
        path = [(self.take(), self.take()) for _ in range(self.take())]
        return TraceDescription(late, frames, late_bindings, loop_slots, end, path)


def continuation_tokens(continuation: Continuation) -> list[int]:
    out = [len(continuation.functions)]
    for function in continuation.functions:
        out += [function.arity, function.register_count, len(function.code)]
        for i in function.code: out += [i.opcode, i.a, i.b, i.c, i.d]
    return out


def trace_tokens(trace: Trace) -> list[int]:
    def source(s: Source) -> list[int]: return [s.kind, s.x, s.y]
    out = [trace.late_count, len(trace.bindings)]
    for b in trace.bindings: out += [b.destination, *source(b.entry_source), *source(b.backedge_source)]
    out += [len(trace.code)]
    for i in trace.code: out += [i.opcode, i.a, i.b, i.c, i.d]
    out += [len(trace.exits)]
    for e in trace.exits:
        out += [len(e.frames)]
        for f in e.frames:
            out += [f.function, f.pc, f.return_destination, len(f.registers)]
            for s in f.registers: out += source(s)
            out += [len(f.handlers)]
            for h in f.handlers: out += [h.target, h.destination]
    return out + continuation_tokens(trace.continuation)


def snapshot_tokens(snapshot: Snapshot) -> list[int]:
    def value(v: Value) -> list[int]: return [int(v.tag), v.payload]
    out = [snapshot.budget, snapshot.steps, snapshot.allocation_credit, snapshot.pending_kind,
           *value(snapshot.pending_value), len(snapshot.heap)]
    for obj in snapshot.heap:
        out += [int(obj.tag)]
        for v in obj.fields: out += value(v)
    out += [len(snapshot.globals)]
    for v in snapshot.globals: out += value(v)
    out += [len(snapshot.emissions), *snapshot.emissions, len(snapshot.frames)]
    for f in snapshot.frames:
        out += [f.function, f.pc, f.return_destination, len(f.registers)]
        for v in f.registers: out += value(v)
        out += [len(f.handlers)]
        for h in f.handlers: out += [h.target, h.destination]
    return out


def resume(snapshot: Snapshot, continuation: Continuation) -> Observable:
    state = copy.deepcopy(snapshot)
    program = Program(state.budget, state.globals, continuation.functions, [])
    machine = Machine(program)
    machine.heap, machine.frames = state.heap, state.frames
    machine.globals, machine.emissions = state.globals, state.emissions
    machine.steps, machine.allocation_credit = state.steps, state.allocation_credit
    if state.pending_kind == 1: machine.throw(state.pending_value)
    machine.run()
    return Observable.machine(machine)


@dataclass
class VirtualObject:
    tag: Tag
    fields: list[Value]
    backing: int | None = None


class TraceFailure(Exception):
    def __init__(self, error: Error): self.error = error


class TraceMachine:
    def __init__(self, trace: Trace, state: Snapshot, late_inputs: list[int]):
        self.trace, self.state, self.late_inputs = trace, copy.deepcopy(state), list(late_inputs)
        self.entry_locals = [list(frame.registers) for frame in state.frames]
        self.registers: list[Value | None] = [None] * 32
        self.virtuals: list[VirtualObject] = []
        for binding in trace.bindings:
            self.registers[binding.destination] = self.source(binding.entry_source)

    def source(self, source: Source) -> Value:
        if source.kind == 0: return Value(Tag.INTEGER, source.x)
        if source.kind == 1: return self.registers[source.x]
        if source.kind == 2: return self.entry_locals[source.x][source.y]
        return Value(Tag.INTEGER, self.late_inputs[source.x])

    def resolved(self, value: Value) -> Value:
        if value.tag != Tag.INTEGER and value.payload < 0:
            obj = self.virtuals[-1-value.payload]
            if obj.backing is not None: return Value(value.tag, obj.backing)
        return value

    def equal(self, left: Value, right: Value) -> bool:
        return self.resolved(left) == self.resolved(right)

    def escape(self, roots: list[Value]) -> list[Value]:
        pending: list[int] = []
        def discover(value: Value) -> None:
            if value.tag != Tag.INTEGER and value.payload < 0:
                index = -1-value.payload
                obj = self.virtuals[index]
                if obj.backing is None:
                    obj.backing = len(self.state.heap)
                    self.state.heap.append(HeapObject(obj.tag, [Value()] * len(obj.fields)))
                    pending.append(index)
        for value in roots: discover(value)
        position = 0
        while position < len(pending):
            obj = self.virtuals[pending[position]]
            for value in obj.fields: discover(value)
            position += 1
        for index in pending:
            obj = self.virtuals[index]
            self.state.heap[obj.backing].fields = [self.resolved(value) for value in obj.fields]
        return [self.resolved(value) for value in roots]

    def fields(self, reference: Value, index: int) -> list[Value]:
        if reference.tag == Tag.INTEGER or (reference.tag == Tag.CELL and index == 1):
            raise TraceFailure(Error.TYPE)
        reference = self.resolved(reference)
        if reference.payload < 0: return self.virtuals[-1-reference.payload].fields
        return self.state.heap[reference.payload].fields

    def allocate(self, tag: Tag, fields: list[Value], policy: int) -> Value:
        if self.state.allocation_credit == 128: raise TraceFailure(Error.HEAP)
        self.state.allocation_credit += 1
        if policy == 0 and len(self.virtuals) < 32:
            self.virtuals.append(VirtualObject(tag, list(fields)))
            return Value(tag, -len(self.virtuals))
        fields = self.escape(fields)
        index = len(self.state.heap)
        self.state.heap.append(HeapObject(tag, fields))
        return Value(tag, index)

    def materialize(self, index: int, thrown: Value | None = None) -> Snapshot:
        frames = []
        for f in self.trace.exits[index].frames:
            frames.append(Frame(f.function, [self.source(s) for s in f.registers],
                                f.return_destination, f.pc, list(f.handlers)))
        roots = [v for f in frames for v in f.registers] + list(self.state.globals)
        if thrown is not None: roots.append(thrown)
        self.escape(roots)
        for f in frames: f.registers = [self.resolved(v) for v in f.registers]
        snapshot = Snapshot(self.state.budget, self.state.steps, self.state.allocation_credit,
                            int(thrown is not None), Value() if thrown is None else self.resolved(thrown),
                            self.state.heap, self.state.globals, self.state.emissions, frames)
        # Exercise the complete portable snapshot boundary on every exit.
        snapshot = NumericReader(snapshot_tokens(snapshot)).snapshot()
        return snapshot

    def leave(self, index: int, thrown: Value | None = None) -> Observable:
        return resume(self.materialize(index,thrown),self.trace.continuation)

    def finish(self, status: Status, result: Value) -> Observable:
        result = self.escape([result])[0]
        return Observable(status, self.state.steps, result, self.state.emissions,
                          self.state.globals, self.state.heap)

    def run(self) -> Observable:
        pc = 0
        while True:
            if self.state.steps == self.state.budget: return self.finish(Status.LIMIT, Value())
            if pc == len(self.trace.code): return self.finish(Status.ERROR, Value(Tag.INTEGER, 4))
            i = self.trace.code[pc]
            pc += 1
            op, a, b, c, d = i.opcode, i.a, i.b, i.c, i.d
            if op != 12: self.state.steps += 1
            r = self.registers
            try:
                if op == 0: r[a] = Value(Tag.INTEGER, b)
                elif op == 1: r[a] = r[b]
                elif op == 2:
                    left, right = r[b], r[c]
                    if left.tag != Tag.INTEGER or right.tag != Tag.INTEGER: raise TraceFailure(Error.TYPE)
                    r[a] = Value(Tag.INTEGER, (left.payload + right.payload + 2**31) % 2**32 - 2**31)
                elif op == 3: r[a] = Value(Tag.INTEGER, int(self.equal(r[b], r[c])))
                elif op in (4,5,16,17):
                    pair = op in (4,16)
                    values = [r[b],r[c]] if pair else [r[b]]
                    r[a] = self.allocate(Tag.PAIR if pair else Tag.CELL, values, 0 if op in (4,5) else 1)
                elif op == 6: r[a] = self.fields(r[b], c)[c]
                elif op == 7:
                    reference, value = self.resolved(r[a]), r[c]
                    fields = self.fields(reference,b)
                    if reference.payload >= 0: value = self.escape([value])[0]
                    fields[b] = value
                elif op == 8: r[a] = self.state.globals[b]
                elif op == 9: self.state.globals[a] = self.escape([r[b]])[0]
                elif op == 10:
                    if r[a].tag != Tag.INTEGER: raise TraceFailure(Error.TYPE)
                    self.state.emissions.append(r[a].payload)
                elif op == 11:
                    if r[a].tag != Tag.INTEGER: raise TraceFailure(Error.TYPE)
                    if int(r[a].payload != 0) != b: return self.leave(c)
                elif op == 12: return self.leave(a)
                elif op == 13: return self.finish(Status.SUCCESS,r[a])
                elif op == 14:
                    values = [self.source(binding.backedge_source) for binding in self.trace.bindings]
                    self.registers = [None] * 32
                    for binding,value in zip(self.trace.bindings,values): self.registers[binding.destination] = value
                    pc = 0
                elif op == 15: pass
                elif op == 18:
                    if int(r[a].tag) != b: return self.leave(c)
                elif op == 19: return self.leave(b,r[a])
                elif op == 20:
                    if int(self.equal(r[a],r[b])) != c: return self.leave(d)
                elif op == 21: return self.finish(Status.ERROR,Value(Tag.INTEGER,a))
            except TraceFailure as failure:
                return self.finish(Status.ERROR,Value(Tag.INTEGER,int(failure.error)))


def run_trace(trace: Trace, concrete_state: Snapshot, late_inputs: list[int]) -> Observable:
    return TraceMachine(trace,concrete_state,late_inputs).run()


def compile_trace(program: Program, description: TraceDescription, _sites=None) -> Trace | CompileError:
    frames = [FrameMap(f.function,f.pc,f.return_destination,
                       [Source(2,index,r) for r in range(f.register_count)],list(f.handlers))
              for index,f in enumerate(description.entry_frames)]
    for f,r,late in description.late_bindings: frames[f].registers[r] = Source(3,late)
    bindings: list[Binding] = []
    next_name = 0
    for f,r in description.loop_slots:
        bindings.append(Binding(next_name,frames[f].registers[r],Source(1,next_name)))
        frames[f].registers[r] = Source(1,next_name)
        next_name += 1
    initial = copy.deepcopy(frames)
    imports: dict[Source,int] = {}
    code: list[Instruction] = []
    exits: list[ExitMap] = []
    def import_value(source: Source) -> int:
        nonlocal next_name
        if source.kind == 1: return source.x
        if source not in imports:
            imports[source] = next_name
            bindings.append(Binding(next_name,source,Source(1,next_name)))
            next_name += 1
        return imports[source]
    def fresh() -> int:
        nonlocal next_name
        result = next_name; next_name += 1; return result
    def emit(op: int,a: int=0,b: int=0,c: int=0,d: int=0) -> None:
        code.append(Instruction(op,a,b,c,d))
    def exit_map() -> int:
        if _sites is not None: _sites.append(current_site)
        result=len(exits);exits.append(ExitMap(copy.deepcopy(frames)));return result
    terminal=False
    last_op=-1
    for index,(branch,policy) in enumerate(description.path):
        current_site=(0,index)
        if terminal: return CompileError(1)
        f=frames[-1]
        function=program.functions[f.function]
        if f.pc == len(function.code): return CompileError(1)
        i=function.code[f.pc];f.pc += 1
        op,a,b,c,d=i.opcode,i.a,i.b,i.c,i.d
        last_op=op
        if op==12:
            if policy!=0 or branch not in (0,1): return CompileError(1)
        elif op in (4,5):
            if branch!=0 or policy not in (0,1): return CompileError(1)
        elif branch!=0 or policy!=0:return CompileError(1)
        r=f.registers
        if op==0:r[a]=Source(0,b);emit(15)
        elif op==1:r[a]=r[b];emit(15)
        elif op in (2,3,4,5,6,8):
            if op==8:
                dest=fresh();emit(8,dest,b)
            else:
                left=import_value(r[b])
                right=import_value(r[c]) if op in (2,3,4) else c if op==6 else 0
                dest=fresh()
                target=op+12 if op in (4,5) and policy==1 else op
                emit(target,dest,left,right)
            r[a]=Source(1,dest)
        elif op==7:
            target=import_value(r[a]);value=import_value(r[c]);emit(7,target,b,value)
        elif op==9:emit(9,a,import_value(r[b]))
        elif op==10:emit(10,import_value(r[a]))
        elif op==11:
            f.pc=a
            emit(14 if description.end_kind==1 and index==len(description.path)-1 else 15)
        elif op==12:
            condition=import_value(r[a]);fallthrough=f.pc
            f.pc=fallthrough if branch else b
            mapped=exit_map()
            f.pc=b if branch else fallthrough
            emit(11,condition,branch,mapped)
        elif op==13:
            arguments=list(r[c:c+d])
            if len(frames)==16:emit(21,3);terminal=True
            else:
                emit(15)
                callee=program.functions[b]
                locals_=[Source(0,0) for _ in range(callee.register_count)]
                locals_[:len(arguments)]=arguments
                frames.append(FrameMap(b,0,a,locals_,[]))
        elif op==14:
            result=r[a]
            if len(frames)==1:emit(13,import_value(result));terminal=True
            else:
                destination=f.return_destination;frames.pop();frames[-1].registers[destination]=result;emit(15)
        elif op==15:f.handlers.append(Handler(a,b));emit(15)
        elif op==16:
            if f.handlers:f.handlers.pop()
            emit(15)
        elif op==17:
            value=import_value(r[a]);emit(19,value,exit_map());terminal=True
    current_site=(1,0)
    if description.end_kind==0 and not terminal:emit(12,exit_map())
    if next_name>32:return CompileError(2)
    if len(code)>128:return CompileError(3)
    if description.end_kind==1:
        if not description.path or last_op!=11 or len(frames)!=len(initial):return CompileError(4)
        for current,original in zip(frames,initial):
            if (current.function,current.pc,current.return_destination,current.handlers)!=(original.function,original.pc,original.return_destination,original.handlers):return CompileError(4)
        declared=set(description.loop_slots)
        for f,(current,original) in enumerate(zip(frames,initial)):
            for r,(end,start) in enumerate(zip(current.registers,original.registers)):
                if (f,r) not in declared and end!=start:return CompileError(4)
        for index,(f,r) in enumerate(description.loop_slots):bindings[index].backedge_source=frames[f].registers[r]
    return Trace(description.late_count,bindings,code,exits,Continuation(program.functions))


def solve_extension(packet: str) -> str:
    mode_text,rest=packet.strip().split(maxsplit=1)
    mode=int(mode_text)
    if mode==0:return solve(rest)
    reader=NumericReader(list(map(int,rest.split())))
    if mode==2:
        trace=reader.block().trace();state=reader.block().snapshot()
        late=[reader.take() for _ in range(reader.take())]
        return run_trace(trace,state,late).output()
    if mode==3:
        state=reader.block().snapshot();continuation=reader.block().continuation()
        return resume(state,continuation).output()
    program_reader=reader.block();program=Program.decode(' '.join(map(str,program_reader.values)))
    description=reader.block().description();state=reader.block().snapshot()
    compiled=compile_trace(program,description)
    if isinstance(compiled,CompileError):return f'1 {compiled.code}'
    tokens=trace_tokens(compiled)
    compiled=NumericReader(tokens).trace()
    output=[0,len(tokens),*tokens]
    for _ in range(2 if mode==4 else 1):
        late=[reader.take() for _ in range(reader.take())]
        observed=list(map(int,run_trace(compiled,state,late).output().split()))
        output += [len(observed),*observed]
    return ' '.join(map(str,output))

# Complete portable linked-trace values.
@dataclass
class Route:
    kind: int
    target: int
@dataclass
class ExitBinding:
    label: int
    route: Route
@dataclass
class LinkedNode:
    entry_frames: list[FrameShape]
    trace: Trace
    routes: list[ExitBinding]
@dataclass
class TraceBundle:
    nodes: list[LinkedNode]
    entry_nodes: list[int]
@dataclass
class SiteBinding:
    kind: int
    index: int
    label: int
    route: Route
@dataclass
class NodeDescription:
    description: TraceDescription
    sites: list[SiteBinding]
@dataclass
class BundleDescription:
    nodes: list[NodeDescription]
    entry_nodes: list[int]
@dataclass
class BundleCompileError:
    node: int
    code: int
@dataclass
class Start:
    kind: int
    node: int
@dataclass
class Event:
    kind: int
    node: int
    detail: int
@dataclass
class LinkedObservable:
    observable: Observable
    late_used: int
    events: list[Event]
@dataclass
class EntryPoint:
    node: int
    frames: list[FrameShape]
@dataclass
class TraceExit:
    exit_index: int
    snapshot: Snapshot
@dataclass
class InterpreterEntry:
    node: int
    snapshot: Snapshot
@dataclass
class TerminalStop:
    observable: Observable


def _shape(frames):
    return [(f.function, f.pc, f.return_destination,
             f.register_count if isinstance(f, FrameShape) else len(f.registers),
             [(h.target,h.destination) for h in f.handlers]) for f in frames]


def _machine_snapshot(machine):
    return Snapshot(machine.program.budget,machine.steps,machine.allocation_credit,
                    0,Value(),machine.heap,machine.globals,machine.emissions,machine.frames)


def advance_interpreter(state, continuation, entries, policy):
    s=copy.deepcopy(state)
    m=Machine(Program(s.budget,s.globals,continuation.functions,[]))
    m.heap,m.frames,m.globals,m.emissions=s.heap,s.frames,s.globals,s.emissions
    m.steps,m.allocation_credit=s.steps,s.allocation_credit
    if s.pending_kind: m.throw(s.pending_value)
    first=True
    selected=None
    def boundary(machine):
        nonlocal first,selected
        lookup=not(first and policy==1)
        first=False
        if lookup:
            shape=_shape(machine.frames)
            for entry in entries:
                if shape==_shape(entry.frames):
                    selected=entry.node
                    return True
        return False
    m.run(boundary)
    if selected is not None: return InterpreterEntry(selected,_machine_snapshot(m))
    return TerminalStop(Observable.machine(m))


class _BoundaryTraceMachine(TraceMachine):
    def leave(self,index,thrown=None):
        return TraceExit(index,self.materialize(index,thrown))


def advance_trace(trace,state,late_inputs):
    result=_BoundaryTraceMachine(trace,state,late_inputs).run()
    return result if isinstance(result,TraceExit) else TerminalStop(result)


def run_bundle(bundle,state,start,late_batches):
    state=copy.deepcopy(state)
    entries=[EntryPoint(i,bundle.nodes[i].entry_frames) for i in bundle.entry_nodes]
    events=[]
    used=0
    target=start.node if start.kind else None
    policy=0
    continuation=bundle.nodes[0].trace.continuation
    while True:
        if target is None:
            stop=advance_interpreter(state,continuation,entries,policy)
            if isinstance(stop,TerminalStop): return LinkedObservable(stop.observable,used,events)
            target,state=stop.node,stop.snapshot
        elif state.steps==state.budget:
            observable=Observable(Status.LIMIT,state.steps,Value(),state.emissions,state.globals,state.heap)
            return LinkedObservable(observable,used,events)
        node=bundle.nodes[target]
        events.append(Event(0,target,used))
        batch=late_batches[used];used+=1
        stop=advance_trace(node.trace,state,batch[:node.trace.late_count])
        if isinstance(stop,TerminalStop): return LinkedObservable(stop.observable,used,events)
        binding=node.routes[stop.exit_index]
        events.append(Event(1,target,binding.label))
        state=stop.snapshot
        route=binding.route
        target=route.target if route.kind==2 else None
        policy=0 if route.kind==1 else 1


def _zero_cycle(bundle):
    edges={}
    registered={repr(_shape(bundle.nodes[i].entry_frames)):i for i in bundle.entry_nodes}
    for i,node in enumerate(bundle.nodes):
        first=node.trace.code[0]
        if first.opcode!=12: continue
        binding=node.routes[first.a]
        if binding.route.kind==2: edges[i]=binding.route.target
        elif binding.route.kind==1:
            key=repr(_shape(node.trace.exits[first.a].frames))
            if key in registered: edges[i]=registered[key]
    cyclic=[]
    for origin in range(len(bundle.nodes)):
        seen=[];current=origin
        while current in edges and current not in seen:
            seen.append(current);current=edges[current]
        if current in seen: cyclic.extend(seen[seen.index(current):])
    return min(cyclic) if cyclic else None


def compile_bundle(program,description):
    nodes=[]
    site_maps=[]
    for index,node in enumerate(description.nodes):
        sites=[]
        trace=compile_trace(program,node.description,sites)
        if isinstance(trace,CompileError): return BundleCompileError(index,trace.code)
        nodes.append(LinkedNode(copy.deepcopy(node.description.entry_frames),trace,[]))
        site_maps.append(sites)
    for index,(node,declared,sites) in enumerate(zip(nodes,description.nodes,site_maps)):
        required=set(sites)
        supplied=[(s.kind,s.index) for s in declared.sites]
        if any(s not in supplied for s in required): return BundleCompileError(index,5)
        if any(s not in required for s in supplied): return BundleCompileError(index,5)
        if len(set(supplied))!=len(supplied) or len({s.label for s in declared.sites})!=len(declared.sites):
            return BundleCompileError(index,5)
        bindings={(s.kind,s.index):ExitBinding(s.label,copy.deepcopy(s.route)) for s in declared.sites}
        node.routes=[bindings[s] for s in sites]
        for map_index,binding in enumerate(node.routes):
            route=binding.route
            if route.kind==2 and _shape(node.trace.exits[map_index].frames)!=_shape(nodes[route.target].entry_frames):
                return BundleCompileError(index,5)
            if route.kind==2 and any(i.opcode==19 and i.b==map_index for i in node.trace.code):
                return BundleCompileError(index,5)
    seen=set()
    for index in description.entry_nodes:
        shape=repr(_shape(nodes[index].entry_frames))
        if shape in seen: return BundleCompileError(index,7)
        seen.add(shape)
    bundle=TraceBundle(nodes,list(description.entry_nodes))
    cycle=_zero_cycle(bundle)
    return BundleCompileError(cycle,6) if cycle is not None else bundle


def _shape_tokens(frames):
    out=[len(frames)]
    for f in frames:
        out += [f.function,f.pc,f.return_destination,f.register_count,len(f.handlers)]
        for h in f.handlers: out += [h.target,h.destination]
    return out


def _read_shapes(reader):
    frames=[]
    for _ in range(reader.take()):
        f,pc,dest,count=reader.take(),reader.take(),reader.take(),reader.take()
        frames.append(FrameShape(f,pc,dest,count,reader.handlers()))
    return frames


def bundle_tokens(bundle):
    out=[1,len(bundle.nodes)]
    for node in bundle.nodes:
        trace=trace_tokens(node.trace)
        out += [*_shape_tokens(node.entry_frames),len(trace),*trace,len(node.routes)]
        for b in node.routes: out += [b.label,b.route.kind,b.route.target]
    return out+[len(bundle.entry_nodes),*bundle.entry_nodes]


def decode_bundle(tokens):
    reader=NumericReader(tokens);assert reader.take()==1
    nodes=[]
    for _ in range(reader.take()):
        frames=_read_shapes(reader);trace=reader.block().trace()
        routes=[ExitBinding(reader.take(),Route(reader.take(),reader.take())) for _ in range(reader.take())]
        nodes.append(LinkedNode(frames,trace,routes))
    entries=[reader.take() for _ in range(reader.take())]
    assert reader.position==len(tokens)
    return TraceBundle(nodes,entries)


def _read_bundle_description(reader):
    assert reader.take()==1
    nodes=[]
    for _ in range(reader.take()):
        description=reader.block().description()
        sites=[SiteBinding(reader.take(),reader.take(),reader.take(),Route(reader.take(),reader.take())) for _ in range(reader.take())]
        nodes.append(NodeDescription(description,sites))
    return BundleDescription(nodes,[reader.take() for _ in range(reader.take())])


_old_solve_extension=solve_extension

def solve_extension(packet):
    if int(packet.split(maxsplit=1)[0])!=5: return _old_solve_extension(packet)
    reader=NumericReader(list(map(int,packet.split())));reader.take();action=reader.take()
    if action==0: bundle=decode_bundle(reader.block().values)
    else:
        program=Program.decode(' '.join(map(str,reader.block().values)))
        bundle=compile_bundle(program,_read_bundle_description(reader.block()))
        if isinstance(bundle,BundleCompileError): return f'1 {bundle.node} {bundle.code}'
    bundle=decode_bundle(bundle_tokens(bundle))
    count=reader.take();out=[0,count]
    for _ in range(count):
        state=reader.block().snapshot();start=Start(reader.take(),reader.take())
        late=[[reader.take() for _ in range(8)] for _ in range(reader.take())]
        result=run_bundle(bundle,state,start,late)
        observed=list(map(int,result.observable.output().split()))
        values=[len(observed),*observed,result.late_used,len(result.events)]
        for e in result.events: values += [e.kind,e.node,e.detail]
        out += [len(values),*values]
    return ' '.join(map(str,out))
