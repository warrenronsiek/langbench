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
            emissions: [], steps: 0, status: null, result: new Value()});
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
                    if (this.heap.length === 128) this.fail(ErrorCode.HEAP);
                    else {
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

// New extension endpoints are intentionally unsupported in this starter.
export class TraceDescription {}
export class Trace {}
export class Snapshot {}
export class Continuation {}
export class Observable {}
export class CompileError { constructor(code) { this.code=code; } }
export function compile_trace(program,description) { return new CompileError(-999); }
export function run_trace(trace,concreteState,lateInputs) { throw new Error('UNSUPPORTED'); }
export function resume(snapshot,continuation) { throw new Error('UNSUPPORTED'); }
export function solve_extension(packet) {
    const parts=packet.trim().split(/\s+/),mode=parts.shift();
    return Number(mode)===0 ? solve(parts.join(' ')) : '-999';
}
