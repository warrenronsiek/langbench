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
    int heap_count, frame_count, emission_count, steps, allocation_credit;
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
static void step_machine(Machine *machine) {
        if (machine->steps == machine->program.budget) { finish_machine(machine, LIMIT, integer_value(0)); return; }
        Frame *frame = &machine->frames[machine->frame_count - 1];
        Function *function = &machine->program.functions[frame->function];
        if (frame->pc == function->instruction_count) { fail_machine(machine, FALLTHROUGH_ERROR); return; }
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
                if (machine->allocation_credit == 128) fail_machine(machine, HEAP_ERROR);
                else {
                    machine->allocation_credit++;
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
static void run_machine(Machine *machine) {while(machine->status==RUNNING)step_machine(machine);}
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

/* Portable trace and snapshot records. Owning results are released by helpers. */
typedef struct { int kind; int32_t x,y; } Source;
typedef struct { int destination; Source entry_source,backedge_source; } Binding;
typedef Instruction TraceInstruction;
typedef struct { int function,pc,return_destination,register_count,handler_count; Source registers[32]; Handler *handlers; } FrameMap;
typedef struct { int frame_count; FrameMap *frames; } ExitMap;
typedef struct { int function_count; Function functions[8]; } Continuation;
typedef struct { int late_count,binding_count,instruction_count,exit_count; Binding bindings[512]; TraceInstruction code[129]; ExitMap exits[129]; Continuation continuation; } Trace;
typedef struct { Machine machine; int pending_kind; Value pending_value; int register_counts[16]; } Snapshot;
typedef FrameMap FrameShape;
typedef struct { int frame,local,late; } LateBinding;
typedef struct { int frame,local; } LoopSlot;
typedef struct { int branch,policy; } PathRecord;
typedef struct { int late_count,entry_frame_count,late_binding_count,loop_slot_count,end_kind,path_count; FrameShape entry_frames[16]; LateBinding late_bindings[512]; LoopSlot loop_slots[32]; PathRecord path[128]; } TraceDescription;
typedef struct { int code; } CompileError;
typedef struct { Trace *trace; CompileError error; } CompileResult;
typedef Machine Observable;
typedef struct { int32_t *values; size_t count,capacity; } TokenBuffer;
typedef struct { const int32_t *values; size_t position; } NumericReader;
typedef struct {int kind,target;} Route;
typedef struct {int label;Route route;} ExitBinding;
typedef struct {int entry_frame_count;FrameShape *entry_frames;Trace *trace;int route_count;ExitBinding *routes;} LinkedNode;
typedef struct {int node_count;LinkedNode *nodes;int entry_count;int *entry_nodes;} TraceBundle;
typedef struct {int kind,index,label;Route route;} SiteBinding;
typedef struct {TraceDescription *description;int site_count;SiteBinding *sites;} NodeDescription;
typedef struct {int node_count;NodeDescription *nodes;int entry_count;int *entry_nodes;} BundleDescription;
typedef struct {int node,code;} BundleCompileError;
typedef struct {TraceBundle *bundle;BundleCompileError error;} BundleCompileResult;
typedef struct {int kind,node;} Start;
typedef struct {int kind,node,detail;} Event;
typedef struct {Observable *observable;int late_used,event_count;Event *events;} LinkedObservable;
typedef struct {int node,frame_count;FrameShape *frames;} EntryPoint;
typedef struct {int exit_index;Snapshot *snapshot;} TraceExit;
typedef struct {int node;Snapshot *snapshot;} InterpreterEntry;
typedef struct {Observable *observable;} TerminalStop;
typedef struct {int kind;TraceExit exit;TerminalStop terminal;} TraceStop;
typedef struct {int kind;InterpreterEntry entry;TerminalStop terminal;} InterpreterStop;
typedef struct {size_t count;int32_t *values;} LinkedTokens;


static void *trace_allocate_memory(size_t size) { void *result=calloc(1,size==0?1:size);if(result==NULL)abort();return result; }
static void token_push(TokenBuffer *buffer,int32_t value) {
    if(buffer->count==buffer->capacity) {buffer->capacity=buffer->capacity==0?256:buffer->capacity*2;int32_t *values=(int32_t *)realloc(buffer->values,buffer->capacity*sizeof(int32_t));if(values==NULL)abort();buffer->values=values;}
    buffer->values[buffer->count++]=value;
}
static void token_value(TokenBuffer *buffer,Value value) {token_push(buffer,(int32_t)value.tag);token_push(buffer,value.payload);}
static void token_source(TokenBuffer *buffer,Source source) {token_push(buffer,source.kind);token_push(buffer,source.x);token_push(buffer,source.y);}
static int32_t numeric_take(NumericReader *reader) {return reader->values[reader->position++];}
static NumericReader numeric_block(NumericReader *reader) {int count=numeric_take(reader);NumericReader result={reader->values+reader->position,0};reader->position+=(size_t)count;return result;}
static Value numeric_value(NumericReader *reader) {Value result;result.tag=(ValueTag)numeric_take(reader);result.payload=numeric_take(reader);return result;}
static Source numeric_source(NumericReader *reader) {Source result;result.kind=numeric_take(reader);result.x=numeric_take(reader);result.y=numeric_take(reader);return result;}
static Source source_make(int kind,int32_t x,int32_t y) {Source result={kind,x,y};return result;}
static int source_equal(Source left,Source right) {return left.kind==right.kind&&left.x==right.x&&left.y==right.y;}
static Handler *numeric_handlers(NumericReader *reader,int *count) {
    *count=numeric_take(reader);Handler *handlers=(Handler *)trace_allocate_memory((size_t)*count*sizeof(Handler));
    for(int index=0;index<*count;index++){handlers[index].target=numeric_take(reader);handlers[index].destination=numeric_take(reader);}return handlers;
}
static void token_handlers(TokenBuffer *buffer,const Handler *handlers,int count) {token_push(buffer,count);for(int index=0;index<count;index++){token_push(buffer,handlers[index].target);token_push(buffer,handlers[index].destination);}}
static Continuation numeric_continuation(NumericReader *reader) {
    Continuation result;memset(&result,0,sizeof(result));result.function_count=numeric_take(reader);
    for(int f=0;f<result.function_count;f++) {Function *function=&result.functions[f];function->arity=numeric_take(reader);function->register_count=numeric_take(reader);function->instruction_count=numeric_take(reader);
        for(int pc=0;pc<function->instruction_count;pc++){Instruction *i=&function->code[pc];i->opcode=numeric_take(reader);i->a=numeric_take(reader);i->b=numeric_take(reader);i->c=numeric_take(reader);i->d=numeric_take(reader);}}
    return result;
}
static void continuation_tokens(const Continuation *continuation,TokenBuffer *buffer) {
    token_push(buffer,continuation->function_count);for(int f=0;f<continuation->function_count;f++){const Function *function=&continuation->functions[f];token_push(buffer,function->arity);token_push(buffer,function->register_count);token_push(buffer,function->instruction_count);
        for(int pc=0;pc<function->instruction_count;pc++){Instruction i=function->code[pc];token_push(buffer,i.opcode);token_push(buffer,i.a);token_push(buffer,i.b);token_push(buffer,i.c);token_push(buffer,i.d);}}
}
static Snapshot *numeric_snapshot(NumericReader *reader) {
    Snapshot *snapshot=(Snapshot *)trace_allocate_memory(sizeof(Snapshot));Machine *machine=&snapshot->machine;
    machine->program.budget=numeric_take(reader);machine->steps=numeric_take(reader);machine->allocation_credit=numeric_take(reader);snapshot->pending_kind=numeric_take(reader);snapshot->pending_value=numeric_value(reader);
    machine->heap_count=numeric_take(reader);for(int index=0;index<machine->heap_count;index++){HeapObject *object=&machine->heap[index];object->tag=(ValueTag)numeric_take(reader);int count=object->tag==PAIR?2:1;for(int field=0;field<count;field++)object->fields[field]=numeric_value(reader);}
    machine->program.global_count=numeric_take(reader);for(int index=0;index<machine->program.global_count;index++)machine->globals[index]=numeric_value(reader);
    machine->emission_count=numeric_take(reader);for(int index=0;index<machine->emission_count;index++)machine->emissions[index]=numeric_take(reader);
    machine->frame_count=numeric_take(reader);for(int index=0;index<machine->frame_count;index++){Frame *frame=&machine->frames[index];frame->function=numeric_take(reader);frame->pc=numeric_take(reader);frame->return_destination=numeric_take(reader);int count=numeric_take(reader);snapshot->register_counts[index]=count;
        for(int r=0;r<count;r++){frame->registers[r]=numeric_value(reader);}
        frame->handler_count=numeric_take(reader);for(int h=0;h<frame->handler_count;h++){frame->handlers[h].target=numeric_take(reader);frame->handlers[h].destination=numeric_take(reader);}}
    machine->status=RUNNING;return snapshot;
}
static void snapshot_tokens(const Snapshot *snapshot,TokenBuffer *buffer) {
    const Machine *machine=&snapshot->machine;token_push(buffer,machine->program.budget);token_push(buffer,machine->steps);token_push(buffer,machine->allocation_credit);token_push(buffer,snapshot->pending_kind);token_value(buffer,snapshot->pending_value);token_push(buffer,machine->heap_count);
    for(int index=0;index<machine->heap_count;index++){const HeapObject *object=&machine->heap[index];token_push(buffer,object->tag);int count=object->tag==PAIR?2:1;for(int field=0;field<count;field++)token_value(buffer,object->fields[field]);}
    token_push(buffer,machine->program.global_count);for(int index=0;index<machine->program.global_count;index++)token_value(buffer,machine->globals[index]);token_push(buffer,machine->emission_count);for(int index=0;index<machine->emission_count;index++)token_push(buffer,machine->emissions[index]);token_push(buffer,machine->frame_count);
    for(int index=0;index<machine->frame_count;index++){const Frame *frame=&machine->frames[index];token_push(buffer,frame->function);token_push(buffer,frame->pc);token_push(buffer,frame->return_destination);token_push(buffer,snapshot->register_counts[index]);for(int r=0;r<snapshot->register_counts[index];r++)token_value(buffer,frame->registers[r]);token_handlers(buffer,frame->handlers,frame->handler_count);}
}
static FrameMap numeric_frame_map(NumericReader *reader) {
    FrameMap result;memset(&result,0,sizeof(result));result.function=numeric_take(reader);result.pc=numeric_take(reader);result.return_destination=numeric_take(reader);result.register_count=numeric_take(reader);for(int r=0;r<result.register_count;r++)result.registers[r]=numeric_source(reader);result.handlers=numeric_handlers(reader,&result.handler_count);return result;
}
static FrameMap map_clone(const FrameMap *original) {FrameMap result=*original;result.handlers=(Handler *)trace_allocate_memory((size_t)original->handler_count*sizeof(Handler));if(original->handler_count)memcpy(result.handlers,original->handlers,(size_t)original->handler_count*sizeof(Handler));return result;}
static void map_free(FrameMap *frame) {free(frame->handlers);frame->handlers=NULL;}
static Trace *numeric_trace(NumericReader *reader) {
    Trace *trace=(Trace *)trace_allocate_memory(sizeof(Trace));trace->late_count=numeric_take(reader);trace->binding_count=numeric_take(reader);
    for(int index=0;index<trace->binding_count;index++){Binding *b=&trace->bindings[index];b->destination=numeric_take(reader);b->entry_source=numeric_source(reader);b->backedge_source=numeric_source(reader);}
    trace->instruction_count=numeric_take(reader);for(int index=0;index<trace->instruction_count;index++){Instruction *i=&trace->code[index];i->opcode=numeric_take(reader);i->a=numeric_take(reader);i->b=numeric_take(reader);i->c=numeric_take(reader);i->d=numeric_take(reader);}
    trace->exit_count=numeric_take(reader);for(int index=0;index<trace->exit_count;index++){ExitMap *map=&trace->exits[index];map->frame_count=numeric_take(reader);map->frames=(FrameMap *)trace_allocate_memory((size_t)map->frame_count*sizeof(FrameMap));for(int f=0;f<map->frame_count;f++)map->frames[f]=numeric_frame_map(reader);}
    trace->continuation=numeric_continuation(reader);return trace;
}
static void trace_free(Trace *trace) {if(trace==NULL)return;for(int index=0;index<trace->exit_count;index++){ExitMap *map=&trace->exits[index];for(int f=0;f<map->frame_count;f++)map_free(&map->frames[f]);free(map->frames);}free(trace);}
static void trace_tokens(const Trace *trace,TokenBuffer *buffer) {
    token_push(buffer,trace->late_count);token_push(buffer,trace->binding_count);for(int index=0;index<trace->binding_count;index++){Binding b=trace->bindings[index];token_push(buffer,b.destination);token_source(buffer,b.entry_source);token_source(buffer,b.backedge_source);}
    token_push(buffer,trace->instruction_count);for(int index=0;index<trace->instruction_count;index++){Instruction i=trace->code[index];token_push(buffer,i.opcode);token_push(buffer,i.a);token_push(buffer,i.b);token_push(buffer,i.c);token_push(buffer,i.d);}
    token_push(buffer,trace->exit_count);for(int index=0;index<trace->exit_count;index++){const ExitMap *map=&trace->exits[index];token_push(buffer,map->frame_count);for(int f=0;f<map->frame_count;f++){const FrameMap *frame=&map->frames[f];token_push(buffer,frame->function);token_push(buffer,frame->pc);token_push(buffer,frame->return_destination);token_push(buffer,frame->register_count);for(int r=0;r<frame->register_count;r++)token_source(buffer,frame->registers[r]);token_handlers(buffer,frame->handlers,frame->handler_count);}}
    continuation_tokens(&trace->continuation,buffer);
}
static TraceDescription *numeric_description(NumericReader *reader) {
    TraceDescription *description=(TraceDescription *)trace_allocate_memory(sizeof(TraceDescription));description->late_count=numeric_take(reader);description->entry_frame_count=numeric_take(reader);
    for(int f=0;f<description->entry_frame_count;f++){FrameShape *frame=&description->entry_frames[f];frame->function=numeric_take(reader);frame->pc=numeric_take(reader);frame->return_destination=numeric_take(reader);frame->register_count=numeric_take(reader);frame->handlers=numeric_handlers(reader,&frame->handler_count);}
    description->late_binding_count=numeric_take(reader);for(int index=0;index<description->late_binding_count;index++){LateBinding *b=&description->late_bindings[index];b->frame=numeric_take(reader);b->local=numeric_take(reader);b->late=numeric_take(reader);}
    description->loop_slot_count=numeric_take(reader);for(int index=0;index<description->loop_slot_count;index++){description->loop_slots[index].frame=numeric_take(reader);description->loop_slots[index].local=numeric_take(reader);}
    description->end_kind=numeric_take(reader);description->path_count=numeric_take(reader);for(int index=0;index<description->path_count;index++){description->path[index].branch=numeric_take(reader);description->path[index].policy=numeric_take(reader);}return description;
}
static void description_free(TraceDescription *description) {for(int f=0;f<description->entry_frame_count;f++)map_free(&description->entry_frames[f]);free(description);}
static Observable *resume(const Snapshot *snapshot,const Continuation *continuation) {
    Observable *machine=(Observable *)trace_allocate_memory(sizeof(Observable));*machine=snapshot->machine;machine->program.function_count=continuation->function_count;memcpy(machine->program.functions,continuation->functions,sizeof(continuation->functions));machine->status=RUNNING;
    if(snapshot->pending_kind==1){throw_value(machine,snapshot->pending_value);}
    run_machine(machine);return machine;
}
typedef struct {ValueTag tag;Value fields[2];int backing;} VirtualObject;
typedef struct {const Trace *trace;Snapshot *state;Value entry_locals[16][32],registers[32];int32_t late_inputs[8];VirtualObject virtuals[32];int virtual_count,error;} TraceMachine;
static Value trace_source(const TraceMachine *runtime,Source source) {if(source.kind==0)return integer_value(source.x);if(source.kind==1)return runtime->registers[source.x];if(source.kind==2)return runtime->entry_locals[source.x][source.y];return integer_value(runtime->late_inputs[source.x]);}
static Value trace_resolved(const TraceMachine *runtime,Value value) {if(value.tag!=INTEGER&&value.payload<0){int backing=runtime->virtuals[-1-value.payload].backing;if(backing>=0)value.payload=backing;}return value;}
static void trace_discover(TraceMachine *runtime,Value value,int *pending,int *count) {
    if(value.tag!=INTEGER&&value.payload<0){int index=-1-value.payload;VirtualObject *object=&runtime->virtuals[index];if(object->backing<0){Machine *state=&runtime->state->machine;object->backing=state->heap_count++;HeapObject *concrete=&state->heap[object->backing];memset(concrete,0,sizeof(*concrete));concrete->tag=object->tag;pending[(*count)++]=index;}}
}
static void trace_escape(TraceMachine *runtime,Value *roots,int root_count) {
    int pending[32],count=0;for(int index=0;index<root_count;index++)trace_discover(runtime,roots[index],pending,&count);
    for(int position=0;position<count;position++){VirtualObject *object=&runtime->virtuals[pending[position]];int fields=object->tag==PAIR?2:1;for(int f=0;f<fields;f++)trace_discover(runtime,object->fields[f],pending,&count);}
    for(int position=0;position<count;position++){VirtualObject *object=&runtime->virtuals[pending[position]];HeapObject *concrete=&runtime->state->machine.heap[object->backing];int fields=object->tag==PAIR?2:1;for(int f=0;f<fields;f++)concrete->fields[f]=trace_resolved(runtime,object->fields[f]);}
    for(int index=0;index<root_count;index++)roots[index]=trace_resolved(runtime,roots[index]);
}
static Value *trace_fields(TraceMachine *runtime,Value reference,int index) {
    if(reference.tag==INTEGER||(reference.tag==CELL&&index==1)){runtime->error=TYPE_ERROR;return NULL;}reference=trace_resolved(runtime,reference);if(reference.payload<0)return runtime->virtuals[-1-reference.payload].fields;return runtime->state->machine.heap[reference.payload].fields;
}
static Value trace_allocate_object(TraceMachine *runtime,ValueTag tag,const Value *fields,int policy) {
    Machine *state=&runtime->state->machine;if(state->allocation_credit==128){runtime->error=HEAP_ERROR;return integer_value(0);}state->allocation_credit++;int count=tag==PAIR?2:1;
    if(policy==0&&runtime->virtual_count<32){int index=runtime->virtual_count++;VirtualObject *object=&runtime->virtuals[index];object->tag=tag;object->backing=-1;for(int f=0;f<count;f++)object->fields[f]=fields[f];Value result={tag,-1-index};return result;}
    Value values[2];for(int f=0;f<count;f++)values[f]=fields[f];trace_escape(runtime,values,count);int index=state->heap_count++;HeapObject *object=&state->heap[index];memset(object,0,sizeof(*object));object->tag=tag;for(int f=0;f<count;f++)object->fields[f]=values[f];Value result={tag,index};return result;
}
static Observable *trace_finish(TraceMachine *runtime,Status status,Value result) {trace_escape(runtime,&result,1);Observable *observable=(Observable *)trace_allocate_memory(sizeof(Observable));*observable=runtime->state->machine;finish_machine(observable,status,result);return observable;}
static Snapshot *trace_materialize(TraceMachine *runtime,int index,int pending_kind,Value thrown) {
    const ExitMap *map=&runtime->trace->exits[index];Snapshot *snapshot=(Snapshot *)trace_allocate_memory(sizeof(Snapshot));*snapshot=*runtime->state;snapshot->machine.frame_count=map->frame_count;snapshot->pending_kind=pending_kind;snapshot->pending_value=thrown;
    Value roots[521];int root_count=0;
    for(int f=0;f<map->frame_count;f++){const FrameMap *mapped=&map->frames[f];Frame *frame=&snapshot->machine.frames[f];memset(frame,0,sizeof(*frame));frame->function=mapped->function;frame->pc=mapped->pc;frame->return_destination=mapped->return_destination;frame->handler_count=mapped->handler_count;if(mapped->handler_count)memcpy(frame->handlers,mapped->handlers,(size_t)mapped->handler_count*sizeof(Handler));snapshot->register_counts[f]=mapped->register_count;
        for(int r=0;r<mapped->register_count;r++){frame->registers[r]=trace_source(runtime,mapped->registers[r]);roots[root_count++]=frame->registers[r];}}
    for(int g=0;g<runtime->state->machine.program.global_count;g++){roots[root_count++]=runtime->state->machine.globals[g];}
    if(pending_kind){roots[root_count++]=thrown;}
    trace_escape(runtime,roots,root_count);
    snapshot->machine.heap_count=runtime->state->machine.heap_count;memcpy(snapshot->machine.heap,runtime->state->machine.heap,sizeof(snapshot->machine.heap));
    for(int f=0;f<map->frame_count;f++){for(int r=0;r<snapshot->register_counts[f];r++){snapshot->machine.frames[f].registers[r]=trace_resolved(runtime,snapshot->machine.frames[f].registers[r]);}}
    snapshot->pending_value=pending_kind?trace_resolved(runtime,thrown):integer_value(0);
    TokenBuffer tokens={0};snapshot_tokens(snapshot,&tokens);NumericReader reader={tokens.values,0};Snapshot *roundtrip=numeric_snapshot(&reader);free(tokens.values);free(snapshot);return roundtrip;
}
static Observable *trace_leave(TraceMachine *runtime,int index,int pending_kind,Value thrown){Snapshot*s=trace_materialize(runtime,index,pending_kind,thrown);Observable*r=resume(s,&runtime->trace->continuation);free(s);return r;}
static Observable *run_trace(const Trace *trace,const Snapshot *state,const int32_t *late_inputs) {
    TraceMachine *runtime=(TraceMachine *)trace_allocate_memory(sizeof(TraceMachine));runtime->trace=trace;runtime->state=(Snapshot *)trace_allocate_memory(sizeof(Snapshot));*runtime->state=*state;for(int f=0;f<state->machine.frame_count;f++)memcpy(runtime->entry_locals[f],state->machine.frames[f].registers,sizeof(runtime->entry_locals[f]));for(int index=0;index<trace->late_count;index++)runtime->late_inputs[index]=late_inputs[index];
    for(int index=0;index<trace->binding_count;index++){Binding binding=trace->bindings[index];runtime->registers[binding.destination]=trace_source(runtime,binding.entry_source);}
    int pc=0;Observable *result=NULL;
    while(result==NULL){Machine *machine=&runtime->state->machine;if(machine->steps==machine->program.budget){result=trace_finish(runtime,LIMIT,integer_value(0));break;}if(pc==trace->instruction_count){result=trace_finish(runtime,ERROR,integer_value(FALLTHROUGH_ERROR));break;}
        Instruction i=trace->code[pc++];int a=i.a,b=i.b,c=i.c,d=i.d;Value *r=runtime->registers;if(i.opcode!=12)machine->steps++;
        switch(i.opcode){
            case 0:r[a]=integer_value(i.b);break;case 1:r[a]=r[b];break;
            case 2:if(r[b].tag!=INTEGER||r[c].tag!=INTEGER)runtime->error=TYPE_ERROR;else{uint32_t sum=(uint32_t)r[b].payload+(uint32_t)r[c].payload;int64_t signed_sum=sum<=INT32_MAX?(int64_t)sum:(int64_t)sum-INT64_C(4294967296);r[a]=integer_value((int32_t)signed_sum);}break;
            case 3:{Value left=trace_resolved(runtime,r[b]),right=trace_resolved(runtime,r[c]);r[a]=integer_value(left.tag==right.tag&&left.payload==right.payload);break;}
            case 4:case 5:case 16:case 17:{int pair=i.opcode==4||i.opcode==16;Value fields[2]={r[b],pair?r[c]:integer_value(0)};Value value=trace_allocate_object(runtime,pair?PAIR:CELL,fields,i.opcode==4||i.opcode==5?0:1);if(!runtime->error)r[a]=value;break;}
            case 6:{Value *fields=trace_fields(runtime,r[b],c);if(fields!=NULL)r[a]=fields[c];break;}
            case 7:{Value reference=trace_resolved(runtime,r[a]),value=r[c];Value *fields=trace_fields(runtime,reference,b);if(fields!=NULL){if(reference.payload>=0)trace_escape(runtime,&value,1);fields[b]=value;}break;}
            case 8:r[a]=machine->globals[b];break;case 9:{Value value=r[b];trace_escape(runtime,&value,1);machine->globals[a]=value;break;}
            case 10:if(r[a].tag!=INTEGER)runtime->error=TYPE_ERROR;else machine->emissions[machine->emission_count++]=r[a].payload;break;
            case 11:if(r[a].tag!=INTEGER)runtime->error=TYPE_ERROR;else if((r[a].payload!=0)!=b)result=trace_leave(runtime,c,0,integer_value(0));break;
            case 12:result=trace_leave(runtime,a,0,integer_value(0));break;case 13:result=trace_finish(runtime,SUCCESS,r[a]);break;
            case 14:{Value values[32];for(int index=0;index<trace->binding_count;index++)values[index]=trace_source(runtime,trace->bindings[index].backedge_source);memset(r,0,32*sizeof(Value));for(int index=0;index<trace->binding_count;index++)r[trace->bindings[index].destination]=values[index];pc=0;break;}
            case 15:break;case 18:if((int)r[a].tag!=b)result=trace_leave(runtime,c,0,integer_value(0));break;case 19:result=trace_leave(runtime,b,1,r[a]);break;
            case 20:{Value left=trace_resolved(runtime,r[a]),right=trace_resolved(runtime,r[b]);if((left.tag==right.tag&&left.payload==right.payload)!=c)result=trace_leave(runtime,d,0,integer_value(0));break;}
            case 21:result=trace_finish(runtime,ERROR,integer_value(a));break;
        }
        if(runtime->error)result=trace_finish(runtime,ERROR,integer_value(runtime->error));
    }
    free(runtime->state);free(runtime);return result;
}

static TraceStop advance_trace(const Trace *trace,const Snapshot *state,const int32_t *late_inputs) {
    TraceMachine *runtime=(TraceMachine *)trace_allocate_memory(sizeof(TraceMachine));runtime->trace=trace;runtime->state=(Snapshot *)trace_allocate_memory(sizeof(Snapshot));*runtime->state=*state;for(int f=0;f<state->machine.frame_count;f++)memcpy(runtime->entry_locals[f],state->machine.frames[f].registers,sizeof(runtime->entry_locals[f]));for(int index=0;index<trace->late_count;index++)runtime->late_inputs[index]=late_inputs[index];
    for(int index=0;index<trace->binding_count;index++){Binding binding=trace->bindings[index];runtime->registers[binding.destination]=trace_source(runtime,binding.entry_source);}
    int pc=0;Observable *result=NULL;Snapshot *exited=NULL;int exit_index=-1;
    while(result==NULL&&exited==NULL){Machine *machine=&runtime->state->machine;if(machine->steps==machine->program.budget){result=trace_finish(runtime,LIMIT,integer_value(0));break;}if(pc==trace->instruction_count){result=trace_finish(runtime,ERROR,integer_value(FALLTHROUGH_ERROR));break;}
        Instruction i=trace->code[pc++];int a=i.a,b=i.b,c=i.c,d=i.d;Value *r=runtime->registers;if(i.opcode!=12)machine->steps++;
        switch(i.opcode){
            case 0:r[a]=integer_value(i.b);break;case 1:r[a]=r[b];break;
            case 2:if(r[b].tag!=INTEGER||r[c].tag!=INTEGER)runtime->error=TYPE_ERROR;else{uint32_t sum=(uint32_t)r[b].payload+(uint32_t)r[c].payload;int64_t signed_sum=sum<=INT32_MAX?(int64_t)sum:(int64_t)sum-INT64_C(4294967296);r[a]=integer_value((int32_t)signed_sum);}break;
            case 3:{Value left=trace_resolved(runtime,r[b]),right=trace_resolved(runtime,r[c]);r[a]=integer_value(left.tag==right.tag&&left.payload==right.payload);break;}
            case 4:case 5:case 16:case 17:{int pair=i.opcode==4||i.opcode==16;Value fields[2]={r[b],pair?r[c]:integer_value(0)};Value value=trace_allocate_object(runtime,pair?PAIR:CELL,fields,i.opcode==4||i.opcode==5?0:1);if(!runtime->error)r[a]=value;break;}
            case 6:{Value *fields=trace_fields(runtime,r[b],c);if(fields!=NULL)r[a]=fields[c];break;}
            case 7:{Value reference=trace_resolved(runtime,r[a]),value=r[c];Value *fields=trace_fields(runtime,reference,b);if(fields!=NULL){if(reference.payload>=0)trace_escape(runtime,&value,1);fields[b]=value;}break;}
            case 8:r[a]=machine->globals[b];break;case 9:{Value value=r[b];trace_escape(runtime,&value,1);machine->globals[a]=value;break;}
            case 10:if(r[a].tag!=INTEGER)runtime->error=TYPE_ERROR;else machine->emissions[machine->emission_count++]=r[a].payload;break;
            case 11:if(r[a].tag!=INTEGER)runtime->error=TYPE_ERROR;else if((r[a].payload!=0)!=b){exit_index=c;exited=trace_materialize(runtime,c,0,integer_value(0));};break;
            case 12:{exit_index=a;exited=trace_materialize(runtime,a,0,integer_value(0));};break;case 13:result=trace_finish(runtime,SUCCESS,r[a]);break;
            case 14:{Value values[32];for(int index=0;index<trace->binding_count;index++)values[index]=trace_source(runtime,trace->bindings[index].backedge_source);memset(r,0,32*sizeof(Value));for(int index=0;index<trace->binding_count;index++)r[trace->bindings[index].destination]=values[index];pc=0;break;}
            case 15:break;case 18:if((int)r[a].tag!=b){exit_index=c;exited=trace_materialize(runtime,c,0,integer_value(0));};break;case 19:{exit_index=b;exited=trace_materialize(runtime,b,1,r[a]);};break;
            case 20:{Value left=trace_resolved(runtime,r[a]),right=trace_resolved(runtime,r[b]);if((left.tag==right.tag&&left.payload==right.payload)!=c){exit_index=d;exited=trace_materialize(runtime,d,0,integer_value(0));};break;}
            case 21:result=trace_finish(runtime,ERROR,integer_value(a));break;
        }
        if(runtime->error)result=trace_finish(runtime,ERROR,integer_value(runtime->error));
    }
    free(runtime->state);free(runtime);TraceStop stop={0};if(exited){stop.exit.exit_index=exit_index;stop.exit.snapshot=exited;}else{stop.kind=1;stop.terminal.observable=result;}return stop;
}

typedef struct {Trace *trace;FrameMap frames[16];int frame_count,next_name,import_count;Source imports[512];int import_names[512];int *site_kinds,*site_indices,current_kind,current_index;} TraceCompiler;
static int compiler_fresh(TraceCompiler *compiler) {return compiler->next_name++;}
static int compiler_import(TraceCompiler *compiler,Source source) {
    if(source.kind==1){return source.x;}
    for(int index=0;index<compiler->import_count;index++)if(source_equal(source,compiler->imports[index]))return compiler->import_names[index];
    int name=compiler_fresh(compiler);compiler->imports[compiler->import_count]=source;compiler->import_names[compiler->import_count++]=name;Binding *binding=&compiler->trace->bindings[compiler->trace->binding_count++];binding->destination=name;binding->entry_source=source;binding->backedge_source=source_make(1,name,0);return name;
}
static void compiler_emit(TraceCompiler *compiler,int op,int a,int b,int c,int d) {Instruction instruction={op,a,b,c,d};compiler->trace->code[compiler->trace->instruction_count++]=instruction;}
static int compiler_map(TraceCompiler *compiler) {int index=compiler->trace->exit_count++;if(compiler->site_kinds){compiler->site_kinds[index]=compiler->current_kind;compiler->site_indices[index]=compiler->current_index;}ExitMap *map=&compiler->trace->exits[index];map->frame_count=compiler->frame_count;map->frames=(FrameMap *)trace_allocate_memory((size_t)map->frame_count*sizeof(FrameMap));for(int f=0;f<map->frame_count;f++)map->frames[f]=map_clone(&compiler->frames[f]);return index;}
static CompileResult compiler_complete(TraceCompiler *compiler,FrameMap *initial,int initial_count,int error) {
    CompileResult result;result.trace=error?NULL:compiler->trace;result.error.code=error;if(error)trace_free(compiler->trace);for(int f=0;f<compiler->frame_count;f++)map_free(&compiler->frames[f]);for(int f=0;f<initial_count;f++)map_free(&initial[f]);free(compiler);return result;
}
static CompileResult compile_trace_sites(const Program *program,const TraceDescription *description,int *site_kinds,int *site_indices) {
    TraceCompiler *compiler=(TraceCompiler *)trace_allocate_memory(sizeof(TraceCompiler));compiler->site_kinds=site_kinds;compiler->site_indices=site_indices;compiler->trace=(Trace *)trace_allocate_memory(sizeof(Trace));compiler->trace->late_count=description->late_count;compiler->frame_count=description->entry_frame_count;
    for(int f=0;f<compiler->frame_count;f++){compiler->frames[f]=map_clone(&description->entry_frames[f]);for(int r=0;r<compiler->frames[f].register_count;r++)compiler->frames[f].registers[r]=source_make(2,f,r);}
    for(int index=0;index<description->late_binding_count;index++){LateBinding binding=description->late_bindings[index];compiler->frames[binding.frame].registers[binding.local]=source_make(3,binding.late,0);}
    for(int index=0;index<description->loop_slot_count;index++){LoopSlot slot=description->loop_slots[index];int name=compiler_fresh(compiler);Binding *binding=&compiler->trace->bindings[compiler->trace->binding_count++];binding->destination=name;binding->entry_source=compiler->frames[slot.frame].registers[slot.local];binding->backedge_source=source_make(1,name,0);compiler->frames[slot.frame].registers[slot.local]=source_make(1,name,0);}
    FrameMap initial[16];int initial_count=compiler->frame_count;for(int f=0;f<initial_count;f++)initial[f]=map_clone(&compiler->frames[f]);int terminal=0,last_op=-1;
    for(int index=0;index<description->path_count;index++){compiler->current_kind=0;compiler->current_index=index;
        if(terminal){return compiler_complete(compiler,initial,initial_count,1);}
        FrameMap *frame=&compiler->frames[compiler->frame_count-1];const Function *function=&program->functions[frame->function];if(frame->pc==function->instruction_count)return compiler_complete(compiler,initial,initial_count,1);
        Instruction i=function->code[frame->pc++];int op=i.opcode,a=i.a,b=i.b,c=i.c,d=i.d;last_op=op;PathRecord path=description->path[index];int valid=op==12?(path.policy==0&&(path.branch==0||path.branch==1)):(op==4||op==5)?(path.branch==0&&(path.policy==0||path.policy==1)):(path.branch==0&&path.policy==0);if(!valid)return compiler_complete(compiler,initial,initial_count,1);Source *r=frame->registers;
        switch(op){
            case 0:r[a]=source_make(0,b,0);compiler_emit(compiler,15,0,0,0,0);break;
            case 1:r[a]=r[b];compiler_emit(compiler,15,0,0,0,0);break;
            case 2:case 3:case 4:case 5:case 6:case 8:{int destination;if(op==8){destination=compiler_fresh(compiler);compiler_emit(compiler,8,destination,b,0,0);}else{int left=compiler_import(compiler,r[b]);int right=op==2||op==3||op==4?compiler_import(compiler,r[c]):op==6?c:0;destination=compiler_fresh(compiler);int target=(op==4||op==5)&&path.policy==1?op+12:op;compiler_emit(compiler,target,destination,left,right,0);}r[a]=source_make(1,destination,0);break;}
            case 7:{int target=compiler_import(compiler,r[a]);int value=compiler_import(compiler,r[c]);compiler_emit(compiler,7,target,b,value,0);break;}
            case 9:{int value=compiler_import(compiler,r[b]);compiler_emit(compiler,9,a,value,0,0);break;}
            case 10:{int value=compiler_import(compiler,r[a]);compiler_emit(compiler,10,value,0,0,0);break;}
            case 11:frame->pc=a;compiler_emit(compiler,description->end_kind==1&&index+1==description->path_count?14:15,0,0,0,0);break;
            case 12:{int condition=compiler_import(compiler,r[a]);int fallthrough=frame->pc;frame->pc=path.branch?fallthrough:b;int mapped=compiler_map(compiler);frame->pc=path.branch?b:fallthrough;compiler_emit(compiler,11,condition,path.branch,mapped,0);break;}
            case 13:{Source arguments[8];for(int arg=0;arg<d;arg++)arguments[arg]=r[c+arg];if(compiler->frame_count==16){compiler_emit(compiler,21,3,0,0,0);terminal=1;}else{compiler_emit(compiler,15,0,0,0,0);FrameMap *callee=&compiler->frames[compiler->frame_count++];memset(callee,0,sizeof(*callee));callee->function=b;callee->return_destination=a;callee->register_count=program->functions[b].register_count;callee->handlers=(Handler *)trace_allocate_memory(0);for(int arg=0;arg<d;arg++)callee->registers[arg]=arguments[arg];}break;}
            case 14:{Source value=r[a];if(compiler->frame_count==1){int imported=compiler_import(compiler,value);compiler_emit(compiler,13,imported,0,0,0);terminal=1;}else{int destination=frame->return_destination;map_free(frame);compiler->frame_count--;compiler->frames[compiler->frame_count-1].registers[destination]=value;compiler_emit(compiler,15,0,0,0,0);}break;}
            case 15:{int count=frame->handler_count+1;Handler *handlers=(Handler *)realloc(frame->handlers,(size_t)count*sizeof(Handler));if(handlers==NULL)abort();frame->handlers=handlers;Handler handler={a,b};frame->handlers[frame->handler_count++]=handler;compiler_emit(compiler,15,0,0,0,0);break;}
            case 16:if(frame->handler_count>0)frame->handler_count--;compiler_emit(compiler,15,0,0,0,0);break;
            case 17:{int value=compiler_import(compiler,r[a]);int mapped=compiler_map(compiler);compiler_emit(compiler,19,value,mapped,0,0);terminal=1;break;}
        }
    }
    compiler->current_kind=1;compiler->current_index=0;
    if(description->end_kind==0&&!terminal){int mapped=compiler_map(compiler);compiler_emit(compiler,12,mapped,0,0,0);}
    if(compiler->next_name>32){return compiler_complete(compiler,initial,initial_count,2);}
    if(compiler->trace->instruction_count>128){return compiler_complete(compiler,initial,initial_count,3);}
    if(description->end_kind==1){int mismatch=description->path_count==0||last_op!=11||compiler->frame_count!=initial_count;
        if(!mismatch)for(int f=0;f<initial_count;f++){FrameMap *current=&compiler->frames[f],*original=&initial[f];if(current->function!=original->function||current->pc!=original->pc||current->return_destination!=original->return_destination||current->handler_count!=original->handler_count)mismatch=1;
            if(!mismatch)for(int h=0;h<current->handler_count;h++)if(current->handlers[h].target!=original->handlers[h].target||current->handlers[h].destination!=original->handlers[h].destination)mismatch=1;
            for(int r=0;r<current->register_count;r++){int declared=0;for(int s=0;s<description->loop_slot_count;s++)if(description->loop_slots[s].frame==f&&description->loop_slots[s].local==r)declared=1;if(!declared&&!source_equal(current->registers[r],original->registers[r]))mismatch=1;}}
        if(mismatch){return compiler_complete(compiler,initial,initial_count,4);}
        for(int index=0;index<description->loop_slot_count;index++){LoopSlot slot=description->loop_slots[index];compiler->trace->bindings[index].backedge_source=compiler->frames[slot.frame].registers[slot.local];}}
    compiler->trace->continuation.function_count=program->function_count;memcpy(compiler->trace->continuation.functions,program->functions,sizeof(program->functions));return compiler_complete(compiler,initial,initial_count,0);
}
static CompileResult compile_trace(const Program*p,const TraceDescription*d){return compile_trace_sites(p,d,NULL,NULL);}
static Program numeric_program(NumericReader *reader) {
    Program program;memset(&program,0,sizeof(program));program.budget=numeric_take(reader);program.global_count=numeric_take(reader);for(int g=0;g<program.global_count;g++)program.globals[g]=integer_value(numeric_take(reader));Continuation continuation=numeric_continuation(reader);program.function_count=continuation.function_count;memcpy(program.functions,continuation.functions,sizeof(continuation.functions));program.argument_count=numeric_take(reader);for(int a=0;a<program.argument_count;a++)program.arguments[a]=integer_value(numeric_take(reader));return program;
}
static TokenBuffer numeric_tokens(const char *packet) {TokenBuffer tokens={0};const char *cursor=packet;for(;;){char *end;long value=strtol(cursor,&end,10);if(end==cursor)break;token_push(&tokens,(int32_t)value);cursor=end;}return tokens;}
static char *tokens_text(const TokenBuffer *tokens) {size_t capacity=tokens->count*13+1;char *text=(char *)trace_allocate_memory(capacity),*cursor=text;for(size_t index=0;index<tokens->count;index++)cursor+=sprintf(cursor,"%s%lld",index==0?"":" ",(long long)tokens->values[index]);return text;}
static void token_block(TokenBuffer *out,const TokenBuffer *values) {token_push(out,(int32_t)values->count);for(size_t index=0;index<values->count;index++)token_push(out,values->values[index]);}
static void observable_block(TokenBuffer *out,const Observable *observable) {char text[32768];machine_output(observable,text);TokenBuffer values=numeric_tokens(text);token_block(out,&values);free(values.values);}
static char *old_solve_extension(const char *packet) {
    static char *output=NULL;free(output);output=NULL;char *rest;long first=strtol(packet,&rest,10);if(first==0){const char *legacy=solve(rest);output=(char *)trace_allocate_memory(strlen(legacy)+1);strcpy(output,legacy);return output;}
    TokenBuffer input=numeric_tokens(packet);NumericReader reader={input.values,0};int mode=numeric_take(&reader);TokenBuffer out={0};
    if(mode==2){NumericReader trace_reader=numeric_block(&reader);Trace *trace=numeric_trace(&trace_reader);NumericReader state_reader=numeric_block(&reader);Snapshot *state=numeric_snapshot(&state_reader);int count=numeric_take(&reader);int32_t late[8];for(int index=0;index<count;index++)late[index]=numeric_take(&reader);Observable *result=run_trace(trace,state,late);char text[32768];machine_output(result,text);output=(char *)trace_allocate_memory(strlen(text)+1);strcpy(output,text);free(result);free(state);trace_free(trace);}
    else if(mode==3){NumericReader state_reader=numeric_block(&reader);Snapshot *state=numeric_snapshot(&state_reader);NumericReader continuation_reader=numeric_block(&reader);Continuation continuation=numeric_continuation(&continuation_reader);Observable *result=resume(state,&continuation);char text[32768];machine_output(result,text);output=(char *)trace_allocate_memory(strlen(text)+1);strcpy(output,text);free(result);free(state);}
    else {NumericReader program_reader=numeric_block(&reader);Program program=numeric_program(&program_reader);NumericReader description_reader=numeric_block(&reader);TraceDescription *description=numeric_description(&description_reader);NumericReader state_reader=numeric_block(&reader);Snapshot *state=numeric_snapshot(&state_reader);CompileResult result=compile_trace(&program,description);
        if(result.error.code){token_push(&out,1);token_push(&out,result.error.code);}else{TokenBuffer tokens={0};trace_tokens(result.trace,&tokens);trace_free(result.trace);NumericReader roundtrip_reader={tokens.values,0};Trace *trace=numeric_trace(&roundtrip_reader);token_push(&out,0);token_block(&out,&tokens);
            for(int run=0;run<(mode==4?2:1);run++){int count=numeric_take(&reader);int32_t late[8];for(int index=0;index<count;index++)late[index]=numeric_take(&reader);Observable *observed=run_trace(trace,state,late);observable_block(&out,observed);free(observed);}trace_free(trace);free(tokens.values);}
        description_free(description);free(state);output=tokens_text(&out);}
    free(out.values);free(input.values);return output;
}

static void free_trace_bundle(TraceBundle *b){if(!b)return;for(int i=0;i<b->node_count;i++){LinkedNode*n=&b->nodes[i];for(int f=0;f<n->entry_frame_count;f++)map_free(&n->entry_frames[f]);free(n->entry_frames);trace_free(n->trace);free(n->routes);}free(b->nodes);free(b->entry_nodes);memset(b,0,sizeof(*b));}
static void free_linked_observable(LinkedObservable *o){if(!o)return;free(o->observable);free(o->events);memset(o,0,sizeof(*o));}
static void linked_destroy_bundle(TraceBundle*b){free_trace_bundle(b);free(b);}
static void linked_destroy_observable(LinkedObservable*o){free_linked_observable(o);free(o);}
static void free_trace_stop(TraceStop *s){if(s->kind==0){free(s->exit.snapshot);s->exit.snapshot=NULL;}else{free(s->terminal.observable);s->terminal.observable=NULL;}memset(s,0,sizeof(*s));}
static void free_interpreter_stop(InterpreterStop *s){if(s->kind==0){free(s->entry.snapshot);s->entry.snapshot=NULL;}else{free(s->terminal.observable);s->terminal.observable=NULL;}memset(s,0,sizeof(*s));}
static void free_linked_tokens(LinkedTokens *t){free(t->values);t->values=NULL;t->count=0;}
static int shape_equal(const FrameShape*a,int ac,const FrameShape*b,int bc){if(ac!=bc)return 0;for(int i=0;i<ac;i++){if(a[i].function!=b[i].function||a[i].pc!=b[i].pc||a[i].return_destination!=b[i].return_destination||a[i].register_count!=b[i].register_count||a[i].handler_count!=b[i].handler_count)return 0;for(int h=0;h<a[i].handler_count;h++)if(a[i].handlers[h].target!=b[i].handlers[h].target||a[i].handlers[h].destination!=b[i].handlers[h].destination)return 0;}return 1;}
static int machine_shape(const Machine*m,const EntryPoint*e){if(m->frame_count!=e->frame_count)return 0;for(int i=0;i<m->frame_count;i++){const Frame*f=&m->frames[i];const FrameShape*s=&e->frames[i];if(f->function!=s->function||f->pc!=s->pc||f->return_destination!=s->return_destination||m->program.functions[f->function].register_count!=s->register_count||f->handler_count!=s->handler_count)return 0;for(int h=0;h<f->handler_count;h++)if(f->handlers[h].target!=s->handlers[h].target||f->handlers[h].destination!=s->handlers[h].destination)return 0;}return 1;}
static InterpreterStop advance_interpreter(const Snapshot*s,const Continuation*c,int entry_count,const EntryPoint*entries,int policy){InterpreterStop stop={0};Observable*m=(Observable*)trace_allocate_memory(sizeof(Observable));*m=s->machine;m->program.function_count=c->function_count;memcpy(m->program.functions,c->functions,sizeof(c->functions));m->status=RUNNING;if(s->pending_kind)throw_value(m,s->pending_value);int first=1;while(m->status==RUNNING){if(m->steps==m->program.budget){finish_machine(m,LIMIT,integer_value(0));break;}if(!(first&&policy==1)){for(int i=0;i<entry_count;i++)if(machine_shape(m,&entries[i])){Snapshot*out=(Snapshot*)trace_allocate_memory(sizeof(Snapshot));out->machine=*m;for(int f=0;f<m->frame_count;f++)out->register_counts[f]=c->functions[m->frames[f].function].register_count;stop.entry.node=entries[i].node;stop.entry.snapshot=out;free(m);return stop;}}first=0;step_machine(m);}stop.kind=1;stop.terminal.observable=m;return stop;}
static void linked_event(LinkedObservable*r,int kind,int node,int detail){Event*events=(Event*)realloc(r->events,(size_t)(r->event_count+1)*sizeof(Event));if(!events)abort();r->events=events;Event e={kind,node,detail};r->events[r->event_count++]=e;}
static LinkedObservable *run_bundle(const TraceBundle*b,const Snapshot*s,const Start*start,int late_batch_count,const int32_t(*late)[8]){(void)late_batch_count;LinkedObservable*r=(LinkedObservable*)trace_allocate_memory(sizeof(LinkedObservable));Snapshot*state=(Snapshot*)trace_allocate_memory(sizeof(Snapshot));*state=*s;int target=start->kind?start->node:-1,policy=0;EntryPoint entries[8];for(int i=0;i<b->entry_count;i++){int id=b->entry_nodes[i];entries[i].node=id;entries[i].frame_count=b->nodes[id].entry_frame_count;entries[i].frames=b->nodes[id].entry_frames;}for(;;){if(target<0){InterpreterStop stop=advance_interpreter(state,&b->nodes[0].trace->continuation,b->entry_count,entries,policy);if(stop.kind){r->observable=stop.terminal.observable;free(state);return r;}free(state);state=stop.entry.snapshot;target=stop.entry.node;}else if(state->machine.steps==state->machine.program.budget){r->observable=(Observable*)trace_allocate_memory(sizeof(Observable));*r->observable=state->machine;finish_machine(r->observable,LIMIT,integer_value(0));free(state);return r;}const LinkedNode*n=&b->nodes[target];linked_event(r,0,target,r->late_used);TraceStop stop=advance_trace(n->trace,state,late[r->late_used++]);if(stop.kind){r->observable=stop.terminal.observable;free(state);return r;}ExitBinding binding=n->routes[stop.exit.exit_index];linked_event(r,1,target,binding.label);free(state);state=stop.exit.snapshot;target=binding.route.kind==2?binding.route.target:-1;policy=binding.route.kind==1?0:1;}}
static int linked_zero_cycle(const TraceBundle*b){int edges[8];for(int i=0;i<b->node_count;i++){edges[i]=-1;const LinkedNode*n=&b->nodes[i];Instruction first=n->trace->code[0];if(first.opcode!=12)continue;Route route=n->routes[first.a].route;if(route.kind==2)edges[i]=route.target;else if(route.kind==1){ExitMap*m=&n->trace->exits[first.a];for(int e=0;e<b->entry_count;e++){int target=b->entry_nodes[e];if(shape_equal(m->frames,m->frame_count,b->nodes[target].entry_frames,b->nodes[target].entry_frame_count)){edges[i]=target;break;}}}}int minimum=8;for(int i=0;i<b->node_count;i++){int seen[8],count=0,current=i,position=-1;for(;;){for(int p=0;p<count;p++)if(seen[p]==current)position=p;if(position>=0||edges[current]<0)break;seen[count++]=current;current=edges[current];}if(position>=0)for(int p=position;p<count;p++)if(seen[p]<minimum)minimum=seen[p];}return minimum==8?-1:minimum;}
static BundleCompileResult linked_error(TraceBundle*b,int node,int code){linked_destroy_bundle(b);BundleCompileResult r={NULL,{node,code}};return r;}
static BundleCompileResult compile_bundle(const Program*p,const BundleDescription*d){TraceBundle*b=(TraceBundle*)trace_allocate_memory(sizeof(TraceBundle));b->node_count=d->node_count;b->nodes=(LinkedNode*)trace_allocate_memory((size_t)b->node_count*sizeof(LinkedNode));b->entry_count=d->entry_count;b->entry_nodes=(int*)trace_allocate_memory((size_t)b->entry_count*sizeof(int));if(b->entry_count)memcpy(b->entry_nodes,d->entry_nodes,(size_t)b->entry_count*sizeof(int));int kinds[8][129],indices[8][129];for(int i=0;i<b->node_count;i++){const NodeDescription*source=&d->nodes[i];LinkedNode*n=&b->nodes[i];CompileResult compiled=compile_trace_sites(p,source->description,kinds[i],indices[i]);if(compiled.error.code)return linked_error(b,i,compiled.error.code);n->trace=compiled.trace;n->entry_frame_count=source->description->entry_frame_count;n->entry_frames=(FrameShape*)trace_allocate_memory((size_t)n->entry_frame_count*sizeof(FrameShape));for(int f=0;f<n->entry_frame_count;f++)n->entry_frames[f]=map_clone(&source->description->entry_frames[f]);}
for(int i=0;i<b->node_count;i++){LinkedNode*n=&b->nodes[i];const NodeDescription*source=&d->nodes[i];n->route_count=n->trace->exit_count;n->routes=(ExitBinding*)trace_allocate_memory((size_t)n->route_count*sizeof(ExitBinding));for(int m=0;m<n->route_count;m++){int found=-1;for(int s=0;s<source->site_count;s++)if(source->sites[s].kind==kinds[i][m]&&source->sites[s].index==indices[i][m]){if(found>=0)return linked_error(b,i,5);found=s;}if(found<0)return linked_error(b,i,5);n->routes[m].label=source->sites[found].label;n->routes[m].route=source->sites[found].route;}for(int s=0;s<source->site_count;s++){int valid=0;for(int m=0;m<n->route_count;m++)if(source->sites[s].kind==kinds[i][m]&&source->sites[s].index==indices[i][m])valid=1;if(!valid)return linked_error(b,i,5);for(int t=0;t<s;t++)if(source->sites[s].label==source->sites[t].label)return linked_error(b,i,5);}for(int m=0;m<n->route_count;m++){Route route=n->routes[m].route;if(route.kind==2){LinkedNode*target=&b->nodes[route.target];ExitMap*map=&n->trace->exits[m];if(!shape_equal(map->frames,map->frame_count,target->entry_frames,target->entry_frame_count))return linked_error(b,i,5);for(int q=0;q<n->trace->instruction_count;q++)if(n->trace->code[q].opcode==19&&n->trace->code[q].b==m)return linked_error(b,i,5);}}}
for(int e=0;e<b->entry_count;e++){int id=b->entry_nodes[e];for(int old=0;old<e;old++){LinkedNode*a=&b->nodes[id],*other=&b->nodes[b->entry_nodes[old]];if(shape_equal(a->entry_frames,a->entry_frame_count,other->entry_frames,other->entry_frame_count))return linked_error(b,id,7);}}int cycle=linked_zero_cycle(b);if(cycle>=0)return linked_error(b,cycle,6);BundleCompileResult result={b,{0,0}};return result;}
static void linked_shapes(TokenBuffer*out,const FrameShape*frames,int count){token_push(out,count);for(int i=0;i<count;i++){const FrameShape*f=&frames[i];token_push(out,f->function);token_push(out,f->pc);token_push(out,f->return_destination);token_push(out,f->register_count);token_handlers(out,f->handlers,f->handler_count);}}
static FrameShape *linked_read_shapes(NumericReader*r,int*count){*count=numeric_take(r);FrameShape*frames=(FrameShape*)trace_allocate_memory((size_t)*count*sizeof(FrameShape));for(int i=0;i<*count;i++){FrameShape*f=&frames[i];f->function=numeric_take(r);f->pc=numeric_take(r);f->return_destination=numeric_take(r);f->register_count=numeric_take(r);f->handlers=numeric_handlers(r,&f->handler_count);}return frames;}
static LinkedTokens bundle_tokens(const TraceBundle*b){TokenBuffer out={0};token_push(&out,1);token_push(&out,b->node_count);for(int i=0;i<b->node_count;i++){const LinkedNode*n=&b->nodes[i];linked_shapes(&out,n->entry_frames,n->entry_frame_count);TokenBuffer trace={0};trace_tokens(n->trace,&trace);token_block(&out,&trace);free(trace.values);token_push(&out,n->route_count);for(int m=0;m<n->route_count;m++){token_push(&out,n->routes[m].label);token_push(&out,n->routes[m].route.kind);token_push(&out,n->routes[m].route.target);}}token_push(&out,b->entry_count);for(int i=0;i<b->entry_count;i++)token_push(&out,b->entry_nodes[i]);LinkedTokens result={out.count,out.values};return result;}
static TraceBundle*decode_bundle(const int32_t*tokens,size_t count){NumericReader r={tokens,0};numeric_take(&r);TraceBundle*b=(TraceBundle*)trace_allocate_memory(sizeof(TraceBundle));b->node_count=numeric_take(&r);b->nodes=(LinkedNode*)trace_allocate_memory((size_t)b->node_count*sizeof(LinkedNode));for(int i=0;i<b->node_count;i++){LinkedNode*n=&b->nodes[i];n->entry_frames=linked_read_shapes(&r,&n->entry_frame_count);NumericReader tr=numeric_block(&r);n->trace=numeric_trace(&tr);n->route_count=numeric_take(&r);n->routes=(ExitBinding*)trace_allocate_memory((size_t)n->route_count*sizeof(ExitBinding));for(int m=0;m<n->route_count;m++){n->routes[m].label=numeric_take(&r);n->routes[m].route.kind=numeric_take(&r);n->routes[m].route.target=numeric_take(&r);}}b->entry_count=numeric_take(&r);b->entry_nodes=(int*)trace_allocate_memory((size_t)b->entry_count*sizeof(int));for(int i=0;i<b->entry_count;i++)b->entry_nodes[i]=numeric_take(&r);if(r.position!=count)abort();return b;}
static BundleDescription*linked_read_description(NumericReader*r){numeric_take(r);BundleDescription*d=(BundleDescription*)trace_allocate_memory(sizeof(BundleDescription));d->node_count=numeric_take(r);d->nodes=(NodeDescription*)trace_allocate_memory((size_t)d->node_count*sizeof(NodeDescription));for(int i=0;i<d->node_count;i++){NodeDescription*n=&d->nodes[i];NumericReader dr=numeric_block(r);n->description=numeric_description(&dr);n->site_count=numeric_take(r);n->sites=(SiteBinding*)trace_allocate_memory((size_t)n->site_count*sizeof(SiteBinding));for(int s=0;s<n->site_count;s++){n->sites[s].kind=numeric_take(r);n->sites[s].index=numeric_take(r);n->sites[s].label=numeric_take(r);n->sites[s].route.kind=numeric_take(r);n->sites[s].route.target=numeric_take(r);}}d->entry_count=numeric_take(r);d->entry_nodes=(int*)trace_allocate_memory((size_t)d->entry_count*sizeof(int));for(int i=0;i<d->entry_count;i++)d->entry_nodes[i]=numeric_take(r);return d;}
static void linked_free_description(BundleDescription*d){for(int i=0;i<d->node_count;i++){description_free(d->nodes[i].description);free(d->nodes[i].sites);}free(d->nodes);free(d->entry_nodes);free(d);}
static char*solve_extension(const char*packet){static char*output=NULL;free(output);output=NULL;const char*cursor=packet;int mode=read_number(&cursor);if(mode!=5){const char*old=old_solve_extension(packet);output=(char*)trace_allocate_memory(strlen(old)+1);strcpy(output,old);return output;}TokenBuffer input=numeric_tokens(packet);NumericReader r={input.values,0};numeric_take(&r);int action=numeric_take(&r);TraceBundle*b=NULL;TokenBuffer out={0};if(action==0){int count=numeric_take(&r);b=decode_bundle(r.values+r.position,(size_t)count);r.position+=(size_t)count;}else{NumericReader pr=numeric_block(&r);Program p=numeric_program(&pr);NumericReader dr=numeric_block(&r);BundleDescription*d=linked_read_description(&dr);BundleCompileResult compiled=compile_bundle(&p,d);linked_free_description(d);if(!compiled.bundle){token_push(&out,1);token_push(&out,compiled.error.node);token_push(&out,compiled.error.code);output=tokens_text(&out);free(out.values);free(input.values);return output;}b=compiled.bundle;}LinkedTokens encoded=bundle_tokens(b);linked_destroy_bundle(b);b=decode_bundle(encoded.values,encoded.count);free_linked_tokens(&encoded);int runs=numeric_take(&r);token_push(&out,0);token_push(&out,runs);for(int run=0;run<runs;run++){NumericReader sr=numeric_block(&r);Snapshot*s=numeric_snapshot(&sr);Start start={numeric_take(&r),numeric_take(&r)};int batch_count=numeric_take(&r);int32_t(*late)[8]=(int32_t(*)[8])trace_allocate_memory((size_t)batch_count*8*sizeof(int32_t));for(int i=0;i<batch_count;i++)for(int lane=0;lane<8;lane++)late[i][lane]=numeric_take(&r);LinkedObservable*result=run_bundle(b,s,&start,batch_count,(const int32_t(*)[8])late);TokenBuffer values={0};observable_block(&values,result->observable);token_push(&values,result->late_used);token_push(&values,result->event_count);for(int i=0;i<result->event_count;i++){token_push(&values,result->events[i].kind);token_push(&values,result->events[i].node);token_push(&values,result->events[i].detail);}token_block(&out,&values);free(values.values);linked_destroy_observable(result);free(late);free(s);}linked_destroy_bundle(b);output=tokens_text(&out);free(out.values);free(input.values);return output;}

#endif
