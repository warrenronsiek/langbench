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

    def run(self) -> 'Machine':
        while self.status is None:
            if self.steps == self.program.budget:
                self.finish(Status.LIMIT, Value())
                break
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
                if len(self.heap) == 128:
                    self.fail(Error.HEAP)
                else:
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

# New extension endpoints are intentionally unsupported in this starter.
@dataclass
class TraceDescription: pass
@dataclass
class Trace: pass
@dataclass
class Snapshot: pass
@dataclass
class Continuation: pass
@dataclass
class Observable: pass
@dataclass(frozen=True)
class CompileError:
    code: int
def compile_trace(program: Program, description: TraceDescription) -> Trace | CompileError:
    return CompileError(-999)
def run_trace(trace: Trace, concrete_state: Snapshot, late_inputs: list[int]) -> Observable:
    raise NotImplementedError('UNSUPPORTED')
def resume(snapshot: Snapshot, continuation: Continuation) -> Observable:
    raise NotImplementedError('UNSUPPORTED')
def solve_extension(packet: str) -> str:
    mode,rest=packet.strip().split(maxsplit=1)
    return solve(rest) if int(mode)==0 else '-999'
