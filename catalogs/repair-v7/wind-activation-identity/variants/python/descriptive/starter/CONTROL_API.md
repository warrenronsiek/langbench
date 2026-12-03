# Extended control runtime API and canonical IR version2

This extends the supplied working module. The original API, compiler ABI and VM
API continue to govern modes0/1; this document governs new modes2..5.

## Compatibility and interfaces

Outer modes0 and1 retain every original input, output, error, fuel rule and
canonical version1 instruction exactly. No continuation or extra fuel event is
introduced into an old-mode execution. New modes use the extended semantics below.

The fixed runner owns mode selection, late-input separation and IR presentation.
The editable module adds three string interfaces:

- `solve_control(program_with_inputs)` returns the extended observable.
- `compile_control(program)` receives only `N F records...` and returns version2
  numeric IR. It does not receive runtime inputs.
- `run_control_ir(ir, inputs)` receives only numeric IR and the separate input
  packet `A values...`. It returns the extended observable, or a typed `IR_ERROR`.
  C names this entry point `control_run_ir`; other languages use `run_control_ir`.

The outer input modes are:

- `0 program`: unchanged legacy evaluation.
- `1 program`: unchanged version1 compilation and VM.
- `2 program A values...`: direct extended AST evaluation.
- `3 program A values...`: compile once, then execute the returned IR with inputs.
- `4 Q ir-integers... A values...`: direct version2 IR execution; Q is the exact
  number of IR integers. No AST is supplied to this entry point.
- `5 program A1 values... A2 values...`: compile exactly once, then execute that
  same IR twice with two separate late-input packets and completely fresh runtime
  state, including fuel, heap, counters and emissions.

Here `program` is `N F` followed by exactly N five-integer records. In new modes
N=1..48 and F=0..300, with the original postordered-tree shape and old payload
domains. Each input packet contains A=0..8 signed integers in[-1000,1000].
The runner splits packets using N and Q; input values are never appended to the
argument passed to `compile_control`. Modes3/4 print `IR <full normalized IR> RUN
<observable>`; mode5 prints `IR <full normalized IR> RUN1 <observable> RUN2
<observable>`. Typed IR errors replace the entire line. The literal sentinel
`UNSUPPORTED` is accepted only as the documented unfinished-starter outcome.
Other modes/invalid encodings are outside the source-input contract. Malformed
version2 IR is inside the IR rejection contract, as specified below.

## Source additions and values

The original opcodes0..23 remain available, with extended-mode fuel below. Add:

|opcode|expression|payload|children|
|---|---|---|---|
|24|CALLCC|0|procedure expression|
|25|WIND|0|before expression, body expression, after expression|
|26|INPUT|index0..7|none|

INPUT returns the indexed runtime integer; a missing index fails `INPUT` after
its expression-entry charge. It does not consume or advance an input stream.

Values gain a callable continuation rendered `K <identity>`. IDs start at0 and
increase on successful capture allocation. Continuations, like closures, are
scalar leaves for the existing size63 expanded-pair rule. Existing integer,
Boolean, unit, pair, closure and reference operations retain their type rules.
Integer equality remains integer-only. No continuation or wind extent consumes a
source-visible reference ID. Private binding locations and dynamic control objects
are opaque. Existing full result, emission, heap and closure rendering is preserved.

## Application and capture

Application evaluates callee then argument, including both operands' effects,
before an APPLY event and before checking that the callee is callable. A closure
creates a fresh parameter binding then enters its body in its captured environment.
A continuation accepts one arbitrary value and begins an abortive transfer to its
captured return context. It never returns to the invoking application context.
Noncallable values fail TYPE only at actual application, after the APPLY charge.

