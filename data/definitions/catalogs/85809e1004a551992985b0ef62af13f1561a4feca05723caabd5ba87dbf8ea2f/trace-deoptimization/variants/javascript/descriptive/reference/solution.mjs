// A bounded bytecode interpreter with mutable identity-bearing heap objects.
export const Tag = Object.freeze({INTEGER: 0, PAIR: 1, CELL: 2});
export const Status = Object.freeze({SUCCESS: 0, THROWN: 1, ERROR: 2, LIMIT: 3});
export const ErrorCode = Object.freeze({TYPE: 1, HEAP: 2, STACK: 3, FALLTHROUGH: 4});

export class Value {
    constructor(tag = Tag.INTEGER, payload = 0) { this.tag = tag; this.payload = payload; }
}
export class HeapObject {
    constructor(tag, fields) { this.tag = tag; this.fields = fields; }
}
export class Instruction {
    constructor(opcode, a, b, c, d) { Object.assign(this, {opcode, a, b, c, d}); }
}
export class FunctionCode {
    constructor(arity, registerCount, code) { Object.assign(this, {arity, registerCount, code}); }
}
export class Program {
    constructor(budget, globals, functions, arguments_) {
        Object.assign(this, {budget, globals, functions, arguments: arguments_});
    }
    static decode(packet) {
        const tokens = packet.trim().split(/\s+/).map(Number);
        let position = 0;
        const next = () => tokens[position++];
        const budget = next();
        const globalCount = next();
        const globals = Array.from({length: globalCount}, () => new Value(0, next()));
        const functionCount = next(), functions = [];
        for (let index = 0; index < functionCount; index++) {
            const arity = next(), count = next(), length = next(), code = [];
            for (let pc = 0; pc < length; pc++) code.push(new Instruction(next(), next(), next(), next(), next()));
            functions.push(new FunctionCode(arity, count, code));
        }
        const argumentCount = next();
        const args = Array.from({length: argumentCount}, () => new Value(0, next()));
        return new Program(budget, globals, functions, args);
    }
}
export class Handler {
    constructor(target, destination) { Object.assign(this, {target, destination}); }
}
export class Frame {
    constructor(functionIndex, registers, returnDestination) {
        Object.assign(this, {functionIndex, registers, returnDestination, pc: 0, handlers: []});
    }
}
export class Machine {
    constructor(program) {
        Object.assign(this, {program, globals: [...program.globals], heap: [], frames: [],
            emissions: [], steps: 0, allocationCredit: 0, status: null, result: new Value()});
        this.pushFrame(0, program.arguments, 0);
    }
    pushFrame(functionIndex, args, destination) {
        const registers = Array.from({length: this.program.functions[functionIndex].registerCount}, () => new Value());
        args.forEach((value, index) => { registers[index] = value; });
        this.frames.push(new Frame(functionIndex, registers, destination));
    }
    finish(status, result) { this.status = status; this.result = result; }
    fail(error) { this.finish(Status.ERROR, new Value(0, error)); }
    throwValue(value) {
        while (this.frames.length) {
            const frame = this.frames[this.frames.length - 1];
            if (frame.handlers.length) {
                const handler = frame.handlers.pop();
                frame.registers[handler.destination] = value;
                frame.pc = handler.target;
                return;
            }
            this.frames.pop();
        }
        this.finish(Status.THROWN, value);
    }
    run() {
        while (this.status === null) {
            if (this.steps === this.program.budget) { this.finish(Status.LIMIT, new Value()); break; }
            const frame = this.frames[this.frames.length - 1];
            const code = this.program.functions[frame.functionIndex].code;
            if (frame.pc === code.length) { this.fail(ErrorCode.FALLTHROUGH); break; }
            const {opcode: op, a, b, c, d} = code[frame.pc++];
            this.steps++;
            const r = frame.registers;
            switch (op) {
                case 0: r[a] = new Value(0, b); break;
                case 1: r[a] = r[b]; break;
                case 2:
                    if (r[b].tag !== 0 || r[c].tag !== 0) this.fail(ErrorCode.TYPE);
                    else r[a] = new Value(0, (r[b].payload + r[c].payload) | 0);
                    break;
                case 3: r[a] = new Value(0, Number(r[b].tag === r[c].tag && r[b].payload === r[c].payload)); break;
                case 4: case 5: {
                    const values = op === 4 ? [r[b], r[c]] : [r[b]];
                    if (this.allocationCredit === 128) this.fail(ErrorCode.HEAP);
                    else {
                        this.allocationCredit++;
                        const tag = op === 4 ? Tag.PAIR : Tag.CELL;
                        r[a] = new Value(tag, this.heap.length);
                        this.heap.push(new HeapObject(tag, values));
                    }
                    break;
                }
                case 6: case 7: {
                    const reference = r[op === 6 ? b : a], index = op === 6 ? c : b;
                    if (reference.tag === 0 || (reference.tag === 2 && index === 1)) this.fail(ErrorCode.TYPE);
                    else if (op === 6) r[a] = this.heap[reference.payload].fields[index];
                    else this.heap[reference.payload].fields[index] = r[c];
                    break;
                }
                case 8: r[a] = this.globals[b]; break;
                case 9: this.globals[a] = r[b]; break;
                case 10:
                    if (r[a].tag !== 0) this.fail(ErrorCode.TYPE);
                    else this.emissions.push(r[a].payload);
                    break;
                case 11: frame.pc = a; break;
                case 12:
                    if (r[a].tag !== 0) this.fail(ErrorCode.TYPE);
                    else if (r[a].payload !== 0) frame.pc = b;
                    break;
                case 13: {
                    const args = r.slice(c, c + d);
                    if (this.frames.length === 16) this.fail(ErrorCode.STACK);
                    else this.pushFrame(b, args, a);
                    break;
                }
                case 14: {
                    const result = r[a];
                    this.frames.pop();
                    if (this.frames.length) this.frames[this.frames.length - 1].registers[frame.returnDestination] = result;
                    else this.finish(Status.SUCCESS, result);
                    break;
                }
                case 15: frame.handlers.push(new Handler(a, b)); break;
                case 16: frame.handlers.pop(); break;
                case 17: this.throwValue(r[a]); break;
            }
        }
        return this;
    }
    output() {
        const identities = new Map(), queue = [];
        const normalized = value => {
            if (value.tag === 0) return [0, value.payload];
            if (!identities.has(value.payload)) {
                identities.set(value.payload, queue.length);
                queue.push(value.payload);
            }
            return [value.tag, identities.get(value.payload)];
        };
        const result = normalized(this.result), globals = this.globals.map(normalized), records = [];
        for (let position = 0; position < queue.length; position++) {
            const object = this.heap[queue[position]];
            records.push(object.tag);
            for (const value of object.fields) records.push(...normalized(value));
        }
        return [this.status, this.steps, ...result, this.emissions.length, ...this.emissions,
            this.globals.length, ...globals.flat(), queue.length, ...records].join(' ');
    }
}
export function solve(packet) { return new Machine(Program.decode(packet)).run().output(); }

