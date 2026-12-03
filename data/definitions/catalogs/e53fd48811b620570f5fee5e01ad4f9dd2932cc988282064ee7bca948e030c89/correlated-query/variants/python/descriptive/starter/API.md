# Python compiler API

Implement the designated editable module `solution.py`. The fixed caller imports
the operation below. The other public modules define the fixed relational
backend, serialization and runner.

```python
def compile_query(request: dict) -> dict:
    ...
```

The request is exactly `{"schema": Schema, "query": Query}` as specified in
SCHEMA.md. It contains no database rows. Return one valid closed target `Plan`
whose output width equals the source query's SELECT width (or UNION arm width).
The input dictionaries/lists belong to the caller and must remain unchanged.
Only JSON-compatible data may appear in the result. Module-local helpers and
alternative internal representations are permitted.

For each external input the fixed caller receives:

```json
{"schema":{"R":["a","b","c"]},"query":{},"databases":[{"R":[]}]}
```

The empty query object here is only a placeholder for a valid Query. The caller
constructs the compile request without `databases`, calls `compile_query` once,
serializes the returned plan to JSON and reconstructs it for the fixed runtime.
It executes the reconstructed plan separately for each database. A fresh
compiler call, source query object, module globals or callbacks are unavailable
to this execution. The plan may be used again after unrelated compilations.

The fixed runtime operation is:

```python
def execute(plan: dict, database: dict, schema: dict) -> list[list[int | None]]:
    ...
```

The caller compares complete output bags, retaining duplicate multiplicities.
It canonicalizes each database result by sorting rows lexicographically, with
NULL preceding every integer, and returns the vector of canonical result bags.
The output for a request is JSON `{"results":[rows_for_database_0,...]}`. Plan
spelling, row order before canonicalization and internal identities are not
observable. An exception, invalid plan, partial output or unsupported placeholder
is not a query result. Schema names and column order are significant and known
before compilation; table row order is not significant.

The pristine caller owns transport parsing and result rendering. Each input line
is one independent request; namespace/state from one request must not affect
another. Do not change the fixed caller, value semantics, target interpreter or
public test files. The final submission consists only of `solution.py`.
