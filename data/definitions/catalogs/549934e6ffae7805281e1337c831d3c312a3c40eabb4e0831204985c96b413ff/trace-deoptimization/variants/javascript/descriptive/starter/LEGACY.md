# Legacy bytecode machine

`solve(packet)` executes a complete bytecode program and returns one numeric line.
The fixed runner reads one packet per line and prints one result. There are no
external effects or libraries. All counts and indices below are decimal integers;
indices start at zero. Inputs satisfy this schema; malformed packets are outside
this API. Integer literals and initial values are signed 32-bit integers.

A packet is `budget global_count globals... function_count functions... argument_count arguments...`.
Budget is 1..2048, globals 0..8 (initial integers), functions 1..8; entry function is
0. Each function is `arity register_count instruction_count instructions...`, with
arity 0..8, registers max(1,arity)..32, and 1..96 instructions. The sum of all
function instruction counts is at most 96. Entry argument_count equals its arity
and entry arguments are integers. A function instruction is five integers
`opcode a b c d`. Unused operands must be zero. Registers and global/function
indices must exist; control targets are 0..instruction_count inclusive. CALL's
argument range must fit its caller registers and count must equal callee arity.
GET/SET field indices are 0 or 1. All other operand shapes are in the table.

|Opcode|Name|Operands|Meaning|
|---:|---|---|---|
|0|CONST|a=destination,b=integer|write integer b|
|1|MOVE|a=destination,b=source|copy value (preserve reference identity)|
|2|ADD|a=destination,b=left,c=right|integer addition modulo 2^32, interpreted signed|
|3|EQ|a=destination,b=left,c=right|integer 1 iff identical typed values, otherwise 0|
|4|PAIR|a=destination,b=left,c=right|allocate pair with the two values|
|5|CELL|a=destination,b=initial|allocate mutable cell|
|6|GET|a=destination,b=object,c=field|read pair field 0/1 or cell field 0|
|7|SET|a=object,b=field,c=value|write pair field 0/1 or cell field 0|
|8|GGET|a=destination,b=global|read global|
|9|GSET|a=global,b=source|write global|
|10|EMIT|a=source|append integer to emission log|
|11|JUMP|a=target|set PC|
|12|JNZ|a=condition,b=target|integer nonzero: jump; zero: next|
|13|CALL|a=destination,b=function,c=first argument register,d=count|call with copied contiguous arguments|
|14|RETURN|a=source|return value to caller destination or finish entry|
|15|TRY|a=handler target,b=error destination|push handler in current frame|
|16|ENDTRY|all zero|pop newest current-frame handler if present, otherwise no effect|
|17|THROW|a=source|raise value; catch at newest handler in newest frame having one|

Values are tagged integers (tag 0), pair references (tag 1), and cell references
(tag 2). Only EQ accepts any combination of types: references compare true only
for the same allocated object and same type. Arithmetic, EMIT and JNZ require
integers. GET and SET require a reference and a field belonging to that object;
a cell's field 1 is a type error. There is no implicit coercion. Stored references
may alias and form arbitrary cycles. No heap collection occurs during execution.
There are at most 128 allocated objects and 16 active frames including entry.

The public source exposes Program/Function/Instruction, Value/HeapObject,
Frame/Handler, and Machine state (program, globals, heap, frames, emissions,
steps, status, result). Calling `Machine.run` completes execution. The wire-facing
`solve` decodes and initializes that state. Register arrays start at integer zero,
then arguments populate registers 0..arity-1. Frame PC starts at zero. Each frame
owns its handler stack and the destination in its caller for its eventual return.

Execution checks budget first, then PC. If steps equals budget before the next
instruction, it stops with LIMIT, even if that PC would fall through. Otherwise
PC equal to instruction_count is fatal FALLTHROUGH without consuming a step.
A fetched instruction increments steps once and advances PC to its successor
before executing. Operands are read from the pre-write register values; all
required type checks happen before the instruction's effects. ADD checks left
then right. PAIR/CELL capture source values, then check allocation capacity,
allocate, and write destination. CALL captures arguments, then checks frame
capacity, and pushes a zero-initialized frame; caller PC is already advanced.
RETURN removes the frame and all its handlers, then writes caller destination;
return from entry finishes successfully. Reaching a budget exactly on RETURN
still succeeds.

THROW copies its value before unwinding. Frames with no handlers are removed;
the selected handler is popped, all older handlers in that frame remain, its
error destination is assigned the thrown value, and its PC becomes the target.
If no handler exists execution ends with that thrown value. Effects, allocations,
and emissions are never rolled back. Runtime failures are fatal and cannot be
caught. No additional step is charged for checking, handler search or unwinding.

Output is `status steps result_tag result_payload emission_count emissions...
global_count (tag payload)... heap_count heap_records...`. Status 0 is success,
1 is unhandled THROW, 2 is runtime error, 3 is LIMIT. Runtime errors have integer
result codes: 1 TYPE, 2 HEAP, 3 STACK, 4 FALLTHROUGH. LIMIT result is integer 0.
EMIT's log contains integers. Result/globals retain references even on errors.

Heap records describe precisely the objects reachable from result and globals,
not all allocated objects. Canonical IDs are assigned by breadth-first first
encounter: visit result first, then globals in index order; enqueue unseen
references as visited; then process each enqueued object in assigned-ID order,
visiting pair fields left-to-right or the cell's single field. Every output
reference payload is that object's assigned ID. A heap record is `1 left_tag
left_payload right_tag right_payload` for a pair, or `2 field_tag field_payload`
for a cell. Records appear in assigned-ID order, with their IDs implicit. This
terminates for cycles, retains all alias information, and is independent of
unreachable allocations. Integer payloads are emitted signed and canonical;
other output numbers are nonnegative. No allocation addresses appear in output.