// Portable trace and snapshot domain records.
export class Source {
    constructor(kind, x, y = 0) { Object.assign(this, {kind, x, y}); }
}
export class Binding {
    constructor(destination, entrySource, backedgeSource) { Object.assign(this, {destination, entrySource, backedgeSource}); }
}
export class FrameMap {
    constructor(functionIndex, pc, returnDestination, registers, handlers) {
        Object.assign(this, {functionIndex, pc, returnDestination, registers, handlers});
    }
}
export class ExitMap { constructor(frames) { this.frames = frames; } }
export class Continuation { constructor(functions) { this.functions = functions; } }
export class Trace {
    constructor(lateCount, bindings, code, exits, continuation) { Object.assign(this, {lateCount, bindings, code, exits, continuation}); }
}
export class Snapshot {
    constructor(budget, steps, allocationCredit, pendingKind, pendingValue, heap, globals, emissions, frames) {
        Object.assign(this, {budget, steps, allocationCredit, pendingKind, pendingValue, heap, globals, emissions, frames});
    }
}
export class FrameShape {
    constructor(functionIndex, pc, returnDestination, registerCount, handlers) {
        Object.assign(this, {functionIndex, pc, returnDestination, registerCount, handlers});
    }
}
export class TraceDescription {
    constructor(lateCount, entryFrames, lateBindings, loopSlots, endKind, path) {
        Object.assign(this, {lateCount, entryFrames, lateBindings, loopSlots, endKind, path});
    }
}
export class CompileError { constructor(code) { this.code = code; } }
export class Observable {
    constructor(status, steps, result, emissions, globals, heap) { Object.assign(this, {status, steps, result, emissions, globals, heap}); }
    output() { return Machine.prototype.output.call(this); }
    static machine(machine) { return new Observable(machine.status, machine.steps, machine.result, machine.emissions, machine.globals, machine.heap); }
}
export class NumericReader {
    constructor(values) { this.values = values; this.position = 0; }
    take() { return this.values[this.position++]; }
    block() { const length = this.take(), start = this.position; this.position += length; return new NumericReader(this.values.slice(start, start + length)); }
    value() { return new Value(this.take(), this.take()); }
    source() { return new Source(this.take(), this.take(), this.take()); }
    handlers() { return Array.from({length: this.take()}, () => new Handler(this.take(), this.take())); }
    continuation() {
        const functions = [];
        const count = this.take();
        for (let index = 0; index < count; index++) {
            const arity = this.take(), registers = this.take(), length = this.take();
            const code = Array.from({length}, () => new Instruction(this.take(), this.take(), this.take(), this.take(), this.take()));
            functions.push(new FunctionCode(arity, registers, code));
        }
        return new Continuation(functions);
    }
    snapshot() {
        const budget = this.take(), steps = this.take(), credit = this.take(), pending = this.take(), pendingValue = this.value();
        const heap = Array.from({length: this.take()}, () => {
            const tag = this.take();
            return new HeapObject(tag, Array.from({length: tag === 1 ? 2 : 1}, () => this.value()));
        });
        const globals = Array.from({length: this.take()}, () => this.value());
        const emissions = Array.from({length: this.take()}, () => this.take());
        const frames = Array.from({length: this.take()}, () => {
            const f = this.take(), pc = this.take(), destination = this.take(), count = this.take();
            const frame = new Frame(f, Array.from({length: count}, () => this.value()), destination);
            frame.pc = pc; frame.handlers = this.handlers(); return frame;
        });
        return new Snapshot(budget, steps, credit, pending, pendingValue, heap, globals, emissions, frames);
    }
    frameMap() {
        const f = this.take(), pc = this.take(), destination = this.take(), count = this.take();
        const registers = Array.from({length: count}, () => this.source());
        return new FrameMap(f, pc, destination, registers, this.handlers());
    }
    trace() {
        const late = this.take();
        const bindings = Array.from({length: this.take()}, () => new Binding(this.take(), this.source(), this.source()));
        const code = Array.from({length: this.take()}, () => new Instruction(this.take(), this.take(), this.take(), this.take(), this.take()));
        const exits = Array.from({length: this.take()}, () => new ExitMap(Array.from({length: this.take()}, () => this.frameMap())));
        return new Trace(late, bindings, code, exits, this.continuation());
    }
    description() {
        const late = this.take();
        const frames = Array.from({length: this.take()}, () => {
            const f = this.take(), pc = this.take(), destination = this.take(), count = this.take();
            return new FrameShape(f, pc, destination, count, this.handlers());
        });
        const lateBindings = Array.from({length: this.take()}, () => [this.take(), this.take(), this.take()]);
        const loopSlots = Array.from({length: this.take()}, () => [this.take(), this.take()]);
        const end = this.take(), path = Array.from({length: this.take()}, () => [this.take(), this.take()]);
        return new TraceDescription(late, frames, lateBindings, loopSlots, end, path);
    }
}
export function continuation_tokens(continuation) {
    const out = [continuation.functions.length];
    for (const f of continuation.functions) {
        out.push(f.arity, f.registerCount, f.code.length);
        for (const i of f.code) out.push(i.opcode, i.a, i.b, i.c, i.d);
    }
    return out;
}
export function trace_tokens(trace) {
    const source = s => [s.kind, s.x, s.y];
    const out = [trace.lateCount, trace.bindings.length];
    for (const b of trace.bindings) out.push(b.destination, ...source(b.entrySource), ...source(b.backedgeSource));
    out.push(trace.code.length);
    for (const i of trace.code) out.push(i.opcode, i.a, i.b, i.c, i.d);
    out.push(trace.exits.length);
    for (const e of trace.exits) {
        out.push(e.frames.length);
        for (const f of e.frames) {
            out.push(f.functionIndex, f.pc, f.returnDestination, f.registers.length);
            for (const s of f.registers) out.push(...source(s));
            out.push(f.handlers.length);
            for (const h of f.handlers) out.push(h.target, h.destination);
        }
    }
    out.push(...continuation_tokens(trace.continuation));
    return out;
}
export function snapshot_tokens(snapshot) {
    const value = v => [v.tag, v.payload];
    const out = [snapshot.budget, snapshot.steps, snapshot.allocationCredit, snapshot.pendingKind, ...value(snapshot.pendingValue), snapshot.heap.length];
    for (const o of snapshot.heap) { out.push(o.tag); for (const v of o.fields) out.push(...value(v)); }
    out.push(snapshot.globals.length);
    for (const v of snapshot.globals) out.push(...value(v));
    out.push(snapshot.emissions.length, ...snapshot.emissions, snapshot.frames.length);
    for (const f of snapshot.frames) {
        out.push(f.functionIndex, f.pc, f.returnDestination, f.registers.length);
        for (const v of f.registers) out.push(...value(v));
        out.push(f.handlers.length);
        for (const h of f.handlers) out.push(h.target, h.destination);
    }
    return out;
}
export function resume(snapshot, continuation) {
    const state = structuredClone(snapshot);
    const machine = new Machine(new Program(state.budget, state.globals, continuation.functions, []));
    Object.assign(machine, {heap: state.heap, frames: state.frames, globals: state.globals,
        emissions: state.emissions, steps: state.steps, allocationCredit: state.allocationCredit});
    if (state.pendingKind === 1) machine.throwValue(state.pendingValue);
    machine.run();
    return Observable.machine(machine);
}
export class VirtualObject {
    constructor(tag, fields) { Object.assign(this, {tag, fields, backing: null}); }
}
class TraceFailure extends Error { constructor(code) { super(); this.code = code; } }
export class TraceMachine {
    constructor(trace, state, lateInputs) {
        Object.assign(this, {trace, state: structuredClone(state), lateInputs: [...lateInputs],
            entryLocals: state.frames.map(f => [...f.registers]), registers: Array(32).fill(null), virtuals: []});
        for (const b of trace.bindings) this.registers[b.destination] = this.source(b.entrySource);
    }
    source(s) {
        if (s.kind === 0) return new Value(0, s.x);
        if (s.kind === 1) return this.registers[s.x];
        if (s.kind === 2) return this.entryLocals[s.x][s.y];
        return new Value(0, this.lateInputs[s.x]);
    }
    resolved(value) {
        if (value.tag !== 0 && value.payload < 0) {
            const object = this.virtuals[-1 - value.payload];
            if (object.backing !== null) return new Value(value.tag, object.backing);
        }
        return value;
    }
    equal(left, right) {
        left = this.resolved(left); right = this.resolved(right);
        return left.tag === right.tag && left.payload === right.payload;
    }
    escape(roots) {
        const pending = [];
        const discover = value => {
            if (value.tag !== 0 && value.payload < 0) {
                const index = -1 - value.payload, object = this.virtuals[index];
                if (object.backing === null) {
                    object.backing = this.state.heap.length;
                    this.state.heap.push(new HeapObject(object.tag, object.fields.map(() => new Value())));
                    pending.push(index);
                }
            }
        };
        roots.forEach(discover);
        for (let position = 0; position < pending.length; position++) this.virtuals[pending[position]].fields.forEach(discover);
        for (const index of pending) {
            const object = this.virtuals[index];
            this.state.heap[object.backing].fields = object.fields.map(v => this.resolved(v));
        }
        return roots.map(v => this.resolved(v));
    }
    fields(reference, index) {
        if (reference.tag === 0 || (reference.tag === 2 && index === 1)) throw new TraceFailure(ErrorCode.TYPE);
        reference = this.resolved(reference);
        return reference.payload < 0 ? this.virtuals[-1-reference.payload].fields : this.state.heap[reference.payload].fields;
    }
    allocate(tag, fields, policy) {
        if (this.state.allocationCredit === 128) throw new TraceFailure(ErrorCode.HEAP);
        this.state.allocationCredit++;
        if (policy === 0 && this.virtuals.length < 32) {
            this.virtuals.push(new VirtualObject(tag, [...fields]));
            return new Value(tag, -this.virtuals.length);
        }
        fields = this.escape(fields);
        const index = this.state.heap.length;
        this.state.heap.push(new HeapObject(tag, fields));
        return new Value(tag, index);
    }
    leave(index, thrown = null) {
        const frames = this.trace.exits[index].frames.map(f => {
            const result = new Frame(f.functionIndex, f.registers.map(s => this.source(s)), f.returnDestination);
            result.pc = f.pc; result.handlers = [...f.handlers]; return result;
        });
        const roots = [...frames.flatMap(f => f.registers), ...this.state.globals];
        if (thrown !== null) roots.push(thrown);
        this.escape(roots);
        for (const f of frames) f.registers = f.registers.map(v => this.resolved(v));
        let snapshot = new Snapshot(this.state.budget, this.state.steps, this.state.allocationCredit,
            Number(thrown !== null), thrown === null ? new Value() : this.resolved(thrown),
            this.state.heap, this.state.globals, this.state.emissions, frames);
        snapshot = new NumericReader(snapshot_tokens(snapshot)).snapshot();
        return resume(snapshot, this.trace.continuation);
    }
    finish(status, result) {
        result = this.escape([result])[0];
        return new Observable(status, this.state.steps, result, this.state.emissions, this.state.globals, this.state.heap);
    }
    run() {
        let pc = 0;
        for (;;) {
            if (this.state.steps === this.state.budget) return this.finish(Status.LIMIT, new Value());
            if (pc === this.trace.code.length) return this.finish(Status.ERROR, new Value(0, 4));
            const {opcode: op, a, b, c, d} = this.trace.code[pc++];
            if (op !== 12) this.state.steps++;
            const r = this.registers;
            try {
                switch (op) {
                    case 0: r[a] = new Value(0,b); break;
                    case 1: r[a] = r[b]; break;
                    case 2:
                        if (r[b].tag !== 0 || r[c].tag !== 0) throw new TraceFailure(ErrorCode.TYPE);
                        r[a] = new Value(0,(r[b].payload+r[c].payload)|0); break;
                    case 3: r[a] = new Value(0,Number(this.equal(r[b],r[c]))); break;
                    case 4: case 5: case 16: case 17: {
                        const pair = op === 4 || op === 16;
                        r[a] = this.allocate(pair ? 1 : 2,pair ? [r[b],r[c]] : [r[b]],op === 4 || op === 5 ? 0 : 1); break;
                    }
                    case 6: r[a] = this.fields(r[b],c)[c]; break;
                    case 7: {
                        const reference = this.resolved(r[a]), fields = this.fields(reference,b);
                        const value = reference.payload >= 0 ? this.escape([r[c]])[0] : r[c];
                        fields[b] = value; break;
                    }
                    case 8: r[a] = this.state.globals[b]; break;
                    case 9: this.state.globals[a] = this.escape([r[b]])[0]; break;
                    case 10:
                        if (r[a].tag !== 0) throw new TraceFailure(ErrorCode.TYPE);
                        this.state.emissions.push(r[a].payload); break;
                    case 11:
                        if (r[a].tag !== 0) throw new TraceFailure(ErrorCode.TYPE);
                        if (Number(r[a].payload !== 0) !== b) return this.leave(c); break;
                    case 12: return this.leave(a);
                    case 13: return this.finish(Status.SUCCESS,r[a]);
                    case 14: {
                        const values = this.trace.bindings.map(binding => this.source(binding.backedgeSource));
                        this.registers = Array(32).fill(null);
                        this.trace.bindings.forEach((binding,index) => { this.registers[binding.destination] = values[index]; });
                        pc = 0; break;
                    }
                    case 15: break;
                    case 18: if (r[a].tag !== b) return this.leave(c); break;
                    case 19: return this.leave(b,r[a]);
                    case 20: if (Number(this.equal(r[a],r[b])) !== c) return this.leave(d); break;
                    case 21: return this.finish(Status.ERROR,new Value(0,a));
                }
            } catch (failure) {
                if (!(failure instanceof TraceFailure)) throw failure;
                return this.finish(Status.ERROR,new Value(0,failure.code));
            }
        }
    }
}
export function run_trace(trace, concreteState, lateInputs) { return new TraceMachine(trace,concreteState,lateInputs).run(); }
export function compile_trace(program, description) {
    const frames = description.entryFrames.map((f,index) => new FrameMap(f.functionIndex,f.pc,f.returnDestination,
        Array.from({length: f.registerCount}, (_,r) => new Source(2,index,r)),[...f.handlers]));
    for (const [f,r,late] of description.lateBindings) frames[f].registers[r] = new Source(3,late);
    const bindings = [], code = [], exits = [], imports = new Map();
    let nextName = 0;
    for (const [f,r] of description.loopSlots) {
        bindings.push(new Binding(nextName,frames[f].registers[r],new Source(1,nextName)));
        frames[f].registers[r] = new Source(1,nextName++);
    }
    const initial = structuredClone(frames);
    const key = s => `${s.kind},${s.x},${s.y}`;
    const importValue = source => {
        if (source.kind === 1) return source.x;
        const k = key(source);
        if (!imports.has(k)) {
            imports.set(k,nextName); bindings.push(new Binding(nextName,source,new Source(1,nextName))); nextName++;
        }
        return imports.get(k);
    };
    const fresh = () => nextName++;
    const emit = (op,a=0,b=0,c=0,d=0) => code.push(new Instruction(op,a,b,c,d));
    const exitMap = () => { const index = exits.length; exits.push(new ExitMap(structuredClone(frames))); return index; };
    let terminal = false, lastOp = -1;
    for (let index = 0; index < description.path.length; index++) {
        const [branch,policy] = description.path[index];
        if (terminal) return new CompileError(1);
        const f = frames[frames.length-1], fn = program.functions[f.functionIndex];
        if (f.pc === fn.code.length) return new CompileError(1);
        const {opcode: op,a,b,c,d} = fn.code[f.pc++]; lastOp = op;
        if (op === 12) { if (policy !== 0 || (branch !== 0 && branch !== 1)) return new CompileError(1); }
        else if (op === 4 || op === 5) { if (branch !== 0 || (policy !== 0 && policy !== 1)) return new CompileError(1); }
        else if (branch !== 0 || policy !== 0) return new CompileError(1);
        const r = f.registers;
        switch (op) {
            case 0: r[a] = new Source(0,b); emit(15); break;
            case 1: r[a] = r[b]; emit(15); break;
            case 2: case 3: case 4: case 5: case 6: case 8: {
                let destination;
                if (op === 8) { destination = fresh(); emit(8,destination,b); }
                else {
                    const left = importValue(r[b]);
                    const right = op === 2 || op === 3 || op === 4 ? importValue(r[c]) : op === 6 ? c : 0;
                    destination = fresh(); emit((op === 4 || op === 5) && policy === 1 ? op+12 : op,destination,left,right);
                }
                r[a] = new Source(1,destination); break;
            }
            case 7: { const target = importValue(r[a]), value = importValue(r[c]); emit(7,target,b,value); break; }
            case 9: emit(9,a,importValue(r[b])); break;
            case 10: emit(10,importValue(r[a])); break;
            case 11: f.pc = a; emit(description.endKind === 1 && index === description.path.length-1 ? 14 : 15); break;
            case 12: {
                const condition = importValue(r[a]), fallthrough = f.pc;
                f.pc = branch ? fallthrough : b; const mapped = exitMap();
                f.pc = branch ? b : fallthrough; emit(11,condition,branch,mapped); break;
            }
            case 13: {
                const args = r.slice(c,c+d);
                if (frames.length === 16) { emit(21,3); terminal = true; }
                else {
                    emit(15); const registers = Array.from({length: program.functions[b].registerCount}, () => new Source(0,0));
                    args.forEach((value,index) => { registers[index] = value; });
                    frames.push(new FrameMap(b,0,a,registers,[]));
                }
                break;
            }
            case 14: {
                const result = r[a];
                if (frames.length === 1) { emit(13,importValue(result)); terminal = true; }
                else { const destination = f.returnDestination; frames.pop(); frames[frames.length-1].registers[destination] = result; emit(15); }
                break;
            }
            case 15: f.handlers.push(new Handler(a,b)); emit(15); break;
            case 16: f.handlers.pop(); emit(15); break;
            case 17: { const value = importValue(r[a]); emit(19,value,exitMap()); terminal = true; break; }
        }
    }
    if (description.endKind === 0 && !terminal) emit(12,exitMap());
    if (nextName > 32) return new CompileError(2);
    if (code.length > 128) return new CompileError(3);
    if (description.endKind === 1) {
        if (!description.path.length || lastOp !== 11 || frames.length !== initial.length) return new CompileError(4);
        const shape = f => JSON.stringify([f.functionIndex,f.pc,f.returnDestination,f.handlers.map(h => [h.target,h.destination])]);
        for (let f = 0; f < frames.length; f++) if (shape(frames[f]) !== shape(initial[f])) return new CompileError(4);
        const declared = new Set(description.loopSlots.map(([f,r]) => `${f}:${r}`));
        for (let f = 0; f < frames.length; f++) for (let r = 0; r < frames[f].registers.length; r++) {
            if (!declared.has(`${f}:${r}`) && key(frames[f].registers[r]) !== key(initial[f].registers[r])) return new CompileError(4);
        }
        description.loopSlots.forEach(([f,r],index) => { bindings[index].backedgeSource = frames[f].registers[r]; });
    }
    return new Trace(description.lateCount,bindings,code,exits,new Continuation(program.functions));
}
export function solve_extension(packet) {
    const numbers = packet.trim().split(/\s+/).map(Number), mode = numbers.shift();
    if (mode === 0) return solve(numbers.join(' '));
    const reader = new NumericReader(numbers);
    if (mode === 2) {
        const trace = reader.block().trace(), state = reader.block().snapshot();
        const late = Array.from({length: reader.take()}, () => reader.take());
        return run_trace(trace,state,late).output();
    }
    if (mode === 3) return resume(reader.block().snapshot(),reader.block().continuation()).output();
    const program = Program.decode(reader.block().values.join(' '));
    const description = reader.block().description(), state = reader.block().snapshot();
    let compiled = compile_trace(program,description);
    if (compiled instanceof CompileError) return `1 ${compiled.code}`;
    const tokens = trace_tokens(compiled); compiled = new NumericReader(tokens).trace();
    const output = [0,tokens.length,...tokens];
    for (let run = 0; run < (mode === 4 ? 2 : 1); run++) {
        const late = Array.from({length: reader.take()}, () => reader.take());
        const observed = run_trace(compiled,state,late).output().split(' ').map(Number);
        output.push(observed.length,...observed);
    }
    return output.join(' ');
}
