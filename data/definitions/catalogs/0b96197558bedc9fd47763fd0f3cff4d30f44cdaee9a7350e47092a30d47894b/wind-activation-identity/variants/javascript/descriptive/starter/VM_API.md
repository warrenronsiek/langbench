# Fixed public bytecode VM

`run_ir(ir)` accepts the integer IR specified in `COMPILER_ABI.md` and returns one
line. C names the entry point `vm_run_ir`; Python/JavaScript/Rust use `run_ir`.
The VM executes only IR: it never receives or evaluates the source AST. Success,
including a source-language error, returns `IR <entire normalized integer IR> RUN
<entire legacy observable>`. Malformed IR returns only `IR_ERROR <reason>` and
normal process exit zero. No partial IR, trace or heap accompanies an IR error.
The fixed outer runner handles the exact starter sentinel `UNSUPPORTED` before
calling this VM. Existing mode0 execution stays in the original interpreter.

Integers use optional minus followed by 1..10 ASCII decimal digits; their numeric
magnitude is at most 1,000,000,000. Leading zeroes are accepted and normalized;
plus signs, Unicode digits and non-ASCII whitespace are rejected. Only ASCII
space, tab, CR and LF separate integers. Input is at most 16,384 UTF-8 bytes and
8,192 integer tokens. The whole input is parsed and all metadata/code validated
before execution. C checks null and bounded string length before numeric parsing;
its helpers and output buffer have a separate `vm_` prefix.

Header bounds are version1, source N=1..48, fuel0..300, binder count0..3*N and
function count1..N+1. Binder IDs are distinct ascending integers in0..3*N-1;
owners are existing function indices, boxed flags0or1. Root source/parameter are
both-1 and root captures are empty. Lambda source IDs are distinct ascending
integers in0..N-1; parameter ID must be3*sourceID. Each parameter must occur in
that function's local list. Sorted distinct local lists contain exactly the
owned binders; sorted distinct capture lists contain existing binders owned by
other functions. This structural validation does not prove a source compiler's
lexical analysis: canonical IR equality is a separate graded obligation.

There are at most4,096 total instructions, each exactly two integers, and at
most8,192 total local-list entries and8,192 capture-list entries. Every function
has at least one instruction and ends in RETURN with operand0. Opcodes are0..31.
Integer/Boolean/TICK operands, local/environment slot positions, function targets
and absolute same-function jumps must be within their specified domains. Root
cannot be a MAKE_CLOSURE target. Unused operands must be zero. Box stores and
ALLOC_BOX_LOCAL require a descriptor marked boxed. Extra or truncated integers
are rejected. Invalid lengths/counts cannot create an unbounded parsing loop.

Runtime limits are4,096 operand entries,512 active call frames,16,384 active local
slots,4,096 allocated values/private cells,8,192 copied closure-capture slots,
300 emissions and100,000 instruction dispatches. Hitting one of the storage caps
is IR_ERROR RESOURCE; dispatch exhaustion is IR_ERROR GUARD. The source limits
keep canonical execution far below these safety caps: each source entry spends
fuel, each closure captures at most the eight names visible at its source site,
and bookkeeping is finite per expression. The compiler ABI gives a conservative
canonical dispatch bound. Private cells and capture storage do not consume the
32 source-visible reference identities. Private cell objects cannot appear in
ordinary values, parameters, pairs, heap contents, emissions or final results.
A captured private cell may be uninitialized; UNBOX of it is invalid IR. A direct
uninitialized local is also invalid IR. CALL allocates fresh local storage and a
fresh private parameter cell exactly when the parameter descriptor is boxed.
RETURN requires exactly one value above the current activation's operand base.

Source errors retain the original FUEL/UNBOUND/TYPE/HEAP/VALUE behavior, remaining
fuel, complete emissions and every source-visible heap cell. TICK is the only
operation consuming fuel. Both operand expressions precede binary type checking.
Pair expansion is bounded at63 constructors; scalar leaves include closures and
references, rendered as original lambda source IDs and visible allocation IDs.
Private environment/binding/value allocation indices never render.

Typed IR errors are SIZE (byte/token bound), TOKEN (integer lexical/range error),
HEADER (header domains), LENGTH (truncated/extra stream), BINDER (IDs/flags/owner
record), FUNCTION (function/parameter/list shape, final RETURN or fallthrough),
OPCODE (unknown instruction), OPERAND (invalid operand/slot/jump), STACK (underflow
or invalid return arity), STORAGE (uninitialized or invalid private-cell usage),
RESOURCE (runtime storage cap), and GUARD (dispatch cap). Multiple simultaneous
violations need not choose a particular reason; all are normal typed rejection.

Full-output storage proof: an expanded value of size<=63 has at most32 scalar
leaves and31 pair tags. Its longest rendering is317 ASCII bytes (integers can
render as `I -1000`); including its separator costs at most318. Even noncanonical
IR can retain at most300 emissions,32 heap cells and one result, giving at most
333*318 bytes. Heap IDs cost at most96 additional bytes; status/count/fuel labels
fit within100. Normalized IR cannot exceed its16,384-byte original input. Thus
`IR ... RUN ...` is at most16,384+8+333*318+96+100=122,482 bytes, below the unchanged
131,072-byte capture and C-output-buffer limits. IR rejection lines are shorter.
The fixed VM uses no network, filesystem access, model calls or host execution.
