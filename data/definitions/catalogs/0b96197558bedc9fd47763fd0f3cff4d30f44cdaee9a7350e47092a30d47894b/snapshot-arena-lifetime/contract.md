# Repair saved computations after later captures

Repair the supplied complete interpreter/compiler/VM module. Its behavior must
satisfy the existing public language, compiler and control contracts for every
bounded input. Preserve the current public interfaces and canonical output.
The module may contain multiple issues; the reported example is not exhaustive.

## Reported behavior

An earlier saved computation must remain usable after resumption and another capture. Some such sequences currently change the arithmetic result.

The reproducible public example `public-reported-symptom-compiled` must have this complete runtime
observation after its full canonical IR: `OK I 20 F 223 T 1 I 20 H 0 K 3 W 0 A 0`. The complete input and
expected output are in public-tests.json. Neighboring examples also remain valid.

## Complete required behavior

Read API.md, COMPILER_ABI.md, VM_API.md and CONTROL_API.md together. These supplied
documents define the entire finite input domain, value/type/error rules, evaluation
order, fuel events, shared mutable stores, captured control, reentrant callbacks,
dynamic extent identities, canonical version1/version2 code and direct-IR safety.
They are the behavior to preserve and repair; no new language feature is requested.
The entire contract applies beyond the reported example.

Outer mode0 evaluates the original source language. Mode1 retains its exact
version1 compiler/VM output. Mode2 directly evaluates the extended language;
mode3 compiles it then runs the returned version2 IR with separate late inputs.
Mode4 executes supplied version2 IR without a source AST. Mode5 compiles once and
executes that same IR twice with separate inputs and completely fresh run state.
Preserve exact complete IR, result/error, remaining fuel, emissions, visible heap
and control metadata in the formats specified by those documents. Each line is
independent. Do not summarize, truncate, hash or special-case outputs, or replace
the IR execution path with source interpretation.

TOOLCHAIN.md specifies exact builds, Docker tools and limits. Only the designated
module is collected; the transport runner and documentation are fixed. Use only
the standard library. Save the repaired module and check it using the public
examples or inputs you construct. Public examples demonstrate required behavior
but do not exhaust the contract.
