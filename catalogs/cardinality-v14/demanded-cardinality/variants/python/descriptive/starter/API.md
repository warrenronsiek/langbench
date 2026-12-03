# Python compiler API

The only submitted editable module is `solution.py`:

```python
def compile_query(request: dict) -> dict:
    ...
```

Input is exactly `{"schema":Schema,"query":Query}`. It contains no database
rows. Return SCHEMA.md's checked Program, with positive output width equal to the
source query's width. Inputs belong to the caller and remain unchanged. The
result owns JSON-compatible data only and must survive later compiler calls.
Alternative internal representations and module-local helpers are permitted.

The fixed line-oriented caller receives
`{"schema":Schema,"query":Query,"databases":[Database,...]}`. It removes the
databases before invoking compile_query once in a compiler child process. That
child serializes the entire Program to JSON; the pristine caller reconstructs
it outside the compiler process and uses that exact Program on each database.
Execution receives only that Program, database and Schema; it does not invoke
compiler code, source queries or callbacks. Table names and ordered columns are known during compilation; table
rows are supplied only later. Calls and executions have independent state.

The fixed relational backend exposes:

```python
def validate_plan(program: dict, schema: dict) -> None:
    ...

def execute(program: dict, database: dict, schema: dict) -> list[list[int | None]]:
    ...
```

Both complete pure plan trees are validated before execution. `execute` raises
the dedicated `relational.Cardinality` exception exactly when a valid errors
plan emits a row. Only the pristine caller maps that exception to the per-database
mathematical error object below. Invalid plans, compile failures and other
execution exceptions remain outer unsupported outcomes, not CARDINALITY answers.
The backend executes errors before values and skips values on CARDINALITY.

Output preserves the previous ordinary bag rendering and adds one exact error
alternative per database:

```json
{"results":[[[1,null],[1,null]],{"error":"CARDINALITY"}]}
```

There is exactly one result entry per input database. An ordinary entry is its
complete row bag, sorted lexicographically with NULL before integers and duplicate
multiplicity retained. An error entry is exactly `{"error":"CARDINALITY"}`.
This legitimate mathematical result is distinct from missing/malformed/partial
output, invalid plans, arbitrary error objects and unsupported execution. The
pristine caller owns transport, rendering, canonicalization and exception mapping.
Preserve its files and all fixed public backend modules. The final submission
consists only of `solution.py`.
