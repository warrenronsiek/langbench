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
    run(boundary = null) {
        while (this.status === null) {
            if (this.steps === this.program.budget) { this.finish(Status.LIMIT, new Value()); break; }
            if (boundary !== null && boundary(this)) break;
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
    materialize(index, thrown = null) {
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
        return snapshot;
    }
    leave(index, thrown = null) {
        return resume(this.materialize(index, thrown), this.trace.continuation);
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
export function compile_trace(program, description, sites = null) {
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
    let currentSite = null;
    const exitMap = () => { if (sites !== null) sites.push(currentSite); const index = exits.length; exits.push(new ExitMap(structuredClone(frames))); return index; };
    let terminal = false, lastOp = -1;
    for (let index = 0; index < description.path.length; index++) {
        currentSite = [0,index];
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
    currentSite = [1,0];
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
function old_solve_extension(packet) {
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

export class Route { constructor(kind,target){Object.assign(this,{kind,target});} }
export class ExitBinding {constructor(label,route){Object.assign(this,{label,route});}}
export class LinkedNode {constructor(entry_frames,trace,routes){Object.assign(this,{entry_frames,trace,routes});}}
export class TraceBundle {constructor(nodes,entry_nodes){Object.assign(this,{nodes,entry_nodes});}}
export class SiteBinding {constructor(kind,index,label,route){Object.assign(this,{kind,index,label,route});}}
export class NodeDescription {constructor(description,sites){Object.assign(this,{description,sites});}}
export class BundleDescription {constructor(nodes,entry_nodes){Object.assign(this,{nodes,entry_nodes});}}
export class BundleCompileError {constructor(node,code){Object.assign(this,{node,code});}}
export class Start {constructor(kind,node){Object.assign(this,{kind,node});}}
export class Event {constructor(kind,node,detail){Object.assign(this,{kind,node,detail});}}
export class LinkedObservable {constructor(observable,late_used,events){Object.assign(this,{observable,late_used,events});}}
export class EntryPoint {constructor(node,frames){Object.assign(this,{node,frames});}}
export class TraceExit {constructor(exit_index,snapshot){Object.assign(this,{exit_index,snapshot});}}
export class InterpreterEntry {constructor(node,snapshot){Object.assign(this,{node,snapshot});}}
export class TerminalStop {constructor(observable){Object.assign(this,{observable});}}
const appendLinked=(out,values)=>{for(const value of values)out.push(value);};
const linkedShape=frames=>JSON.stringify(frames.map(f=>[f.functionIndex,f.pc,f.returnDestination,f.registerCount??f.registers.length,f.handlers.map(h=>[h.target,h.destination])]));
const machineSnapshot=m=>new Snapshot(m.program.budget,m.steps,m.allocationCredit,0,new Value(),m.heap,m.globals,m.emissions,m.frames);
export function advance_interpreter(state,continuation,entries,policy){
    const s=structuredClone(state),m=new Machine(new Program(s.budget,s.globals,continuation.functions,[]));
    Object.assign(m,{heap:s.heap,frames:s.frames,globals:s.globals,emissions:s.emissions,steps:s.steps,allocationCredit:s.allocationCredit});
    if(s.pendingKind)m.throwValue(s.pendingValue);
    let first=true,selected=null;
    m.run(machine=>{const lookup=!(first&&policy===1);first=false;if(lookup){const shape=linkedShape(machine.frames);for(const e of entries)if(shape===linkedShape(e.frames)){selected=e.node;return true;}}return false;});
    return selected!==null?{kind:0,entry:new InterpreterEntry(selected,machineSnapshot(m))}:{kind:1,terminal:new TerminalStop(Observable.machine(m))};
}
class BoundaryTraceMachine extends TraceMachine {leave(index,thrown=null){return new TraceExit(index,this.materialize(index,thrown));}}
export function advance_trace(trace,state,late){const stop=new BoundaryTraceMachine(trace,state,late).run();return stop instanceof TraceExit?{kind:0,exit:stop}:{kind:1,terminal:new TerminalStop(stop)};}
export function run_bundle(bundle,input,start,late){
    let state=structuredClone(input),target=start.kind?start.node:null,policy=0,used=0;
    const entries=bundle.entry_nodes.map(i=>new EntryPoint(i,bundle.nodes[i].entry_frames)),events=[],continuation=bundle.nodes[0].trace.continuation;
    while(true){
        if(target===null){const stop=advance_interpreter(state,continuation,entries,policy);if(stop.kind)return new LinkedObservable(stop.terminal.observable,used,events);target=stop.entry.node;state=stop.entry.snapshot;}
        else if(state.steps===state.budget)return new LinkedObservable(new Observable(Status.LIMIT,state.steps,new Value(),state.emissions,state.globals,state.heap),used,events);
        const node=bundle.nodes[target];events.push(new Event(0,target,used));
        const stop=advance_trace(node.trace,state,late[used++].slice(0,node.trace.lateCount));
        if(stop.kind)return new LinkedObservable(stop.terminal.observable,used,events);
        const binding=node.routes[stop.exit.exit_index];events.push(new Event(1,target,binding.label));state=stop.exit.snapshot;
        target=binding.route.kind===2?binding.route.target:null;policy=binding.route.kind===1?0:1;
    }
}
function zeroCycle(bundle){
    const edges=new Map(),registered=new Map(bundle.entry_nodes.map(i=>[linkedShape(bundle.nodes[i].entry_frames),i]));
    bundle.nodes.forEach((node,i)=>{const first=node.trace.code[0];if(first.opcode!==12)return;const route=node.routes[first.a].route;if(route.kind===2)edges.set(i,route.target);else if(route.kind===1){const target=registered.get(linkedShape(node.trace.exits[first.a].frames));if(target!==undefined)edges.set(i,target);}});
    const cyclic=[];for(let i=0;i<bundle.nodes.length;i++){const seen=[];let current=i;while(edges.has(current)&&!seen.includes(current)){seen.push(current);current=edges.get(current);}const position=seen.indexOf(current);if(position>=0)cyclic.push(...seen.slice(position));}
    return cyclic.length?Math.min(...cyclic):null;
}
export function compile_bundle(program,description){
    const nodes=[],siteMaps=[];
    for(let i=0;i<description.nodes.length;i++){const original=description.nodes[i],sites=[],trace=compile_trace(program,original.description,sites);if(trace instanceof CompileError)return {kind:1,error:new BundleCompileError(i,trace.code)};nodes.push(new LinkedNode(structuredClone(original.description.entryFrames),trace,[]));siteMaps.push(sites);}
    for(let i=0;i<nodes.length;i++){
        const node=nodes[i],declared=description.nodes[i],sites=siteMaps[i],required=new Set(sites.map(String)),supplied=declared.sites.map(s=>String([s.kind,s.index]));
        if([...required].some(s=>!supplied.includes(s))||supplied.some(s=>!required.has(s))||new Set(supplied).size!==supplied.length||new Set(declared.sites.map(s=>s.label)).size!==declared.sites.length)return {kind:1,error:new BundleCompileError(i,5)};
        const bindings=new Map(declared.sites.map(s=>[String([s.kind,s.index]),new ExitBinding(s.label,structuredClone(s.route))]));node.routes=sites.map(s=>bindings.get(String(s)));
        for(let m=0;m<node.routes.length;m++){const route=node.routes[m].route;if(route.kind===2&&(linkedShape(node.trace.exits[m].frames)!==linkedShape(nodes[route.target].entry_frames)||node.trace.code.some(ins=>ins.opcode===19&&ins.b===m)))return {kind:1,error:new BundleCompileError(i,5)};}
    }
    const seen=new Set();for(const i of description.entry_nodes){const shape=linkedShape(nodes[i].entry_frames);if(seen.has(shape))return {kind:1,error:new BundleCompileError(i,7)};seen.add(shape);}
    const bundle=new TraceBundle(nodes,[...description.entry_nodes]),cycle=zeroCycle(bundle);return cycle===null?{kind:0,bundle}:{kind:1,error:new BundleCompileError(cycle,6)};
}
function shapeTokens(frames){const out=[frames.length];for(const f of frames){out.push(f.functionIndex,f.pc,f.returnDestination,f.registerCount,f.handlers.length);for(const h of f.handlers)out.push(h.target,h.destination);}return out;}
function readShapes(reader){const out=[];for(let n=reader.take();n>0;n--){const f=reader.take(),pc=reader.take(),dest=reader.take(),count=reader.take();out.push(new FrameShape(f,pc,dest,count,reader.handlers()));}return out;}
export function bundle_tokens(bundle){const out=[1,bundle.nodes.length];for(const node of bundle.nodes){const trace=trace_tokens(node.trace);appendLinked(out,shapeTokens(node.entry_frames));out.push(trace.length);appendLinked(out,trace);out.push(node.routes.length);for(const b of node.routes)out.push(b.label,b.route.kind,b.route.target);}out.push(bundle.entry_nodes.length,...bundle.entry_nodes);return out;}
export function decode_bundle(tokens){const reader=new NumericReader(tokens);reader.take();const nodes=[];for(let n=reader.take();n>0;n--){const frames=readShapes(reader),trace=reader.block().trace(),routes=[];for(let k=reader.take();k>0;k--)routes.push(new ExitBinding(reader.take(),new Route(reader.take(),reader.take())));nodes.push(new LinkedNode(frames,trace,routes));}const entries=Array.from({length:reader.take()},()=>reader.take());if(reader.position!==tokens.length)throw new Error('bundle trailing tokens');return new TraceBundle(nodes,entries);}
function readBundleDescription(reader){reader.take();const nodes=[];for(let n=reader.take();n>0;n--){const description=reader.block().description(),sites=[];for(let k=reader.take();k>0;k--)sites.push(new SiteBinding(reader.take(),reader.take(),reader.take(),new Route(reader.take(),reader.take())));nodes.push(new NodeDescription(description,sites));}return new BundleDescription(nodes,Array.from({length:reader.take()},()=>reader.take()));}
export function solve_extension(packet){
    if(Number(packet.trim().split(/\s+/,1)[0])!==5)return old_solve_extension(packet);
    const reader=new NumericReader(packet.trim().split(/\s+/).map(Number));reader.take();const action=reader.take();let bundle;
    if(action===0)bundle=decode_bundle(reader.block().values);else{const program=Program.decode(reader.block().values.join(' ')),result=compile_bundle(program,readBundleDescription(reader.block()));if(result.kind)return `1 ${result.error.node} ${result.error.code}`;bundle=result.bundle;}
    bundle=decode_bundle(bundle_tokens(bundle));const count=reader.take(),out=[0,count];
    for(let i=0;i<count;i++){const state=reader.block().snapshot(),start=new Start(reader.take(),reader.take()),late=[];for(let n=reader.take();n>0;n--)late.push(Array.from({length:8},()=>reader.take()));const result=run_bundle(bundle,state,start,late),observed=result.observable.output().split(' ').map(Number),values=[observed.length];appendLinked(values,observed);values.push(result.late_used,result.events.length);for(const e of result.events)values.push(e.kind,e.node,e.detail);out.push(values.length);appendLinked(out,values);}
    return out.join(' ');
}
