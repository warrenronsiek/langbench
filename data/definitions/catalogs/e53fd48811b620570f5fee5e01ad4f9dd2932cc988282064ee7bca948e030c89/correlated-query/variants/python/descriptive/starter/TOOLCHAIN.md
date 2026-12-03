Python 3 from the fixed LangBench Docker runtime; standard library only.

Build: `python3 -m py_compile solution.py relational.py values.py runner.py`

Run: `python3 runner.py`

Edit only `solution.py` and preserve `compile_query(request)`. The fixed caller
executes the compiler in a fresh Python worker with schema/query only, serializes
its plan, and executes the reconstructed plan on databases in the fixed runtime.

A failed compilation, invalid plan, or execution failure produces a per-input
`{"error":"compile"}`, `{"error":"plan"}`, or `{"error":"execute"}` marker.
These markers are not query results. The caller continues to the next input.
