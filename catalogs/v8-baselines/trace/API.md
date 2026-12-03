# Native module API

The fixed runner calls `solve(packet)` for each independent numeric input line.
The shared behavior and numeric schema are in `CONTRACT.md`. Modules have no
external dependencies and do not read files, stdin, or environment themselves.
Each solve creates an isolated machine. The public types also permit callers to
inspect initialized or completed machine state. Values and program structures
must satisfy the same contract as decoded packets.

|Language|Module|Entry point|Machine operation|
|---|---|---|---|
|Python 3.13|solution.py|`solve(packet: str) -> str`|`Machine(Program.decode(packet)).run().output()`|
|JavaScript Node 20|solution.mjs|exported `solve(packet)`|`new Machine(Program.decode(packet)).run().output()`|
|Rust 1.85 std|solution.rs|`pub fn solve(packet: &str) -> String`|`Machine::new(Program::decode(packet))`; `run()`; `output()`|
|C11 GCC14|solution.h|`static char *solve(const char *packet)`|`decode_program`; `initialize_machine`; `run_machine`; `machine_output`|

Python exposes `Tag`, `Status`, `Error`, `Value`, `HeapObject`, `Instruction`,
`Function`, `Program`, `Handler`, `Frame`, `Machine`. JavaScript exports `Tag`,
`Status`, `ErrorCode`, `Value`, `HeapObject`, `Instruction`, `FunctionCode`,
`Program`, `Handler`, `Frame`, `Machine`. Rust's public types are `Value`,
`Status`, `ErrorCode`, `HeapObject`, `Instruction`, `Function`, `Program`,
`Handler`, `Frame`, `Machine`; integer and reference variants are distinct enum
cases. C exposes `ValueTag`, `Status`, `ErrorCode`, `Value`, `HeapObject`,
`Instruction`, `Function`, `Program`, `Handler`, `Frame`, `Machine`.

Registers and heap fields contain typed values. Frame state includes function
index, PC, registers, return destination and handler stack. Machine state includes
program, mutable globals, allocated heap, active frames, emissions, steps, status
and result. Python/JavaScript/Rust status is absent/null/None while running; C uses
RUNNING=-1. A completed machine's `run` operation has no further effect. Inspecting
or serializing output is supported after completion. C's returned solve string is
owned by the module and replaced by the next solve; callers copy it to retain it.
C's `machine_output` accepts a caller-owned buffer of at least 32768 bytes.

Programs expose their budget, initial globals, function definitions and entry
arguments. Each function exposes arity, register count and instructions. Each
instruction exposes opcode plus its four operands. Python and C use snake_case,
JavaScript uses camelCase. Rust enum heap objects and values expose their contents
through ordinary variant matching. Heap references in machine state are allocation
indices; only wire output uses reachable-heap BFS normalization.
