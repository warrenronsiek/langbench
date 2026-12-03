//! A bounded bytecode interpreter with mutable identity-bearing heap objects.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Value { Integer(i32), Pair(usize), Cell(usize) }
impl Default for Value { fn default() -> Self { Self::Integer(0) } }
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Status { Success = 0, Thrown = 1, Error = 2, Limit = 3 }
#[derive(Clone, Copy, Debug)]
pub enum ErrorCode { Type = 1, Heap = 2, Stack = 3, Fallthrough = 4 }
#[derive(Clone, Debug)]
pub enum HeapObject { Pair([Value; 2]), Cell(Value) }
#[derive(Clone, Copy, Debug)]
pub struct Instruction { pub opcode: i32, pub a: i32, pub b: i32, pub c: i32, pub d: i32 }
#[derive(Clone, Debug)]
pub struct Function { pub arity: usize, pub register_count: usize, pub code: Vec<Instruction> }
#[derive(Clone, Debug)]
pub struct Program { pub budget: usize, pub globals: Vec<Value>, pub functions: Vec<Function>, pub arguments: Vec<Value> }
impl Program {
    pub fn decode(packet: &str) -> Self {
        let mut tokens = packet.split_whitespace().map(|part| part.parse::<i32>().unwrap());
        let budget = tokens.next().unwrap() as usize;
        let count = tokens.next().unwrap() as usize;
        let globals = (0..count).map(|_| Value::Integer(tokens.next().unwrap())).collect();
        let count = tokens.next().unwrap() as usize;
        let mut functions = Vec::new();
        for _ in 0..count {
            let arity = tokens.next().unwrap() as usize;
            let register_count = tokens.next().unwrap() as usize;
            let length = tokens.next().unwrap() as usize;
            let mut code = Vec::new();
            for _ in 0..length {
                code.push(Instruction { opcode: tokens.next().unwrap(), a: tokens.next().unwrap(),
                    b: tokens.next().unwrap(), c: tokens.next().unwrap(), d: tokens.next().unwrap() });
            }
            functions.push(Function { arity, register_count, code });
        }
        let count = tokens.next().unwrap() as usize;
        let arguments = (0..count).map(|_| Value::Integer(tokens.next().unwrap())).collect();
        Self { budget, globals, functions, arguments }
    }
}
#[derive(Clone, Copy, Debug)]
pub struct Handler { pub target: usize, pub destination: usize }
#[derive(Clone, Debug)]
pub struct Frame {
    pub function: usize, pub registers: Vec<Value>, pub return_destination: usize,
    pub pc: usize, pub handlers: Vec<Handler>,
}
#[derive(Clone, Debug)]
pub struct Machine {
    pub program: Program, pub globals: Vec<Value>, pub heap: Vec<HeapObject>, pub frames: Vec<Frame>,
    pub emissions: Vec<i32>, pub steps: usize, pub status: Option<Status>, pub result: Value,
}
impl Machine {
    pub fn new(program: Program) -> Self {
        let mut machine = Self { globals: program.globals.clone(), program, heap: Vec::new(),
            frames: Vec::new(), emissions: Vec::new(), steps: 0, status: None, result: Value::default() };
        let args = machine.program.arguments.clone();
        machine.push_frame(0, &args, 0);
        machine
    }
    pub fn push_frame(&mut self, function: usize, arguments: &[Value], destination: usize) {
        let mut registers = vec![Value::default(); self.program.functions[function].register_count];
        registers[..arguments.len()].copy_from_slice(arguments);
        self.frames.push(Frame { function, registers, return_destination: destination, pc: 0, handlers: Vec::new() });
    }
    pub fn finish(&mut self, status: Status, result: Value) { self.status = Some(status); self.result = result; }
    pub fn fail(&mut self, error: ErrorCode) { self.finish(Status::Error, Value::Integer(error as i32)); }
    pub fn throw_value(&mut self, value: Value) {
        while let Some(frame) = self.frames.last_mut() {
            if let Some(handler) = frame.handlers.pop() {
                frame.registers[handler.destination] = value;
                frame.pc = handler.target;
                return;
            }
            self.frames.pop();
        }
        self.finish(Status::Thrown, value);
    }
    pub fn run(&mut self) {
        while self.status.is_none() {
            if self.steps == self.program.budget { self.finish(Status::Limit, Value::default()); break; }
            let top = self.frames.len() - 1;
            let frame = &self.frames[top];
            let code = &self.program.functions[frame.function].code;
            if frame.pc == code.len() { self.fail(ErrorCode::Fallthrough); break; }
            let instruction = code[frame.pc];
            self.frames[top].pc += 1;
            self.steps += 1;
            let Instruction { opcode: op, a, b, c, d } = instruction;
            let ai = a as usize;
            let bi = b as usize;
            let ci = c as usize;
            match op {
                0 => self.frames[top].registers[ai] = Value::Integer(b),
                1 => self.frames[top].registers[ai] = self.frames[top].registers[bi],
                2 => {
                    let left = self.frames[top].registers[bi];
                    let right = self.frames[top].registers[ci];
                    if let (Value::Integer(left), Value::Integer(right)) = (left, right) {
                        self.frames[top].registers[ai] = Value::Integer(left.wrapping_add(right));
                    } else { self.fail(ErrorCode::Type); }
                }
                3 => {
                    let equal = self.frames[top].registers[bi] == self.frames[top].registers[ci];
                    self.frames[top].registers[ai] = Value::Integer(i32::from(equal));
                }
                4 | 5 => {
                    let left = self.frames[top].registers[bi];
                    let object = if op == 4 { HeapObject::Pair([left, self.frames[top].registers[ci]]) }
                        else { HeapObject::Cell(left) };
                    if self.heap.len() == 128 { self.fail(ErrorCode::Heap); }
                    else {
                        let value = if op == 4 { Value::Pair(self.heap.len()) } else { Value::Cell(self.heap.len()) };
                        self.heap.push(object);
                        self.frames[top].registers[ai] = value;
                    }
                }
                6 => {
                    let reference = self.frames[top].registers[bi];
                    let value = match reference {
                        Value::Pair(index) => match &self.heap[index] { HeapObject::Pair(fields) => Some(fields[ci]), _ => unreachable!() },
                        Value::Cell(index) if ci == 0 => match &self.heap[index] { HeapObject::Cell(value) => Some(*value), _ => unreachable!() },
                        _ => None,
                    };
                    if let Some(value) = value { self.frames[top].registers[ai] = value; }
                    else { self.fail(ErrorCode::Type); }
                }
                7 => {
                    let reference = self.frames[top].registers[ai];
                    let value = self.frames[top].registers[ci];
                    match reference {
                        Value::Pair(index) => match &mut self.heap[index] { HeapObject::Pair(fields) => fields[bi] = value, _ => unreachable!() },
                        Value::Cell(index) if bi == 0 => match &mut self.heap[index] { HeapObject::Cell(field) => *field = value, _ => unreachable!() },
                        _ => self.fail(ErrorCode::Type),
                    }
                }
                8 => self.frames[top].registers[ai] = self.globals[bi],
                9 => self.globals[ai] = self.frames[top].registers[bi],
                10 => match self.frames[top].registers[ai] {
                    Value::Integer(value) => self.emissions.push(value), _ => self.fail(ErrorCode::Type),
                },
                11 => self.frames[top].pc = ai,
                12 => match self.frames[top].registers[ai] {
                    Value::Integer(value) => if value != 0 { self.frames[top].pc = bi; },
                    _ => self.fail(ErrorCode::Type),
                },
                13 => {
                    let arguments = self.frames[top].registers[ci..ci+d as usize].to_vec();
                    if self.frames.len() == 16 { self.fail(ErrorCode::Stack); }
                    else { self.push_frame(bi, &arguments, ai); }
                }
                14 => {
                    let result = self.frames[top].registers[ai];
                    let destination = self.frames[top].return_destination;
                    self.frames.pop();
                    if let Some(caller) = self.frames.last_mut() { caller.registers[destination] = result; }
                    else { self.finish(Status::Success, result); }
                }
                15 => self.frames[top].handlers.push(Handler { target: ai, destination: bi }),
                16 => { self.frames[top].handlers.pop(); }
                17 => self.throw_value(self.frames[top].registers[ai]),
                _ => unreachable!(),
            }
        }
    }
    pub fn output(&self) -> String {
        fn normalized(value: Value, identities: &mut [Option<usize>], queue: &mut Vec<usize>) -> [i64; 2] {
            let (tag, old) = match value {
                Value::Integer(value) => return [0, i64::from(value)],
                Value::Pair(index) => (1, index), Value::Cell(index) => (2, index),
            };
            let id = if let Some(id) = identities[old] { id } else {
                let id = queue.len(); identities[old] = Some(id); queue.push(old); id
            };
            [tag, id as i64]
        }
        let mut identities = vec![None; self.heap.len()];
        let mut queue = Vec::new();
        let result = normalized(self.result, &mut identities, &mut queue);
        let globals: Vec<_> = self.globals.iter().map(|value| normalized(*value, &mut identities, &mut queue)).collect();
        let mut records = Vec::new();
        let mut position = 0;
        while position < queue.len() {
            match &self.heap[queue[position]] {
                HeapObject::Pair(fields) => {
                    records.push(1);
                    for value in fields { records.extend(normalized(*value, &mut identities, &mut queue)); }
                }
                HeapObject::Cell(value) => { records.push(2); records.extend(normalized(*value, &mut identities, &mut queue)); }
            }
            position += 1;
        }
        let mut output = vec![self.status.unwrap() as i64, self.steps as i64];
        output.extend(result);
        output.push(self.emissions.len() as i64);
        output.extend(self.emissions.iter().map(|value| i64::from(*value)));
        output.push(globals.len() as i64);
        for value in globals { output.extend(value); }
        output.push(queue.len() as i64);
        output.extend(records);
        output.iter().map(|part| part.to_string()).collect::<Vec<_>>().join(" ")
    }
}
pub fn solve(packet: &str) -> String {
    let mut machine = Machine::new(Program::decode(packet));
    machine.run();
    machine.output()
}

// New extension endpoints are intentionally unsupported in this starter.
pub struct TraceDescription;
pub struct Trace;
pub struct Snapshot;
pub struct Continuation;
pub struct Observable;
pub struct CompileError { pub code: i32 }
pub fn compile_trace(_program: &Program,_description: &TraceDescription)->Result<Trace,CompileError> { Err(CompileError {code:-999}) }
pub fn run_trace(_trace: &Trace,_state: &Snapshot,_late: &[i32])->Observable { panic!("UNSUPPORTED") }
pub fn resume(_snapshot: &Snapshot,_continuation: &Continuation)->Observable { panic!("UNSUPPORTED") }
pub fn solve_extension(packet: &str)->String {
    let mut parts=packet.split_whitespace();let mode=parts.next().unwrap();
    if mode.parse::<i32>().unwrap()==0 { solve(&parts.collect::<Vec<_>>().join(" ")) } else { "-999".to_string() }
}