CALLCC first evaluates its procedure expression. It then spends the capture event,
allocates the next K identity and captures the current return continuation (the
context that will consume CALLCC's result), including its active wind chain. It
applies the evaluated procedure to this K through the ordinary APPLY rule. A normal
procedure return becomes the CALLCC result; invoking K supplies the invocation's
argument as that result. A K is itself an allowed CALLCC procedure.

Continuations have unlimited extent within this one bounded run and are multi-shot.
Every invocation restores a fresh copy of captured control state: pending expression
work, operand stacks, call activations, raw direct local values and pending wind/
transfer administration. Restoring control never rolls back the heap, mutable
lexical binding locations, remaining fuel, emissions, runtime inputs, allocated K/W
identities or their live allocation counters. A direct immutable value is copied;
a raw private cell is copied as the same shared cell identity. Consequently any
syntactically assigned lexical binder must retain one shared mutable location
even when no source lambda captures it. Captured continuation objects and pending
transfer targets are immutable handles, not recursively copied historical graphs.

## Dynamic extents

WIND evaluates its three operand expressions eagerly in source order, before any
callability check or callback. It then spends one wind-allocation event and
allocates a fresh W identity. This allocation precedes the before call: escaping
from before still leaves the allocation counter advanced. Capturing and later
resuming a before callback retains that same already allocated identity.

All three values are unary callable procedures (closures or Ks), applied with
implicit unit U through ordinary APPLY and closure-parameter rules. Their
callability is checked only when actually called. WIND calls before, activates
its W only after before returns normally, calls body, saves its result, removes W,
then calls after. After's value is ignored; normal WIND returns the saved body
result. Both before and after execute outside their own W, with all outer active
extents still active. No implicit AST expression represents the unit argument.

An active wind chain is an ordered list of W identities outermost first. Invoking
a K compares the current chain with its captured destination chain by identity,
retaining their longest common prefix. It leaves obsolete extents innermost first,
removing each W before applying its after callback. It then enters missing
destination extents outermost first, applying each before callback while that W
is absent, and installing W only after the callback returns normally. Extents from
different activations of the same source WIND are distinct. Once chains match,
TRANSFER_COMMIT spends fuel, installs the saved destination control and delivers
the invocation value. No old operand/call context from the invoking site survives.

Callbacks may themselves invoke or capture Ks. A new invocation abandons the
previous pending transfer just as it abandons any other current continuation.
A K captured inside a callback may later restore that callback and its pending
normal-return or transfer work. On its normal return, continue from the current
live wind chain and recompute the identity comparison with the pending destination;
do not blindly execute a previously computed exit/entry list. A restored pending
transfer also spends TRANSFER_COMMIT when it finally installs its destination.
These rules apply equally to callbacks entered by normal WIND execution and by
continuation transfer. Shared stores and allocation counters remain live throughout.

The first source failure FUEL/UNBOUND/TYPE/HEAP/VALUE/INPUT terminates immediately,
including inside a callback. Fatal failure does not implicitly unwind or run any
remaining after callbacks. This is an explicitly bounded language, not a claim of
full compatibility with a host language's continuation or exception semantics.

## Extended-mode fuel: exact ordering

Each event below spends one unit before the event's effect. At zero fuel it fails
FUEL with no decrement and no effect from that event. Previous effects remain.

1. Every attempted AST expression entry, as in the old semantics.
2. Every APPLY attempt, including implicit before/body/after calls and K calls,
   after all explicit operand expressions and before the callable type check.
3. Every closure parameter binding, after the callable check and before body entry.
4. Every LET binding, after initializer evaluation and before the binding exists.
5. Each of the two REC2 bindings, in declared order and before either RHS lambda.
6. Every K capture allocation, after CALLCC's child evaluation and before identity
   allocation/capture, followed by its separate ordinary APPLY attempt.
7. Every W allocation, after all three WIND children and before identity allocation.
8. Every EMIT append, after its child and before adding the value to the trace.
9. Every TRANSFER_COMMIT immediately before installing a destination continuation.

There are no other charges: primitive type checks, pair arithmetic, storage loads,
ordinary returns, boxing, assignment stores and wind-chain list administration do
not independently spend fuel. Binding charges occur regardless of boxing policy.
Capture does not restore fuel. The transfer-commit charge is required even if a
restored callback completes an old transfer without a new source expression.

## Complete observable

An extended observation is the entire original `OK <value>` or `ERROR <reason>`
followed by `F ... T ... H ...`, then `K <allocated-K-count> W <allocated-W-count>
A <active-count> <active-W-IDs outermost first>`. Successful allocation advances its
counter exactly once. Fatal errors preserve counters and the currently active
chain. A normal source return has no active winds. Mode5 reports two independent
complete observations; no state or identity is shared between its runs.

## Canonical compiler ABI, version2

Version2 retains the entire version1 numeric structure, lexical binder IDs,
lambda/function ordering, sorted locals/captures, resolution and pass-through
capture policy. The header begins2. All syntactically assigned binders are boxed,
whether captured by a source lambda or not; REC2 binders are always boxed. All
other binders remain direct. Assignment analysis includes its RHS and all branches.
Mode1 version1 boxing and code are unchanged.

Existing templates remain exact except LET inserts `BIND_CHARGE 0` immediately
after its compiled initializer and before optional BOX/STORE_LOCAL. REC2's existing
ALLOC_BOX_LOCAL instructions each perform their binding charge before allocation.
Extended CALL performs APPLY and, for a closure, parameter-binding charges. EMIT
performs its append charge. Existing TICK still denotes AST entry.

Add op32 CALLCC with operand0, op33 WIND with operand0, op34 INPUT with index0..7,
and op35 BIND_CHARGE with operand0. CALLCC compiles as TICK, child, CALLCC; WIND
as TICK, before, body, after, WIND; INPUT as TICK, INPUT. CALLCC pops the procedure
and captures the return context after that instruction, applying the procedure to
the K. WIND pops after/body/before and follows the source rules, ultimately pushing
its body result. INPUT pushes an integer or fails INPUT. BIND_CHARGE has no stack
effect. Append RETURN exactly as before. No other new instructions, optimization,
encoded AST dispatch, host eval or source interpreter inside the IR execution path.

The IR VM must validate the complete metadata/code before effects and support
well-formed noncanonical direct IR under mode4. Existing static validation/error
types remain; the allowed opcode set becomes0..35 and version is2. Static limits
remain16384 UTF8 bytes,8192 integer tokens,4096 total instructions,8192 local-list
and8192 capture-list entries, N<=48 and F<=300. Arbitrary valid metadata is not
assumed to have canonical lexical meaning. Runtime malformed stacks/storage,
resource exhaustion and dispatch loops return typed IR_ERROR without partial IR
or source output. The following limits apply to version2 only:

|Runtime storage/guard|Limit|
|---|---:|
|Fetched IR instructions|4000000|
|Allocated values, including private cell objects|131072|
|Active operand slots|8192|
|Active call/administration records|1024|
|Active raw local slots|65536|
|Cumulative closure capture slots|8192|
|Cumulative snapshot control records|131072|
|Cumulative snapshot raw local slots|8388608|
|Cumulative snapshot operand slots|2097152|
|Cumulative snapshot wind-chain IDs|131072|
|Continuation handles, wind descriptors, active wind IDs (each)|1024|

The guard counts only fetched IR opcodes, including RETURN and JUMP. Runtime
administration and snapshot copying are not fetched instructions. Value/cell and
capture pools are cumulative, with no reclamation; restored snapshots are copied
back into active storage without allocating a new historical snapshot. The live
mutable store and immutable captured targets are shared handles, not recursively
duplicated graphs. Arbitrary noncanonical IR may hit RESOURCE or GUARD. The
source limits and canonical templates remain within these bounds: no valid
canonical source execution may be truncated by a VM safety cap. Old-mode limits
remain those of the version1 VM_API.

Q in outer mode4 counts ASCII-whitespace-delimited IR words; their integer
lexical validity is checked by the VM. The exact raw IR substring reaches the
endpoint before output normalization, including internal whitespace and invalid
Unicode separators. Accepted IR is normalized for the full output only after
validation. Source/input packet framing outside that substring is valid under
the outer runner contract.

A complete mode5 line is below262144 ASCII bytes for the entire declared domain,
including both runs and all IR/result/trace/heap/control data. No output is
summarized or hashed. The externally declared whole-stream capture/runtime
limits are in TOOLCHAIN.md.

