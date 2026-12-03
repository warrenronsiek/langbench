# Canonical closure compiler ABI, version1

`compile_program(line)` accepts the exact original legacy `N F records...` input,
without an outer mode. It returns one space-separated integer IR string. The
read-only runner handles outer mode0 by calling the frozen `solve(rest)` and
outer mode1 by calling `compile_program(rest)` then the fixed VM. A valid compiled
result is printed as `IR <entire normalized integer IR> RUN <full legacy output>`.
The VM consumes only the returned IR, never evaluates the source AST. `UNSUPPORTED`
is a normal starter response, printed unchanged. Any other invalid IR produces
`IR_ERROR <reason>` as a normal one-line response; partial IR/execution is not printed.
There are no hashes, omitted functions or truncated values.

IR header: `1 N F B G`. N and F preserve source node count/fuel; B is binder count,
G is function count (root plus EVERY source lambda, including never-executed ones).
Then B sorted binder records `id owner_function_index boxed`. Binder IDs are
`3*node` for a LET binding or lambda parameter, `3*node+1` and `3*node+2` for the
first/second REC2 bindings. `boxed` is0or1. The owner is the activation containing
that binding; a parameter belongs to its own lambda function, not the parent.

Functions are ordered: root first(sourceID -1), then lambdas ascending source node
ID. Each descriptor is `sourceID parameterBinderID localCount locals...
captureCount captures... instructionCount (opcode operand)...`. Root has parameter
-1; a lambda's parameter is3*sourceID. Locals and captures are sorted binder-ID
lists without duplicates; local lists contain exactly that function's owned
binders, including its parameter. Capture lists contain exactly its free binders,
including pass-through captures needed solely to construct descendant closures.
A captured binder belongs to an enclosing function; unbound names have no binder
and no capture entry. Canonical resolution is lexical: LET initializer uses old
scope; its body uses the new binding. Both REC2 names scope over both RHS lambdas
and the body. Parameters shadow outer/group bindings. Capture analysis is static
and includes both branches, even if one is never executed.

A binder is boxed exactly when it is captured by any lambda AND is the resolved
target of any lexical ASSIGN, OR when it is one of the two REC2 binders. REC2 boxing
is a specified recursive-initialization ABI requirement. Other bindings, including
bindings whose reference contents change, are direct values. Thus all captured
immutable binding values are copied into environments; captured mutable bindings
share private cells. Private cells/environments never consume visible reference
IDs. Storage policy is based on syntax, without reachability or constant folding.

Every instruction is exactly TWO integers. Unused operands must be0. Raw slot
operations use zero-based descriptor positions, never binder IDs. Jump operands
are absolute instruction indices within the current function. Function operands
are descriptor indices. Function bodies include RETURN as the final instruction.
Root code compiles the root expression; lambda code compiles only its body.
All expression compilation is left-to-right and starts with TICK(nodeID). A lambda
literal's creation TICK belongs to its enclosing function; calling it enters its
body code without charging another lambda TICK.

|op|name|operand / stack effect|
|---|---|---|
|0|TICK|source node ID; consume fuel before effects, or fail FUEL|
|1|INT|integer -1000..1000; push value|
|2|BOOL|0or1; push value|
|3|UNIT|0; push unit|
|4|RAW_LOCAL|slot; push direct value or private cell|
|5|RAW_ENV|slot; push captured direct value or private cell|
|6|UNBOX|0; replace private cell with current stored value|
|7|BOX|0; replace value with newly allocated private cell|
|8|STORE_LOCAL|slot; pop raw value/cell into local; pushes nothing|
|9|STORE_BOX_LOCAL|slot; pop value into cell stored in local; pushes nothing|
|10|STORE_BOX_ENV|slot; pop value into captured cell; pushes nothing|
|11|UNBOUND|0; fail UNBOUND, preserving prior effects|
|12|MAKE_CLOSURE|function index; pop its captureCount raw items in list order, push closure|
|13|CALL|0; pop argument then callee, check closure after both evaluations; invoke|
|14|PAIR|0; pop right then left; size check63; push pair|
|15|FIRST|0; pop pair, check type, push first|
|16|SECOND|0; pop pair, check type, push second|
|17|REF_NEW|0; pop initial value; allocate visible reference or HEAP|
|18|REF_READ|0; pop reference, check type, push current contents|
|19|REF_WRITE|0; pop new value then reference, check type, write, push unit|
|20|BRANCH_FALSE|target; pop/check Boolean; jump iffalse|
|21|JUMP|target; unconditional jump|
|22|DROP|0; pop item|
|23|EMIT|0; append top value to emissions, keep value on stack|
|24|ADD|0; pop right then left; check two integers, saturate, push integer|
|25|SUB|0; asADD, left-right|
|26|MUL|0; asADD, left*right|
|27|LT|0; check integers; push Boolean(left<right)|
|28|EQ|0; check integers; push Boolean(left==right)|
|29|NOT|0; check Boolean; push negation|
|30|RETURN|0; return the single expression result to caller, or finish root|
|31|ALLOC_BOX_LOCAL|slot; create uninitialized private cell in local, no stack effect|

