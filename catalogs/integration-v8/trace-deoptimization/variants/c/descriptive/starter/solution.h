#ifndef TRACE_LEGACY_SOLUTION_H
#define TRACE_LEGACY_SOLUTION_H
/* A bounded bytecode interpreter with mutable identity-bearing heap objects. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>

typedef enum { INTEGER = 0, PAIR = 1, CELL = 2 } ValueTag;
typedef enum { RUNNING = -1, SUCCESS = 0, THROWN = 1, ERROR = 2, LIMIT = 3 } Status;
typedef enum { TYPE_ERROR = 1, HEAP_ERROR = 2, STACK_ERROR = 3, FALLTHROUGH_ERROR = 4 } ErrorCode;
typedef struct { ValueTag tag; int32_t payload; } Value;
typedef struct { ValueTag tag; Value fields[2]; } HeapObject;
typedef struct { int32_t opcode, a, b, c, d; } Instruction;
typedef struct { int arity, register_count, instruction_count; Instruction code[96]; } Function;
typedef struct { int budget, global_count, function_count, argument_count; Value globals[8], arguments[8]; Function functions[8]; } Program;
typedef struct { int target, destination; } Handler;
typedef struct { int function, pc, return_destination, handler_count; Value registers[32]; Handler handlers[2048]; } Frame;
typedef struct {
    Program program;
    Value globals[8]; HeapObject heap[128]; Frame frames[16];
    int32_t emissions[2048];
    int heap_count, frame_count, emission_count, steps;
    Status status; Value result;
} Machine;

static Value integer_value(int32_t value) { Value result = { INTEGER, value }; return result; }
static int32_t read_number(const char **cursor) {
    char *end;
    long value = strtol(*cursor, &end, 10);
    *cursor = end;
    return (int32_t)value;
}
static Program decode_program(const char *packet) {
    Program program;
    memset(&program, 0, sizeof(program));
    const char *cursor = packet;
    program.budget = read_number(&cursor);
    program.global_count = read_number(&cursor);
    for (int index = 0; index < program.global_count; index++) program.globals[index] = integer_value(read_number(&cursor));
    program.function_count = read_number(&cursor);
    for (int index = 0; index < program.function_count; index++) {
        Function *function = &program.functions[index];
        function->arity = read_number(&cursor);
        function->register_count = read_number(&cursor);
        function->instruction_count = read_number(&cursor);
        for (int pc = 0; pc < function->instruction_count; pc++) {
            Instruction *instruction = &function->code[pc];
            instruction->opcode = read_number(&cursor);
            instruction->a = read_number(&cursor); instruction->b = read_number(&cursor);
            instruction->c = read_number(&cursor); instruction->d = read_number(&cursor);
        }
    }
    program.argument_count = read_number(&cursor);
    for (int index = 0; index < program.argument_count; index++) program.arguments[index] = integer_value(read_number(&cursor));
    return program;
}
static void push_frame(Machine *machine, int function, const Value *arguments, int count, int destination) {
    Frame *frame = &machine->frames[machine->frame_count++];
    memset(frame, 0, sizeof(*frame));
    frame->function = function; frame->return_destination = destination;
    for (int index = 0; index < count; index++) frame->registers[index] = arguments[index];
}
static void initialize_machine(Machine *machine, Program program) {
    memset(machine, 0, sizeof(*machine));
    machine->program = program;
    memcpy(machine->globals, program.globals, sizeof(program.globals));
    machine->status = RUNNING;
    push_frame(machine, 0, program.arguments, program.argument_count, 0);
}
static void finish_machine(Machine *machine, Status status, Value result) { machine->status = status; machine->result = result; }
static void fail_machine(Machine *machine, ErrorCode error) { finish_machine(machine, ERROR, integer_value((int32_t)error)); }
static void throw_value(Machine *machine, Value value) {
    while (machine->frame_count > 0) {
        Frame *frame = &machine->frames[machine->frame_count - 1];
        if (frame->handler_count > 0) {
            Handler handler = frame->handlers[--frame->handler_count];
            frame->registers[handler.destination] = value;
            frame->pc = handler.target;
            return;
        }
        machine->frame_count--;
    }
    finish_machine(machine, THROWN, value);
}
static void run_machine(Machine *machine) {
    while (machine->status == RUNNING) {
        if (machine->steps == machine->program.budget) { finish_machine(machine, LIMIT, integer_value(0)); break; }
        Frame *frame = &machine->frames[machine->frame_count - 1];
        Function *function = &machine->program.functions[frame->function];
        if (frame->pc == function->instruction_count) { fail_machine(machine, FALLTHROUGH_ERROR); break; }
        Instruction instruction = function->code[frame->pc++];
        machine->steps++;
        int a = instruction.a, b = instruction.b, c = instruction.c, d = instruction.d;
        Value *r = frame->registers;
        switch (instruction.opcode) {
            case 0: r[a] = integer_value(instruction.b); break;
            case 1: r[a] = r[b]; break;
            case 2:
                if (r[b].tag != INTEGER || r[c].tag != INTEGER) fail_machine(machine, TYPE_ERROR);
                else {
                    uint32_t sum = (uint32_t)r[b].payload + (uint32_t)r[c].payload;
                    int64_t signed_sum = sum <= INT32_MAX ? (int64_t)sum : (int64_t)sum - INT64_C(4294967296);
                    r[a] = integer_value((int32_t)signed_sum);
                }
                break;
            case 3: r[a] = integer_value(r[b].tag == r[c].tag && r[b].payload == r[c].payload); break;
            case 4: case 5: {
                Value left = r[b], right = instruction.opcode == 4 ? r[c] : integer_value(0);
                if (machine->heap_count == 128) fail_machine(machine, HEAP_ERROR);
                else {
                    ValueTag tag = instruction.opcode == 4 ? PAIR : CELL;
                    int index = machine->heap_count++;
                    machine->heap[index].tag = tag;
                    machine->heap[index].fields[0] = left; machine->heap[index].fields[1] = right;
                    Value reference = { tag, index }; r[a] = reference;
                }
                break;
            }
            case 6: case 7: {
                Value reference = r[instruction.opcode == 6 ? b : a];
                int index = instruction.opcode == 6 ? c : b;
                if (reference.tag == INTEGER || (reference.tag == CELL && index == 1)) fail_machine(machine, TYPE_ERROR);
                else if (instruction.opcode == 6) r[a] = machine->heap[reference.payload].fields[index];
                else machine->heap[reference.payload].fields[index] = r[c];
                break;
            }
            case 8: r[a] = machine->globals[b]; break;
            case 9: machine->globals[a] = r[b]; break;
            case 10:
                if (r[a].tag != INTEGER) fail_machine(machine, TYPE_ERROR);
                else machine->emissions[machine->emission_count++] = r[a].payload;
                break;
            case 11: frame->pc = a; break;
            case 12:
                if (r[a].tag != INTEGER) fail_machine(machine, TYPE_ERROR);
                else if (r[a].payload != 0) frame->pc = b;
                break;
            case 13: {
                Value arguments[8];
                for (int index = 0; index < d; index++) arguments[index] = r[c + index];
                if (machine->frame_count == 16) fail_machine(machine, STACK_ERROR);
                else push_frame(machine, b, arguments, d, a);
                break;
            }
            case 14: {
                Value result = r[a]; int destination = frame->return_destination;
                machine->frame_count--;
                if (machine->frame_count > 0) machine->frames[machine->frame_count - 1].registers[destination] = result;
                else finish_machine(machine, SUCCESS, result);
                break;
            }
            case 15: {
                Handler handler = { a, b }; frame->handlers[frame->handler_count++] = handler; break;
            }
            case 16: if (frame->handler_count > 0) frame->handler_count--; break;
            case 17: throw_value(machine, r[a]); break;
        }
    }
}
typedef struct { int ids[128], queue[128], count; } HeapOrder;
static Value normalized_value(Value value, HeapOrder *order) {
    if (value.tag != INTEGER) {
        int old = value.payload;
        if (order->ids[old] == -1) { order->ids[old] = order->count; order->queue[order->count++] = old; }
        value.payload = order->ids[old];
    }
    return value;
}
static void append_number(char *buffer, size_t *used, int64_t number) {
    *used += (size_t)sprintf(buffer + *used, "%s%lld", *used == 0 ? "" : " ", (long long)number);
}
static void append_value(char *buffer, size_t *used, Value value) { append_number(buffer, used, value.tag); append_number(buffer, used, value.payload); }
static void machine_output(const Machine *machine, char *buffer) {
    HeapOrder order;
    order.count = 0;
    for (int index = 0; index < 128; index++) order.ids[index] = -1;
    Value result = normalized_value(machine->result, &order), globals[8];
    for (int index = 0; index < machine->program.global_count; index++) globals[index] = normalized_value(machine->globals[index], &order);
    /* Normalizing records can discover more objects; retain that BFS sequence. */
    HeapObject objects[128];
    for (int index = 0; index < order.count; index++) {
        objects[index] = machine->heap[order.queue[index]];
        int count = objects[index].tag == PAIR ? 2 : 1;
        for (int field = 0; field < count; field++) objects[index].fields[field] = normalized_value(objects[index].fields[field], &order);
    }
    size_t used = 0;
    append_number(buffer, &used, machine->status); append_number(buffer, &used, machine->steps);
    append_value(buffer, &used, result); append_number(buffer, &used, machine->emission_count);
    for (int index = 0; index < machine->emission_count; index++) append_number(buffer, &used, machine->emissions[index]);
    append_number(buffer, &used, machine->program.global_count);
    for (int index = 0; index < machine->program.global_count; index++) append_value(buffer, &used, globals[index]);
    append_number(buffer, &used, order.count);
    for (int index = 0; index < order.count; index++) {
        append_number(buffer, &used, objects[index].tag);
        int count = objects[index].tag == PAIR ? 2 : 1;
        for (int field = 0; field < count; field++) append_value(buffer, &used, objects[index].fields[field]);
    }
}
static char *solve(const char *packet) {
    static char output[32768];
    Machine *machine = (Machine *)malloc(sizeof(Machine));
    if (machine == NULL) abort();
    initialize_machine(machine, decode_program(packet));
    run_machine(machine); machine_output(machine, output); free(machine);
    return output;
}

/* New extension endpoints are intentionally unsupported in this starter. */
typedef struct TraceDescription TraceDescription;
typedef struct Trace Trace;
typedef struct Snapshot Snapshot;
typedef struct Continuation Continuation;
typedef struct Observable Observable;
typedef struct { int code; } CompileError;
typedef struct { Trace *trace; CompileError error; } CompileResult;
static inline CompileResult compile_trace(const Program *program,const TraceDescription *description) {
    (void)program;(void)description;CompileResult result={NULL,{-999}};return result;
}
static inline Observable *run_trace(const Trace *trace,const Snapshot *state,const int32_t *late) {
    (void)trace;(void)state;(void)late;return NULL;
}
static inline Observable *resume(const Snapshot *snapshot,const Continuation *continuation) {
    (void)snapshot;(void)continuation;return NULL;
}
static char *solve_extension(const char *packet) {
    char *rest;long mode=strtol(packet,&rest,10);return mode==0?solve(rest):"-999";
}
#endif
