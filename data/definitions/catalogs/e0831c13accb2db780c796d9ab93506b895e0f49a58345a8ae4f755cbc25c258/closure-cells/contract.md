# Compile the frozen lexical language to canonical closure bytecode

Mode0 preserves the entire independently frozen legacy interpreter and exact
output, as specified in API.md and the unchanged supplied solve implementation.
Mode1 accepts the same N/F/AST encoding after its leading mode, and asks the new
compile_program endpoint for complete canonical integer IR. The fixed read-only
runner passes that IR to the supplied VM, which executes ONLY the returned IR and
prints `IR <all normalized IR> RUN <all legacy observables>`. Direct interpretation
alone does not produce the required compiled artifact. Whole-file rewrites remain
allowed if they preserve mode0 and implement mode1.

Implement lexical binder resolution, transitive free-variable capture analysis,
assignment-aware private-cell boxing, sorted minimal capture/local layouts, source
function lifting, and exact stack instruction templates in COMPILER_ABI.md. All
source expressions begin with TICK before effects. Preserve every semantic
obligation in API.md, including left-to-right eager operands before type checks,
fuel, errors and prior effects, capture mutation, value-size limits, source closure
IDs and visible reference IDs. Environment/private-cell allocation must not consume
visible reference IDs. Unbound names produce runtime UNBOUND only when entered;
compile unreachable branches and function bodies without premature rejection.

Compile every source lambda, even unexecuted ones. The complete canonical IR and
the full VM result are separate observables; neither is a hash or summary. Invalid
IR yields typed IR_ERROR as documented in VM_API.md; UNSUPPORTED is only the old
endpoint's normal missing-feature response. Only the designated solution module
is editable; runner and VM files are fixed during grading.

Mode1 accepts the ENTIRE legacy language, including lexical binding assignment(opcode7), mutually recursive groups(opcode8), captured mutable parameters and bindings. Mode0 also accepts the entire legacy language.

Inputs have the frozen legacy bounds N1..48,F0..300. Every valid AST must compile,
including source-language errors and diverging terms; the VM's fuel bounds their
execution. See COMPILER_ABI.md for exact binary-free integer layouts/opcodes,
canonical ordering, static storage policy, and function-local jump targets.

Visible examples:
- `1 11 96 0 3 -1 -1 -1 3 0 -1 -1 -1 4 2 1 -1 -1 0 9 -1 -1 -1 7 0 3 -1 -1 3 1 -1 -1 -1 2 0 -1 -1 -1 5 0 5 6 -1 16 0 4 7 -1 6 1 2 8 -1 6 0 0 9 -1` => `IR 1 11 96 3 2 6 1 0 27 0 0 30 0 1 -1 -1 2 27 30 0 24 0 10 0 0 1 3 7 0 8 1 0 9 0 2 4 1 12 1 8 0 0 8 0 4 0 3 1 9 9 1 3 0 22 0 0 7 0 5 4 0 0 6 3 0 13 0 30 0 2 6 1 6 1 30 4 0 1 5 0 6 0 30 0 RUN OK I 9 F 85 T 0 H 0`
- `1 16 96 0 2 -1 -1 -1 3 0 -1 -1 -1 3 2 -1 -1 -1 18 0 1 2 -1 7 0 3 -1 -1 3 0 -1 -1 -1 16 0 4 5 -1 4 2 6 -1 -1 0 7 -1 -1 -1 12 0 8 -1 -1 3 1 -1 -1 -1 0 3 -1 -1 -1 5 0 10 11 -1 9 0 9 12 -1 6 1 7 13 -1 6 0 0 14 -1` => `IR 1 16 96 3 2 21 1 0 42 0 0 45 0 1 -1 -1 2 42 45 0 23 0 15 0 0 1 2 7 0 8 1 0 14 0 7 4 1 12 1 8 0 0 13 0 9 0 8 1 7 17 0 0 12 0 10 4 0 0 11 1 3 13 0 14 0 30 0 7 21 1 21 1 45 16 0 6 0 4 0 3 0 1 5 0 6 0 0 2 4 0 24 0 10 0 3 0 22 0 0 5 5 0 6 0 30 0 RUN OK P R 0 I 5 F 80 T 0 H 1 0 I 7`
- `1 26 96 3 2 -1 -1 -1 0 0 -1 -1 -1 22 0 0 1 -1 0 11 -1 -1 -1 3 1 -1 -1 -1 3 2 -1 -1 -1 0 1 -1 -1 -1 19 0 5 6 -1 5 0 4 7 -1 15 0 2 3 8 4 2 9 -1 -1 3 3 -1 -1 -1 0 0 -1 -1 -1 22 0 11 12 -1 0 12 -1 -1 -1 3 0 -1 -1 -1 3 3 -1 -1 -1 0 1 -1 -1 -1 19 0 16 17 -1 5 0 15 18 -1 15 0 13 14 19 4 3 20 -1 -1 3 0 -1 -1 -1 0 3 -1 -1 -1 5 0 22 23 -1 8 8 10 21 24` => `IR 1 26 96 4 3 30 1 0 63 2 0 76 0 1 77 0 1 -1 -1 2 76 77 0 19 0 25 31 0 31 1 0 10 4 1 12 1 9 0 0 21 4 0 12 2 9 1 0 24 0 22 4 0 6 0 0 23 1 3 13 0 30 0 10 30 1 30 1 77 23 0 9 0 2 0 0 4 0 0 1 1 0 28 0 20 11 0 3 1 11 21 22 0 8 0 4 5 0 6 0 0 7 0 5 4 0 0 6 1 1 25 0 13 0 30 0 21 63 1 63 1 76 23 0 20 0 13 0 11 4 0 0 12 1 0 28 0 20 11 0 14 1 12 21 22 0 19 0 15 5 0 6 0 0 18 0 16 4 0 0 17 1 1 25 0 13 0 30 0 RUN OK I 12 F 58 T 0 H 0`
