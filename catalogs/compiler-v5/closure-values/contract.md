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

Mode1 excludes lexical binding assignment(opcode7) and recursive groups(opcode8). ALL other legacy constructs, including mutable reference contents, remain valid. Mode0 accepts the entire legacy domain without this restriction.

Inputs have the frozen legacy bounds N1..48,F0..300. Every valid AST must compile,
including source-language errors and diverging terms; the VM's fuel bounds their
execution. See COMPILER_ABI.md for exact binary-free integer layouts/opcodes,
canonical ordering, static storage policy, and function-local jump targets.

Visible examples:
- `1 8 96 0 13 -1 -1 -1 3 0 -1 -1 -1 3 1 -1 -1 -1 18 0 1 2 -1 4 1 3 -1 -1 0 4 -1 -1 -1 5 0 4 5 -1 6 0 0 6 -1` => `IR 1 8 96 2 2 12 1 0 21 0 0 -1 -1 1 21 0 12 0 7 0 0 1 13 8 0 0 6 0 4 4 0 12 1 0 5 1 4 13 0 30 0 4 12 1 12 1 21 7 0 3 0 1 5 0 0 2 4 0 24 0 30 0 RUN OK I 17 F 88 T 0 H 0`
- `1 14 96 0 3 -1 -1 -1 12 0 0 -1 -1 3 0 -1 -1 -1 13 0 2 -1 -1 4 2 3 -1 -1 3 0 -1 -1 -1 0 9 -1 -1 -1 14 0 5 6 -1 3 1 -1 -1 -1 2 0 -1 -1 -1 5 0 8 9 -1 16 0 7 10 -1 6 1 4 11 -1 6 0 1 12 -1` => `IR 1 14 96 3 2 12 1 0 36 0 0 39 0 0 -1 -1 2 36 39 0 26 0 13 0 1 0 0 1 3 17 0 8 1 0 12 0 4 4 1 12 1 8 0 0 11 0 7 0 5 4 1 0 6 1 9 19 0 22 0 0 10 0 8 4 0 0 9 3 0 13 0 30 0 4 12 1 12 1 39 5 0 3 0 2 5 0 18 0 30 0 RUN OK I 9 F 82 T 0 H 1 0 I 9`
- `1 11 96 0 12 -1 -1 -1 3 0 -1 -1 -1 3 1 -1 -1 -1 18 0 1 2 -1 4 2 3 -1 -1 4 1 4 -1 -1 0 5 -1 -1 -1 5 0 5 6 -1 0 8 -1 -1 -1 5 0 7 8 -1 6 0 0 9 -1` => `IR 1 11 96 3 3 12 1 0 15 2 0 30 0 0 -1 -1 1 30 0 16 0 10 0 0 1 12 8 0 0 9 0 7 0 5 4 0 12 2 0 6 1 5 13 0 0 8 1 8 13 0 30 0 4 12 1 12 2 15 30 7 0 3 0 1 5 1 0 2 5 0 24 0 30 0 5 15 1 15 1 30 5 0 4 4 0 5 0 12 1 30 0 RUN OK I 17 F 85 T 0 H 0`
