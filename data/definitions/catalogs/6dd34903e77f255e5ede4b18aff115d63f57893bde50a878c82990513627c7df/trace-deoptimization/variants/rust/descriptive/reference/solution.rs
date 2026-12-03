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
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Handler { pub target: usize, pub destination: usize }
#[derive(Clone, Debug)]
pub struct Frame {
    pub function: usize, pub registers: Vec<Value>, pub return_destination: usize,
    pub pc: usize, pub handlers: Vec<Handler>,
}
#[derive(Clone, Debug)]
pub struct Machine {
    pub program: Program, pub globals: Vec<Value>, pub heap: Vec<HeapObject>, pub frames: Vec<Frame>,
    pub emissions: Vec<i32>, pub steps: usize, pub allocation_credit: usize, pub status: Option<Status>, pub result: Value,
}
impl Machine {
    pub fn new(program: Program) -> Self {
        let mut machine = Self { globals: program.globals.clone(), program, heap: Vec::new(),
            frames: Vec::new(), emissions: Vec::new(), steps: 0, allocation_credit: 0, status: None, result: Value::default() };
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
    pub fn step(&mut self) {
            if self.steps == self.program.budget { self.finish(Status::Limit, Value::default()); return; }
            let top = self.frames.len() - 1;
            let frame = &self.frames[top];
            let code = &self.program.functions[frame.function].code;
            if frame.pc == code.len() { self.fail(ErrorCode::Fallthrough); return; }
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
                    if self.allocation_credit == 128 { self.fail(ErrorCode::Heap); }
                    else {
                        self.allocation_credit += 1;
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
    pub fn run(&mut self) { while self.status.is_none() {self.step();} }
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

// Portable trace and snapshot domain records.
use std::collections::BTreeMap;
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub struct Source { pub kind: i32, pub x: i32, pub y: i32 }
impl Source { pub fn new(kind: i32,x: i32,y: i32)->Self {Self {kind,x,y}} pub fn ssa(name: usize)->Self {Self::new(1,name as i32,0)} }
#[derive(Clone, Debug)]
pub struct Binding { pub destination: usize, pub entry_source: Source, pub backedge_source: Source }
pub type TraceInstruction = Instruction;
#[derive(Clone, Debug)]
pub struct FrameMap { pub function: usize, pub pc: usize, pub return_destination: usize, pub registers: Vec<Source>, pub handlers: Vec<Handler> }
#[derive(Clone, Debug)]
pub struct ExitMap { pub frames: Vec<FrameMap> }
#[derive(Clone, Debug)]
pub struct Continuation { pub functions: Vec<Function> }
#[derive(Clone, Debug)]
pub struct Trace { pub late_count: usize, pub bindings: Vec<Binding>, pub code: Vec<TraceInstruction>, pub exits: Vec<ExitMap>, pub continuation: Continuation }
#[derive(Clone, Debug)]
pub struct Snapshot { pub budget: usize, pub steps: usize, pub allocation_credit: usize, pub pending_kind: usize, pub pending_value: Value, pub heap: Vec<HeapObject>, pub globals: Vec<Value>, pub emissions: Vec<i32>, pub frames: Vec<Frame> }
#[derive(Clone, Debug)]
pub struct FrameShape { pub function: usize, pub pc: usize, pub return_destination: usize, pub register_count: usize, pub handlers: Vec<Handler> }
#[derive(Clone, Debug)]
pub struct TraceDescription { pub late_count: usize, pub entry_frames: Vec<FrameShape>, pub late_bindings: Vec<(usize,usize,usize)>, pub loop_slots: Vec<(usize,usize)>, pub end_kind: usize, pub path: Vec<(i32,i32)> }
#[derive(Clone, Copy, Debug)]
pub struct CompileError { pub code: i32 }
#[derive(Clone, Debug)]
pub struct Observable { pub status: Status, pub steps: usize, pub result: Value, pub emissions: Vec<i32>, pub globals: Vec<Value>, pub heap: Vec<HeapObject> }
impl Observable {
    pub fn output(&self)->String {
        let machine=Machine { program: Program {budget:0,globals:Vec::new(),functions:Vec::new(),arguments:Vec::new()},
            globals:self.globals.clone(),heap:self.heap.clone(),frames:Vec::new(),emissions:self.emissions.clone(),steps:self.steps,
            allocation_credit:0,status:Some(self.status),result:self.result };
        machine.output()
    }
    fn machine(machine: Machine)->Self { Self {status:machine.status.unwrap(),steps:machine.steps,result:machine.result,emissions:machine.emissions,globals:machine.globals,heap:machine.heap} }
}
pub struct NumericReader { pub values: Vec<i32>, pub position: usize }
impl NumericReader {
    pub fn new(values: Vec<i32>)->Self {Self {values,position:0}}
    pub fn take(&mut self)->i32 {let value=self.values[self.position];self.position+=1;value}
    pub fn count(&mut self)->usize {self.take() as usize}
    pub fn block(&mut self)->Self {let length=self.count();let start=self.position;self.position+=length;Self::new(self.values[start..start+length].to_vec())}
    pub fn value(&mut self)->Value {let tag=self.take();let payload=self.take();match tag {0=>Value::Integer(payload),1=>Value::Pair(payload as usize),2=>Value::Cell(payload as usize),_=>unreachable!()}}
    pub fn source(&mut self)->Source {Source::new(self.take(),self.take(),self.take())}
    pub fn handlers(&mut self)->Vec<Handler> {(0..self.count()).map(|_|Handler {target:self.count(),destination:self.count()}).collect()}
    pub fn continuation(&mut self)->Continuation {
        let mut functions=Vec::new();
        for _ in 0..self.count() {
            let arity=self.count();let register_count=self.count();let length=self.count();
            let code=(0..length).map(|_|Instruction {opcode:self.take(),a:self.take(),b:self.take(),c:self.take(),d:self.take()}).collect();
            functions.push(Function {arity,register_count,code});
        }
        Continuation {functions}
    }
    pub fn snapshot(&mut self)->Snapshot {
        let budget=self.count();let steps=self.count();let allocation_credit=self.count();let pending_kind=self.count();let pending_value=self.value();
        let mut heap=Vec::new();
        for _ in 0..self.count() {let tag=self.take();heap.push(if tag==1 {HeapObject::Pair([self.value(),self.value()])} else {HeapObject::Cell(self.value())});}
        let globals=(0..self.count()).map(|_|self.value()).collect();let emissions=(0..self.count()).map(|_|self.take()).collect();let mut frames=Vec::new();
        for _ in 0..self.count() {let function=self.count();let pc=self.count();let return_destination=self.count();let count=self.count();let registers=(0..count).map(|_|self.value()).collect();let handlers=self.handlers();frames.push(Frame {function,pc,return_destination,registers,handlers});}
        Snapshot {budget,steps,allocation_credit,pending_kind,pending_value,heap,globals,emissions,frames}
    }
    pub fn frame_map(&mut self)->FrameMap {let function=self.count();let pc=self.count();let return_destination=self.count();let count=self.count();let registers=(0..count).map(|_|self.source()).collect();let handlers=self.handlers();FrameMap {function,pc,return_destination,registers,handlers}}
    pub fn trace(&mut self)->Trace {
        let late_count=self.count();let bindings=(0..self.count()).map(|_|Binding {destination:self.count(),entry_source:self.source(),backedge_source:self.source()}).collect();
        let code=(0..self.count()).map(|_|Instruction {opcode:self.take(),a:self.take(),b:self.take(),c:self.take(),d:self.take()}).collect();
        let exits=(0..self.count()).map(|_|ExitMap {frames:(0..self.count()).map(|_|self.frame_map()).collect()}).collect();
        Trace {late_count,bindings,code,exits,continuation:self.continuation()}
    }
    pub fn description(&mut self)->TraceDescription {
        let late_count=self.count();let mut entry_frames=Vec::new();
        for _ in 0..self.count() {let function=self.count();let pc=self.count();let return_destination=self.count();let register_count=self.count();let handlers=self.handlers();entry_frames.push(FrameShape {function,pc,return_destination,register_count,handlers});}
        let late_bindings=(0..self.count()).map(|_|(self.count(),self.count(),self.count())).collect();
        let loop_slots=(0..self.count()).map(|_|(self.count(),self.count())).collect();let end_kind=self.count();
        let path=(0..self.count()).map(|_|(self.take(),self.take())).collect();
        TraceDescription {late_count,entry_frames,late_bindings,loop_slots,end_kind,path}
    }
}
fn value_numbers(value: Value)->[i32;2] {match value {Value::Integer(v)=>[0,v],Value::Pair(i)=>[1,i as i32],Value::Cell(i)=>[2,i as i32]}}
fn source_numbers(source: Source)->[i32;3] {[source.kind,source.x,source.y]}
fn handler_numbers(out: &mut Vec<i32>,handlers: &[Handler]) {out.push(handlers.len() as i32);for h in handlers {out.extend([h.target as i32,h.destination as i32]);}}
pub fn continuation_tokens(continuation: &Continuation)->Vec<i32> {
    let mut out=vec![continuation.functions.len() as i32];
    for f in &continuation.functions {out.extend([f.arity as i32,f.register_count as i32,f.code.len() as i32]);for i in &f.code {out.extend([i.opcode,i.a,i.b,i.c,i.d]);}}
    out
}
pub fn trace_tokens(trace: &Trace)->Vec<i32> {
    let mut out=vec![trace.late_count as i32,trace.bindings.len() as i32];
    for b in &trace.bindings {out.push(b.destination as i32);out.extend(source_numbers(b.entry_source));out.extend(source_numbers(b.backedge_source));}
    out.push(trace.code.len() as i32);for i in &trace.code {out.extend([i.opcode,i.a,i.b,i.c,i.d]);}
    out.push(trace.exits.len() as i32);
    for e in &trace.exits {out.push(e.frames.len() as i32);for f in &e.frames {out.extend([f.function as i32,f.pc as i32,f.return_destination as i32,f.registers.len() as i32]);for s in &f.registers {out.extend(source_numbers(*s));}handler_numbers(&mut out,&f.handlers);}}
    out.extend(continuation_tokens(&trace.continuation));out
}
pub fn snapshot_tokens(state: &Snapshot)->Vec<i32> {
    let mut out=vec![state.budget as i32,state.steps as i32,state.allocation_credit as i32,state.pending_kind as i32];out.extend(value_numbers(state.pending_value));out.push(state.heap.len() as i32);
    for obj in &state.heap {match obj {HeapObject::Pair(fields)=>{out.push(1);for v in fields {out.extend(value_numbers(*v));}},HeapObject::Cell(v)=>{out.push(2);out.extend(value_numbers(*v));}}}
    out.push(state.globals.len() as i32);for v in &state.globals {out.extend(value_numbers(*v));}
    out.push(state.emissions.len() as i32);out.extend(&state.emissions);out.push(state.frames.len() as i32);
    for f in &state.frames {out.extend([f.function as i32,f.pc as i32,f.return_destination as i32,f.registers.len() as i32]);for v in &f.registers {out.extend(value_numbers(*v));}handler_numbers(&mut out,&f.handlers);}
    out
}
pub fn resume(snapshot: &Snapshot,continuation: &Continuation)->Observable {
    let state=snapshot.clone();let mut machine=Machine::new(Program {budget:state.budget,globals:state.globals.clone(),functions:continuation.functions.clone(),arguments:Vec::new()});
    machine.heap=state.heap;machine.frames=state.frames;machine.globals=state.globals;machine.emissions=state.emissions;machine.steps=state.steps;machine.allocation_credit=state.allocation_credit;
    if state.pending_kind==1 {machine.throw_value(state.pending_value);}
    machine.run();Observable::machine(machine)
}
#[derive(Clone, Debug)]
pub struct VirtualObject {pub tag: i32,pub fields: Vec<Value>,pub backing: Option<usize>}
pub struct TraceMachine {pub trace: Trace,pub state: Snapshot,pub late_inputs: Vec<i32>,pub entry_locals: Vec<Vec<Value>>,pub registers: [Value;32],pub virtuals: Vec<VirtualObject>}
fn reference(value: Value)->Option<(i32,usize)> {match value {Value::Integer(_)=>None,Value::Pair(i)=>Some((1,i)),Value::Cell(i)=>Some((2,i))}}
fn object_value(tag: i32,index: usize)->Value {if tag==1 {Value::Pair(index)} else {Value::Cell(index)}}
fn object_fields(object: &HeapObject)->Vec<Value> {match object {HeapObject::Pair(v)=>v.to_vec(),HeapObject::Cell(v)=>vec![*v]}}
fn object_new(tag: i32,values: &[Value])->HeapObject {if tag==1 {HeapObject::Pair([values[0],values[1]])} else {HeapObject::Cell(values[0])}}
impl TraceMachine {
    pub fn new(trace: &Trace,state: &Snapshot,late: &[i32])->Self {
        let mut machine=Self {trace:trace.clone(),state:state.clone(),late_inputs:late.to_vec(),entry_locals:state.frames.iter().map(|f|f.registers.clone()).collect(),registers:[Value::default();32],virtuals:Vec::new()};
        for b in &trace.bindings {machine.registers[b.destination]=machine.source(b.entry_source);}machine
    }
    pub fn source(&self,s: Source)->Value {match s.kind {0=>Value::Integer(s.x),1=>self.registers[s.x as usize],2=>self.entry_locals[s.x as usize][s.y as usize],3=>Value::Integer(self.late_inputs[s.x as usize]),_=>unreachable!()}}
    pub fn resolved(&self,value: Value)->Value {if let Some((tag,index))=reference(value) {if index>=128 {if let Some(backing)=self.virtuals[index-128].backing {return object_value(tag,backing);}}}value}
    fn discover(&mut self,value: Value,pending: &mut Vec<usize>) {
        if let Some((tag,index))=reference(value) {if index>=128 {let index=index-128;if self.virtuals[index].backing.is_none() {self.virtuals[index].backing=Some(self.state.heap.len());let count=self.virtuals[index].fields.len();self.state.heap.push(object_new(tag,&vec![Value::default();count]));pending.push(index);}}}
    }
    pub fn escape(&mut self,roots: &[Value])->Vec<Value> {
        let mut pending=Vec::new();for value in roots {self.discover(*value,&mut pending);}
        let mut position=0;while position<pending.len() {let fields=self.virtuals[pending[position]].fields.clone();for value in fields {self.discover(value,&mut pending);}position+=1;}
        for index in pending {let object=&self.virtuals[index];let fields:Vec<_>=object.fields.iter().map(|v|self.resolved(*v)).collect();self.state.heap[object.backing.unwrap()]=object_new(object.tag,&fields);}
        roots.iter().map(|v|self.resolved(*v)).collect()
    }
    pub fn get(&self,value: Value,index: usize)->Result<Value,ErrorCode> {
        let value=self.resolved(value);let (tag,object)=reference(value).ok_or(ErrorCode::Type)?;
        if tag==2 && index==1 {return Err(ErrorCode::Type);}
        if object>=128 {Ok(self.virtuals[object-128].fields[index])} else {Ok(object_fields(&self.state.heap[object])[index])}
    }
    pub fn set(&mut self,target: Value,index: usize,value: Value)->Result<(),ErrorCode> {
        let target=self.resolved(target);let (tag,object)=reference(target).ok_or(ErrorCode::Type)?;
        if tag==2 && index==1 {return Err(ErrorCode::Type);}
        if object>=128 {self.virtuals[object-128].fields[index]=value;}
        else {let value=self.escape(&[value])[0];match &mut self.state.heap[object] {HeapObject::Pair(fields)=>fields[index]=value,HeapObject::Cell(field)=>*field=value,}}
        Ok(())
    }
    pub fn allocate(&mut self,tag: i32,fields: &[Value],policy: usize)->Result<Value,ErrorCode> {
        if self.state.allocation_credit==128 {return Err(ErrorCode::Heap);}self.state.allocation_credit+=1;
        if policy==0 && self.virtuals.len()<32 {let index=self.virtuals.len();self.virtuals.push(VirtualObject {tag,fields:fields.to_vec(),backing:None});return Ok(object_value(tag,128+index));}
        let fields=self.escape(fields);let index=self.state.heap.len();self.state.heap.push(object_new(tag,&fields));Ok(object_value(tag,index))
    }
    pub fn materialize(&mut self,index: usize,thrown: Option<Value>)->Snapshot {
        let mut frames:Vec<_>=self.trace.exits[index].frames.iter().map(|f|Frame {function:f.function,pc:f.pc,return_destination:f.return_destination,registers:f.registers.iter().map(|s|self.source(*s)).collect(),handlers:f.handlers.clone()}).collect();
        let mut roots:Vec<_>=frames.iter().flat_map(|f|f.registers.iter().copied()).collect();roots.extend(&self.state.globals);if let Some(v)=thrown {roots.push(v);}self.escape(&roots);
        for f in &mut frames {f.registers=f.registers.iter().map(|v|self.resolved(*v)).collect();}
        let snapshot=Snapshot {budget:self.state.budget,steps:self.state.steps,allocation_credit:self.state.allocation_credit,pending_kind:usize::from(thrown.is_some()),pending_value:thrown.map(|v|self.resolved(v)).unwrap_or_default(),heap:self.state.heap.clone(),globals:self.state.globals.clone(),emissions:self.state.emissions.clone(),frames};
        NumericReader::new(snapshot_tokens(&snapshot)).snapshot()
    }
    pub fn finish(&mut self,status: Status,result: Value)->Observable {let result=self.escape(&[result])[0];Observable {status,steps:self.state.steps,result,emissions:self.state.emissions.clone(),globals:self.state.globals.clone(),heap:self.state.heap.clone()}}
    fn error(&mut self,error: ErrorCode)->Observable {self.finish(Status::Error,Value::Integer(error as i32))}
    pub fn leave(&mut self,index:usize,thrown:Option<Value>)->Observable {resume(&self.materialize(index,thrown),&self.trace.continuation)}
    fn exit_stop(&mut self,index:usize,thrown:Option<Value>)->TraceStop {TraceStop::Exit(TraceExit{exit_index:index,snapshot:self.materialize(index,thrown)})}
    fn terminal_stop(&mut self,status:Status,result:Value)->TraceStop {TraceStop::Terminal(TerminalStop{observable:self.finish(status,result)})}
    fn error_stop(&mut self,error:ErrorCode)->TraceStop {TraceStop::Terminal(TerminalStop{observable:self.error(error)})}
    pub fn run(&mut self)->Observable {match self.advance(){TraceStop::Exit(e)=>resume(&e.snapshot,&self.trace.continuation),TraceStop::Terminal(t)=>t.observable}}
    pub fn advance(&mut self)->TraceStop {
        let mut pc=0;
        loop {
            if self.state.steps==self.state.budget {return self.terminal_stop(Status::Limit,Value::default());}
            if pc==self.trace.code.len() {return self.error_stop(ErrorCode::Fallthrough);}
            let Instruction {opcode:op,a,b,c,d}=self.trace.code[pc];pc+=1;if op!=12 {self.state.steps+=1;}
            let ai=a as usize;let bi=b as usize;let ci=c as usize;
            match op {
                0=>self.registers[ai]=Value::Integer(b),1=>self.registers[ai]=self.registers[bi],
                2=>{if let (Value::Integer(left),Value::Integer(right))=(self.registers[bi],self.registers[ci]) {self.registers[ai]=Value::Integer(left.wrapping_add(right));} else {return self.error_stop(ErrorCode::Type);}},
                3=>self.registers[ai]=Value::Integer(i32::from(self.resolved(self.registers[bi])==self.resolved(self.registers[ci]))),
                4|5|16|17=>{let pair=op==4||op==16;let fields=if pair {vec![self.registers[bi],self.registers[ci]]} else {vec![self.registers[bi]]};match self.allocate(if pair {1} else {2},&fields,if op==4||op==5 {0} else {1}) {Ok(v)=>self.registers[ai]=v,Err(e)=>return self.error_stop(e)}},
                6=>match self.get(self.registers[bi],ci) {Ok(v)=>self.registers[ai]=v,Err(e)=>return self.error_stop(e)},
                7=>if let Err(e)=self.set(self.registers[ai],bi,self.registers[ci]) {return self.error_stop(e);},
                8=>self.registers[ai]=self.state.globals[bi],9=>self.state.globals[ai]=self.escape(&[self.registers[bi]])[0],
                10=>match self.registers[ai] {Value::Integer(v)=>self.state.emissions.push(v),_=>return self.error_stop(ErrorCode::Type)},
                11=>match self.registers[ai] {Value::Integer(v)=>if i32::from(v!=0)!=b {return self.exit_stop(ci,None);},_=>return self.error_stop(ErrorCode::Type)},
                12=>return self.exit_stop(ai,None),13=>return self.terminal_stop(Status::Success,self.registers[ai]),
                14=>{let values:Vec<_>=self.trace.bindings.iter().map(|binding|self.source(binding.backedge_source)).collect();self.registers=[Value::default();32];for (binding,value) in self.trace.bindings.iter().zip(values) {self.registers[binding.destination]=value;}pc=0;},
                15=>{},18=>if value_numbers(self.registers[ai])[0]!=b {return self.exit_stop(ci,None);},19=>return self.exit_stop(bi,Some(self.registers[ai])),
                20=>if i32::from(self.resolved(self.registers[ai])==self.resolved(self.registers[bi]))!=c {return self.exit_stop(d as usize,None);},
                21=>return self.terminal_stop(Status::Error,Value::Integer(a)),_=>unreachable!(),
            }
        }
    }
}
pub fn run_trace(trace: &Trace,state: &Snapshot,late: &[i32])->Observable {TraceMachine::new(trace,state,late).run()}

struct TraceCompiler {frames: Vec<FrameMap>,bindings: Vec<Binding>,imports: BTreeMap<Source,usize>,code: Vec<Instruction>,exits: Vec<ExitMap>,next_name: usize,sites:Vec<(usize,usize)>,current_site:(usize,usize)}
impl TraceCompiler {
    fn import(&mut self,source: Source)->usize {
        if source.kind==1 {return source.x as usize;}
        if let Some(name)=self.imports.get(&source) {return *name;}
        let name=self.fresh();self.imports.insert(source,name);self.bindings.push(Binding {destination:name,entry_source:source,backedge_source:Source::ssa(name)});name
    }
    fn fresh(&mut self)->usize {let result=self.next_name;self.next_name+=1;result}
    fn emit(&mut self,opcode: i32,a: i32,b: i32,c: i32,d: i32) {self.code.push(Instruction {opcode,a,b,c,d});}
    fn map(&mut self)->usize {self.sites.push(self.current_site);let result=self.exits.len();self.exits.push(ExitMap {frames:self.frames.clone()});result}
}
pub fn compile_trace(program:&Program,description:&TraceDescription)->Result<Trace,CompileError>{compile_trace_sites(program,description,&mut Vec::new())}
fn compile_trace_sites(program: &Program,description: &TraceDescription,sites:&mut Vec<(usize,usize)>)->Result<Trace,CompileError> {
    let frames=description.entry_frames.iter().enumerate().map(|(index,f)|FrameMap {function:f.function,pc:f.pc,return_destination:f.return_destination,registers:(0..f.register_count).map(|r|Source::new(2,index as i32,r as i32)).collect(),handlers:f.handlers.clone()}).collect();
    let mut c=TraceCompiler {frames,bindings:Vec::new(),imports:BTreeMap::new(),code:Vec::new(),exits:Vec::new(),next_name:0,sites:Vec::new(),current_site:(0,0)};
    for (f,r,late) in &description.late_bindings {c.frames[*f].registers[*r]=Source::new(3,*late as i32,0);}
    for (f,r) in &description.loop_slots {let name=c.fresh();c.bindings.push(Binding {destination:name,entry_source:c.frames[*f].registers[*r],backedge_source:Source::ssa(name)});c.frames[*f].registers[*r]=Source::ssa(name);}
    let initial=c.frames.clone();let mut terminal=false;let mut last_op=-1;
    for (index,(branch,policy)) in description.path.iter().copied().enumerate() {
        c.current_site=(0,index);
        if terminal {return Err(CompileError {code:1});}
        let top=c.frames.len()-1;let function=&program.functions[c.frames[top].function];
        if c.frames[top].pc==function.code.len() {return Err(CompileError {code:1});}
        let Instruction {opcode:op,a,b,c:operand_c,d}=function.code[c.frames[top].pc];c.frames[top].pc+=1;last_op=op;
        let ai=a as usize;let bi=b as usize;let ci=operand_c as usize;
        let valid=if op==12 {policy==0&&(branch==0||branch==1)} else if op==4||op==5 {branch==0&&(policy==0||policy==1)} else {branch==0&&policy==0};
        if !valid {return Err(CompileError {code:1});}
        match op {
            0=>{c.frames[top].registers[ai]=Source::new(0,b,0);c.emit(15,0,0,0,0);},
            1=>{c.frames[top].registers[ai]=c.frames[top].registers[bi];c.emit(15,0,0,0,0);},
            2|3|4|5|6|8=>{
                let destination;
                if op==8 {destination=c.fresh();c.emit(8,destination as i32,b,0,0);}
                else {
                    let source=c.frames[top].registers[bi];let left=c.import(source);
                    let right=if op==2||op==3||op==4 {let source=c.frames[top].registers[ci];c.import(source) as i32} else if op==6 {operand_c} else {0};
                    destination=c.fresh();let target=if (op==4||op==5)&&policy==1 {op+12} else {op};c.emit(target,destination as i32,left as i32,right,0);
                }
                c.frames[top].registers[ai]=Source::ssa(destination);
            }
            7=>{let target_source=c.frames[top].registers[ai];let target=c.import(target_source);let value_source=c.frames[top].registers[ci];let value=c.import(value_source);c.emit(7,target as i32,b,value as i32,0);},
            9=>{let source=c.frames[top].registers[bi];let value=c.import(source);c.emit(9,a,value as i32,0,0);},
            10=>{let source=c.frames[top].registers[ai];let value=c.import(source);c.emit(10,value as i32,0,0,0);},
            11=>{c.frames[top].pc=ai;c.emit(if description.end_kind==1&&index+1==description.path.len() {14} else {15},0,0,0,0);},
            12=>{let source=c.frames[top].registers[ai];let condition=c.import(source);let fallthrough=c.frames[top].pc;c.frames[top].pc=if branch!=0 {fallthrough} else {bi};let mapped=c.map();c.frames[top].pc=if branch!=0 {bi} else {fallthrough};c.emit(11,condition as i32,branch,mapped as i32,0);},
            13=>{
                let arguments=c.frames[top].registers[ci..ci+d as usize].to_vec();
                if c.frames.len()==16 {c.emit(21,3,0,0,0);terminal=true;}
                else {c.emit(15,0,0,0,0);let mut registers=vec![Source::new(0,0,0);program.functions[bi].register_count];registers[..arguments.len()].copy_from_slice(&arguments);c.frames.push(FrameMap {function:bi,pc:0,return_destination:ai,registers,handlers:Vec::new()});}
            }
            14=>{
                let result=c.frames[top].registers[ai];
                if c.frames.len()==1 {let value=c.import(result);c.emit(13,value as i32,0,0,0);terminal=true;}
                else {let destination=c.frames[top].return_destination;c.frames.pop();c.frames.last_mut().unwrap().registers[destination]=result;c.emit(15,0,0,0,0);}
            }
            15=>{c.frames[top].handlers.push(Handler {target:ai,destination:bi});c.emit(15,0,0,0,0);},
            16=>{c.frames[top].handlers.pop();c.emit(15,0,0,0,0);},
            17=>{let source=c.frames[top].registers[ai];let value=c.import(source);let mapped=c.map();c.emit(19,value as i32,mapped as i32,0,0);terminal=true;},
            _=>unreachable!(),
        }
    }
    c.current_site=(1,0);
    if description.end_kind==0&&!terminal {let mapped=c.map();c.emit(12,mapped as i32,0,0,0);}
    if c.next_name>32 {return Err(CompileError {code:2});}
    if c.code.len()>128 {return Err(CompileError {code:3});}
    if description.end_kind==1 {
        if description.path.is_empty()||last_op!=11||c.frames.len()!=initial.len() {return Err(CompileError {code:4});}
        for (f,(current,original)) in c.frames.iter().zip(&initial).enumerate() {
            if (current.function,current.pc,current.return_destination,&current.handlers)!=(original.function,original.pc,original.return_destination,&original.handlers) {return Err(CompileError {code:4});}
            for (r,(end,start)) in current.registers.iter().zip(&original.registers).enumerate() {if !description.loop_slots.contains(&(f,r))&&end!=start {return Err(CompileError {code:4});}}
        }
        for (index,(f,r)) in description.loop_slots.iter().enumerate() {c.bindings[index].backedge_source=c.frames[*f].registers[*r];}
    }
    *sites=c.sites.clone();
    Ok(Trace {late_count:description.late_count,bindings:c.bindings,code:c.code,exits:c.exits,continuation:Continuation {functions:program.functions.clone()}})
}
fn old_solve_extension(packet: &str)->String {
    let mut parts=packet.split_whitespace();let mode=parts.next().unwrap().parse::<i32>().unwrap();
    let rest=parts.collect::<Vec<_>>().join(" ");if mode==0 {return solve(&rest);}
    let mut reader=NumericReader::new(rest.split_whitespace().map(|p|p.parse().unwrap()).collect());
    if mode==2 {let trace=reader.block().trace();let state=reader.block().snapshot();let late:Vec<_>=(0..reader.count()).map(|_|reader.take()).collect();return run_trace(&trace,&state,&late).output();}
    if mode==3 {let state=reader.block().snapshot();let continuation=reader.block().continuation();return resume(&state,&continuation).output();}
    let program=Program::decode(&reader.block().values.iter().map(|v|v.to_string()).collect::<Vec<_>>().join(" "));
    let description=reader.block().description();let state=reader.block().snapshot();let compiled=match compile_trace(&program,&description) {Ok(t)=>t,Err(e)=>return format!("1 {}",e.code)};
    let tokens=trace_tokens(&compiled);let compiled=NumericReader::new(tokens.clone()).trace();let mut out=vec![0,tokens.len() as i32];out.extend(tokens);
    for _ in 0..if mode==4 {2} else {1} {let late:Vec<_>=(0..reader.count()).map(|_|reader.take()).collect();let observed=run_trace(&compiled,&state,&late).output();let values:Vec<i32>=observed.split_whitespace().map(|p|p.parse().unwrap()).collect();out.push(values.len() as i32);out.extend(values);}
    out.iter().map(|v|v.to_string()).collect::<Vec<_>>().join(" ")
}

#[derive(Clone,Debug)] pub struct Route {pub kind:usize,pub target:usize}
#[derive(Clone,Debug)] pub struct ExitBinding {pub label:usize,pub route:Route}
#[derive(Clone,Debug)] pub struct LinkedNode {pub entry_frames:Vec<FrameShape>,pub trace:Trace,pub routes:Vec<ExitBinding>}
#[derive(Clone,Debug)] pub struct TraceBundle {pub nodes:Vec<LinkedNode>,pub entry_nodes:Vec<usize>}
#[derive(Clone,Debug)] pub struct SiteBinding {pub kind:usize,pub index:usize,pub label:usize,pub route:Route}
#[derive(Clone,Debug)] pub struct NodeDescription {pub description:TraceDescription,pub sites:Vec<SiteBinding>}
#[derive(Clone,Debug)] pub struct BundleDescription {pub nodes:Vec<NodeDescription>,pub entry_nodes:Vec<usize>}
#[derive(Clone,Debug)] pub struct BundleCompileError {pub node:usize,pub code:usize}
#[derive(Clone,Debug)] pub struct Start {pub kind:usize,pub node:usize}
#[derive(Clone,Debug)] pub struct Event {pub kind:usize,pub node:usize,pub detail:usize}
#[derive(Clone,Debug)] pub struct LinkedObservable {pub observable:Observable,pub late_used:usize,pub events:Vec<Event>}
#[derive(Clone,Debug)] pub struct EntryPoint {pub node:usize,pub frames:Vec<FrameShape>}
#[derive(Clone,Debug)] pub struct TraceExit {pub exit_index:usize,pub snapshot:Snapshot}
#[derive(Clone,Debug)] pub struct InterpreterEntry {pub node:usize,pub snapshot:Snapshot}
#[derive(Clone,Debug)] pub struct TerminalStop {pub observable:Observable}
#[derive(Clone,Debug)] pub enum TraceStop {Exit(TraceExit),Terminal(TerminalStop)}
#[derive(Clone,Debug)] pub enum InterpreterStop {Entry(InterpreterEntry),Terminal(TerminalStop)}
fn frame_shapes(frames:&[Frame])->Vec<FrameShape>{frames.iter().map(|f|FrameShape{function:f.function,pc:f.pc,return_destination:f.return_destination,register_count:f.registers.len(),handlers:f.handlers.clone()}).collect()}
fn map_shapes(frames:&[FrameMap])->Vec<FrameShape>{frames.iter().map(|f|FrameShape{function:f.function,pc:f.pc,return_destination:f.return_destination,register_count:f.registers.len(),handlers:f.handlers.clone()}).collect()}
fn same_shapes(a:&[FrameShape],b:&[FrameShape])->bool{a.len()==b.len()&&a.iter().zip(b).all(|(x,y)|(x.function,x.pc,x.return_destination,x.register_count,&x.handlers)==(y.function,y.pc,y.return_destination,y.register_count,&y.handlers))}
fn linked_snapshot(m:Machine)->Snapshot{Snapshot{budget:m.program.budget,steps:m.steps,allocation_credit:m.allocation_credit,pending_kind:0,pending_value:Value::default(),heap:m.heap,globals:m.globals,emissions:m.emissions,frames:m.frames}}
pub fn advance_interpreter(s:&Snapshot,c:&Continuation,entries:&[EntryPoint],policy:usize)->InterpreterStop{
 let state=s.clone();let mut m=Machine::new(Program{budget:state.budget,globals:state.globals.clone(),functions:c.functions.clone(),arguments:Vec::new()});m.heap=state.heap;m.frames=state.frames;m.globals=state.globals;m.emissions=state.emissions;m.steps=state.steps;m.allocation_credit=state.allocation_credit;
 if state.pending_kind==1{m.throw_value(state.pending_value);}let mut first=true;
 while m.status.is_none(){if m.steps==m.program.budget{m.finish(Status::Limit,Value::default());break;}if !(first&&policy==1){let shape=frame_shapes(&m.frames);for e in entries{if same_shapes(&shape,&e.frames){return InterpreterStop::Entry(InterpreterEntry{node:e.node,snapshot:linked_snapshot(m)});}}}first=false;m.step();}
 InterpreterStop::Terminal(TerminalStop{observable:Observable::machine(m)})
}
pub fn advance_trace(t:&Trace,s:&Snapshot,late:&[i32])->TraceStop{TraceMachine::new(t,s,late).advance()}
pub fn run_bundle(b:&TraceBundle,s:&Snapshot,start:&Start,late:&[Vec<i32>])->LinkedObservable{
 let mut state=s.clone();let mut target=if start.kind==1{Some(start.node)}else{None};let mut policy=0;let mut used=0;let mut events=Vec::new();let entries:Vec<_>=b.entry_nodes.iter().map(|i|EntryPoint{node:*i,frames:b.nodes[*i].entry_frames.clone()}).collect();
 loop{if target.is_none(){match advance_interpreter(&state,&b.nodes[0].trace.continuation,&entries,policy){InterpreterStop::Terminal(t)=>return LinkedObservable{observable:t.observable,late_used:used,events},InterpreterStop::Entry(e)=>{target=Some(e.node);state=e.snapshot;}}}else if state.steps==state.budget{return LinkedObservable{observable:Observable{status:Status::Limit,steps:state.steps,result:Value::default(),emissions:state.emissions,globals:state.globals,heap:state.heap},late_used:used,events};}
 let id=target.unwrap();let node=&b.nodes[id];events.push(Event{kind:0,node:id,detail:used});let stop=advance_trace(&node.trace,&state,&late[used][..node.trace.late_count]);used+=1;
 match stop{TraceStop::Terminal(t)=>return LinkedObservable{observable:t.observable,late_used:used,events},TraceStop::Exit(e)=>{let binding=&node.routes[e.exit_index];events.push(Event{kind:1,node:id,detail:binding.label});state=e.snapshot;target=if binding.route.kind==2{Some(binding.route.target)}else{None};policy=if binding.route.kind==1{0}else{1};}}
 }
}
fn zero_cycle(b:&TraceBundle)->Option<usize>{let mut edges=vec![None;b.nodes.len()];for(i,n)in b.nodes.iter().enumerate(){let first=n.trace.code[0];if first.opcode!=12{continue;}let r=&n.routes[first.a as usize].route;if r.kind==2{edges[i]=Some(r.target);}else if r.kind==1{let shape=map_shapes(&n.trace.exits[first.a as usize].frames);edges[i]=b.entry_nodes.iter().copied().find(|id|same_shapes(&shape,&b.nodes[*id].entry_frames));}}
 let mut cyclic=Vec::new();for origin in 0..b.nodes.len(){let mut seen=Vec::new();let mut current=origin;while edges[current].is_some()&&!seen.contains(&current){seen.push(current);current=edges[current].unwrap();}if let Some(p)=seen.iter().position(|i|*i==current){cyclic.extend_from_slice(&seen[p..]);}}cyclic.into_iter().min()}
pub fn compile_bundle(p:&Program,d:&BundleDescription)->Result<TraceBundle,BundleCompileError>{let mut nodes=Vec::new();let mut maps=Vec::new();for(i,n)in d.nodes.iter().enumerate(){let mut sites=Vec::new();let trace=compile_trace_sites(p,&n.description,&mut sites).map_err(|e|BundleCompileError{node:i,code:e.code as usize})?;nodes.push(LinkedNode{entry_frames:n.description.entry_frames.clone(),trace,routes:Vec::new()});maps.push(sites);}
 for i in 0..nodes.len(){let sites=&maps[i];let declared=&d.nodes[i].sites;let supplied:Vec<_>=declared.iter().map(|s|(s.kind,s.index)).collect();let mut labels=Vec::new();let mut unique=Vec::new();if sites.iter().any(|s|!supplied.contains(s))||supplied.iter().any(|s|!sites.contains(s))||declared.iter().any(|s|{let duplicate=unique.contains(&(s.kind,s.index))||labels.contains(&s.label);unique.push((s.kind,s.index));labels.push(s.label);duplicate}){return Err(BundleCompileError{node:i,code:5});}
 let routes:Vec<_>=sites.iter().map(|site|{let s=declared.iter().find(|s|(s.kind,s.index)==*site).unwrap();ExitBinding{label:s.label,route:s.route.clone()}}).collect();for(m,r)in routes.iter().enumerate(){if r.route.kind==2&&(!same_shapes(&map_shapes(&nodes[i].trace.exits[m].frames),&nodes[r.route.target].entry_frames)||nodes[i].trace.code.iter().any(|ins|ins.opcode==19&&ins.b==m as i32)){return Err(BundleCompileError{node:i,code:5});}}nodes[i].routes=routes;
 }
 let mut seen=Vec::<usize>::new();for id in &d.entry_nodes{if seen.iter().any(|other|same_shapes(&nodes[*id].entry_frames,&nodes[*other].entry_frames)){return Err(BundleCompileError{node:*id,code:7});}seen.push(*id);}let bundle=TraceBundle{nodes,entry_nodes:d.entry_nodes.clone()};if let Some(node)=zero_cycle(&bundle){Err(BundleCompileError{node,code:6})}else{Ok(bundle)}}
fn shape_numbers(out:&mut Vec<i32>,frames:&[FrameShape]){out.push(frames.len()as i32);for f in frames{out.extend([f.function as i32,f.pc as i32,f.return_destination as i32,f.register_count as i32]);handler_numbers(out,&f.handlers);}}
fn read_shapes(r:&mut NumericReader)->Vec<FrameShape>{(0..r.count()).map(|_|{let function=r.count();let pc=r.count();let return_destination=r.count();let register_count=r.count();let handlers=r.handlers();FrameShape{function,pc,return_destination,register_count,handlers}}).collect()}
pub fn bundle_tokens(b:&TraceBundle)->Vec<i32>{let mut out=vec![1,b.nodes.len()as i32];for n in &b.nodes{shape_numbers(&mut out,&n.entry_frames);let t=trace_tokens(&n.trace);out.push(t.len()as i32);out.extend(t);out.push(n.routes.len()as i32);for r in &n.routes{out.extend([r.label as i32,r.route.kind as i32,r.route.target as i32]);}}out.push(b.entry_nodes.len()as i32);out.extend(b.entry_nodes.iter().map(|i|*i as i32));out}
pub fn decode_bundle(tokens:&[i32])->TraceBundle{let mut r=NumericReader::new(tokens.to_vec());assert_eq!(r.take(),1);let mut nodes=Vec::new();for _ in 0..r.count(){let entry_frames=read_shapes(&mut r);let trace=r.block().trace();let routes=(0..r.count()).map(|_|ExitBinding{label:r.count(),route:Route{kind:r.count(),target:r.count()}}).collect();nodes.push(LinkedNode{entry_frames,trace,routes});}let entry_nodes=(0..r.count()).map(|_|r.count()).collect();assert_eq!(r.position,tokens.len());TraceBundle{nodes,entry_nodes}}
fn read_bundle_description(r:&mut NumericReader)->BundleDescription{assert_eq!(r.take(),1);let mut nodes=Vec::new();for _ in 0..r.count(){let description=r.block().description();let sites=(0..r.count()).map(|_|SiteBinding{kind:r.count(),index:r.count(),label:r.count(),route:Route{kind:r.count(),target:r.count()}}).collect();nodes.push(NodeDescription{description,sites});}let entry_nodes=(0..r.count()).map(|_|r.count()).collect();BundleDescription{nodes,entry_nodes}}
pub fn solve_extension(packet:&str)->String{if packet.split_whitespace().next().unwrap().parse::<i32>().unwrap()!=5{return old_solve_extension(packet);}let mut r=NumericReader::new(packet.split_whitespace().map(|p|p.parse().unwrap()).collect());r.take();let action=r.take();let b=if action==0{decode_bundle(&r.block().values)}else{let p=Program::decode(&r.block().values.iter().map(|v|v.to_string()).collect::<Vec<_>>().join(" "));let d=read_bundle_description(&mut r.block());match compile_bundle(&p,&d){Ok(b)=>b,Err(e)=>return format!("1 {} {}",e.node,e.code)}};let b=decode_bundle(&bundle_tokens(&b));let count=r.count();let mut out=vec![0,count as i32];for _ in 0..count{let s=r.block().snapshot();let start=Start{kind:r.count(),node:r.count()};let late:Vec<Vec<i32>>=(0..r.count()).map(|_|(0..8).map(|_|r.take()).collect()).collect();let result=run_bundle(&b,&s,&start,&late);let observed:Vec<i32>=result.observable.output().split_whitespace().map(|p|p.parse().unwrap()).collect();let mut values=vec![observed.len()as i32];values.extend(observed);values.extend([result.late_used as i32,result.events.len()as i32]);for e in result.events{values.extend([e.kind as i32,e.node as i32,e.detail as i32]);}out.push(values.len()as i32);out.extend(values);}out.iter().map(|v|v.to_string()).collect::<Vec<_>>().join(" ")}