CALL creates a fresh activation and initializes its parameter slot with the
argument, allocating a private cell iff the parameter descriptor is boxed. Other
locals start uninitialized. A private cell can be captured before initialization,
but reading an uninitialized local/cell is invalid IR (`IR_ERROR <reason>`), never a new
source-language error. Valid canonical REC2 initializers are direct lambdas, so
no source execution reads an uninitialized group cell.

Canonical instruction templates (concatenation is literal, with no optimization):
- Literal: TICK then INT/BOOL/UNIT. Variable: TICK, RAW_LOCAL/RAW_ENV of resolved
  binder, then UNBOX iff boxed; an unbound variable is TICK,UNBOUND.
- Lambda: TICK; for each sorted capture emit one RAW_LOCAL/RAW_ENV selecting its
  current raw storage; MAKE_CLOSURE. Do not inline its body here.
- LET: TICK; compile initializer; BOX iff boxed; STORE_LOCAL; compile body.
- ASSIGN: TICK; compile RHS first; STORE_LOCAL for direct local, otherwise
  STORE_BOX_LOCAL/STORE_BOX_ENV; UNIT. If unbound, emit UNBOUND after RHS (no UNIT).
- REC2: TICK; ALLOC_BOX_LOCAL first binder then second; compile first lambda;
  STORE_BOX_LOCAL first; compile second lambda; STORE_BOX_LOCAL second; compile body.
- APP, PAIR, REF_WRITE and integer binary operators: TICK; compile both children
  in source order; the corresponding operation. Unary operators: TICK; child; op.
- IF: TICK; condition; BRANCH_FALSE(else start); consequent; JUMP(end); alternative.
  End points to the next instruction (including the final RETURN when applicable).
- SEQUENCE: TICK; first; DROP; second. EMIT: TICK; child; EMIT.
- Append RETURN to every function's compiled expression. Do not emit other code.

The fixed VM strictly validates token counts, bounded metadata, unique/sorted
binder/local/capture lists, ownership, parameter declarations, slots, opcode
operands and jumps before execution. Dynamic malformed stack operations, invalid
private-cell operations, and unexpected function fallthrough become IR_ERROR with a typed reason.
It uses a high dispatch guard (at least100,000 instructions), beyond all canonical
programs for N<=48,F<=300; hitting that guard is IR_ERROR with a typed reason. Source errors are only
FUEL/UNBOUND/TYPE/HEAP/VALUE and retain prior emissions/visible heap exactly as the
legacy API requires. Visible closure rendering uses sourceID, not descriptor index.

## Finite canonical IR bound

Every source tree node is emitted exactly once across the root/lifted bodies.
Let N<=48, L be lambda count, G=L+1<=N, B be binder count, and C be the total
number of function-capture entries. Each node introduces at most two binders,
so B<=2N<=96; the total local-list length is exactly B. Every lambda captures
bindings from its one lexical environment, which has at most eight visible names,
so C<=8*(G-1)<=376, including pass-through captures.

There is one TICK per node and one RETURN per function. A lambda literal adds at
most eight raw capture loads and MAKE_CLOSURE; every other node adds at most four
non-TICK instructions (REC2's two allocations and two stores). Thus the deliberately
loose bound I<=10N+G<=528 covers every canonical instruction. Native storage1024
and emission-frame storage64 exceed I and the maximum48-node structural depth.
The IR has at most `5+3B+5G+B+C+2I <= 2061` integer tokens. Every token has at most
five characters (the longest is an integer literal such as -1000), giving at most
12,365 bytes with single spaces. This is below the VM's16,384-byte and8192-token
limits without restricting any valid legacy input. Binder IDs are0..143;
function/source/local/jump indices also fit these bounds. Actual entire case-stream
sizes are measured separately before calls. VM_API.md proves the complete combined
IR/RUN output fits the unchanged external capture limit.

Canonical runtime storage also follows source bounds rather than a timing guess.
Every CALL is charged by a source APP entry, so active frames<=F+1<=301. A single
function owns at most48 locals: each local LET costs its own source node, each
REC2 contributes two locals but also requires two separate RHS lambda nodes, and
its function parameter has its own lambda node. Thus active locals<=301*48=14,448,
below16,384. There are at mostF executed lambda literals, each copying<=8 captures,
so copied capture storage<=2400. Ordinary value creation costs at most one value
per entered expression; boxing adds at most one for LET, one for a CALL parameter,
and two for REC2, a loose total<=5F+1=1501 values/private cells, below4096. A source
entry performs at most nine own operand pushes (a lambda's eight raw captures and
its closure); at most F calls/root return additional results. Thus even cumulative
pushes<=9F+F+1<=3001, and the simultaneous operand stack is below4096. Each charged entry executes at most ten own
instructions; completed calls/root add at most F+1 RETURNs and fuel exhaustion adds
at most one failed TICK. Even the looser20F+100<=6100 dispatch bound is far below
the100,000 guard. These are conservative joint bounds, not measured maxima.
