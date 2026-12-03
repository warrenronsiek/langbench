# C ownership clarification before V10 execution

This addendum makes explicit the existing requirement in LINKED_API.md that new
free operations clear pointers and counts in the passed result. Function
signatures, value semantics, numeric modes and every old C API remain unchanged.

Each new free helper recursively releases the **owned contents** of its argument
and resets its active pointers/counts to zero. It does not deallocate the storage
of the argument itself. Its argument remains valid for inspection or another
call to the same helper. Zero-initialized values and repeated calls are safe.
Borrowed inputs are never freed. Inactive tagged result members are ignored.

For example, a heap-allocated TraceBundle returned by decode_bundle or a
successful compile_bundle is released with:

```c
free_trace_bundle(bundle); /* release all owned children and clear fields */
free(bundle);             /* release this heap-allocated outer record */
```

The same rule applies to the heap-allocated LinkedObservable returned by
run_bundle. By-value TraceStop, InterpreterStop and LinkedTokens results normally
live on the caller's stack; call their matching free helper without freeing
that stack storage. If a caller itself places an outer result on the heap, its
storage likewise remains the caller's responsibility.

Recursively owned child objects include their heap-allocated record storage:
for example a TraceExit's owned Snapshot and a TerminalStop's owned Observable.
The outer-result rule does not leave those nested child wrappers allocated.
After releasing an active child, the parent's child pointer becomes NULL.
