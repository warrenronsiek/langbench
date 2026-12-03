# Python toolchain and fixed caller

Run `python3 runner.py`. Each nonblank input line contains one request; each output
line contains its complete result object. Only `solution.py` is editable and
submitted. Preserve the fixed runner, relational/value modules and public docs.

The caller invokes a fresh compiler child once with schema/query only, serializes
its checked Program, and executes it on every provided database in the pristine
parent backend. Database rows never enter the compiler request. Compiler debug
stdout is redirected to stderr. Public files are restored from pristine bytes.

An ordinary result entry is its sorted bag, retaining NULLs and duplicates.
Exactly `{"error":"CARDINALITY"}` is the legitimate alternative entry for a
faulting database, and later databases still execute. Compilation failures,
invalid Programs and other execution failures emit outer nonresult objects
`{"error":"compile"}`, `{"error":"plan"}` or `{"error":"execute"}` for that
input line; later input lines continue. These markers are not CARDINALITY answers.
