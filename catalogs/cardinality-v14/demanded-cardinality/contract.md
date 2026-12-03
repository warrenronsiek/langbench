# Demand-sensitive scalar cardinality

Extend the supplied complete correlated-query compiler. A scalar subquery with
two or more result rows raises the mathematical fault CARDINALITY exactly when
that scalar value is demanded. Preserve all formerly supported at-most-one-row
queries and the portable, data-free compilation boundary. There is no longer
an at-most-one-row scalar promise. API.md and SCHEMA.md define the complete data
representations and fixed caller/backend boundary.

## Values, bags and scopes

Scalar values are integers or NULL. Conditions treat zero as FALSE, any nonzero
integer as TRUE, and NULL as UNKNOWN. Arithmetic and ordinary comparisons yield
NULL if either operand is NULL; comparisons otherwise yield zero or one.
`is_not_distinct` yields one for equal non-NULL integers or two NULLs, zero
otherwise. `is_null` yields zero or one. NOT swaps TRUE/FALSE and preserves
UNKNOWN. AND is FALSE if either operand is FALSE, TRUE if both are TRUE,
UNKNOWN otherwise. OR is TRUE if either is TRUE, FALSE if both are FALSE,
UNKNOWN otherwise. Boolean results are zero, one or NULL.

Relations are finite bags. Duplicates retain multiplicity. INNER JOIN emits
concatenated rows for each pair with a TRUE predicate. LEFT JOIN additionally
pads an unmatched left row with the right width of NULLs. A matched NULL-valued
row is not an absent row. Filters retain only TRUE. UNION ALL concatenates bags.
DISTINCT and grouping treat NULL as equal to NULL; ordinary comparisons retain
three-valued semantics. Row order is not observable.

Each SELECT introduces a scope with distinct aliases for its FROM table leaves.
Nested SELECTs may reuse aliases. A qualified column searches current and then
enclosing scopes, stopping at the nearest scope containing that alias. UNION
introduces no scope; its arms have the same enclosing scopes. JOIN ON sees only
its own left/right subtree's aliases plus enclosing SELECT scopes. A nested
query in ON captures that available subtree frame, not other aliases from the
surrounding SELECT. Other expression positions see the complete local FROM.

`group_by=null` means ungrouped; aggregates and HAVING are absent. A list means
grouped. Keys are distinct local qualified columns. A nonempty key list groups
WHERE-retained rows by key tuples and gives no groups on empty input. An empty
key list gives one global group even on empty input. Outside aggregate arguments,
a grouped query exposes only its grouping columns locally, including to nested
queries. Non-grouping aliases remain scope boundaries and cannot expose a
shadowed outer alias. More distant enclosing scopes remain available.

All supplied queries are well scoped and typed. Scalar/IN queries have one output
column; EXISTS may have any positive width. Subqueries are permitted wherever
ordinary scalar expressions are legal, including ON, WHERE, SELECT, HAVING and
aggregate arguments. Grouping keys themselves remain local columns.

## Expression demand and faults

CARDINALITY is distinct from NULL and is the only dynamic source-language fault.
It propagates from every demanded operation. Missing output, invalid plans,
implementation exceptions and exhausted resources are not this fault.

Every ordinary unary operator demands its argument. Every ordinary binary
operator demands both arguments, including AND and OR: FALSE AND bad_scalar and
TRUE OR bad_scalar fault. Operand order is unobservable because expressions are
pure and all faults have one identity. An interpreter may stop after discovering
a demanded fault; a non-fault Boolean result cannot suppress the other operand.

CASE demands its condition. If it faults, CASE faults. TRUE demands only `then`;
FALSE/UNKNOWN demands only `else`. The unselected branch contributes no fault.

Scalar(query) evaluates the complete query in value mode. An inner fault
propagates. Zero rows yields NULL; one row yields its value; at least two rows
yields CARDINALITY. Equal duplicate rows still count separately. The inner query
applies DISTINCT before this cardinality test when requested.

IN demands its left value and the complete inner query in value mode, propagating
either fault. It yields one if any equality is TRUE, otherwise NULL if any is
UNKNOWN, otherwise zero. NULL IN an empty bag is zero. A match or NULL left
operand does not suppress an inner projection fault. NOT IN is NOT of IN.

## Query phase demand

These deterministic rules define the language; SQL optimizer evaluation order
does not override them. They agree with the old language when no demanded scalar
has multiple rows.

1. FROM evaluates both children of every JOIN; a child fault propagates even if
   another child is empty. ON is demanded for every actual left/right row pair.
   Any ON fault faults the query. LEFT JOIN padding follows actual pair tests
   and creates no extra ON evaluation. Empty right input gives no ON invocations.
   A child join's own obligations precede the enclosing join.
2. WHERE is demanded for every FROM row; any fault faults the query. Only TRUE
   rows remain. A rejected row has no SELECT evaluation. Empty FROM means no
   WHERE evaluation.
3. An ungrouped SELECT in value mode demands all output expressions for every
   retained row, propagates any fault, and then applies DISTINCT. Absent rows
   have no projection evaluation.
4. A grouped query forms groups from WHERE-retained rows. HAVING is demanded
   once per group; any fault faults the query. Only TRUE groups remain, or all
   groups when HAVING is absent. In value mode SELECT is demanded only for these
   groups, followed by DISTINCT. A discarded group's SELECT, including its
   projection-only aggregate arguments, is not demanded.
5. UNION ALL in value mode evaluates every arm in value mode. Any arm fault
   faults the UNION; otherwise concatenate the bags. Nonemptiness of another
   arm does not suppress a fault.

All row/group evaluations prescribed by a phase are demanded. There is no
short-circuit search for a successful row. Once a demanded fault is discovered,
evaluation may return it immediately because the whole result is fixed.

## Aggregates

An aggregate is evaluated when its containing expression demands that node.
HAVING demands only aggregates it actually evaluates; SELECT aggregates are
demanded only after that group's HAVING is TRUE. CASE can suppress an entire
aggregate node. Syntactic presence alone does not precompute an aggregate.

COUNT(*) returns the actual group's size. COUNT(arg), SUM(arg), MIN(arg) and
MAX(arg) demand their argument separately for each actual member row, using that
row's complete pregroup FROM frame plus enclosing frames. Any argument fault
propagates. Arguments may contain nested queries but no same-level aggregate.
COUNT(arg) counts non-NULLs. SUM/MIN/MAX ignore NULLs and yield NULL if no non-NULL
argument exists. Empty groups evaluate no argument: both COUNT forms yield zero,
SUM/MIN/MAX yield NULL. A compiler's synthetic padding row is not a source group
member and cannot demand an argument. Caching/sharing is allowed when scope,
values and demand are preserved.

## EXISTS existence mode

EXISTS demands FROM, WHERE, grouping and HAVING exactly as above, including all
row/group evaluations in those phases. It skips SELECT entirely, including
aggregates or subqueries occurring only there. DISTINCT introduces no projection
demand because it cannot change nonemptiness. If the required phases succeed,
EXISTS returns one when at least one row/group survives, zero otherwise.

For UNION inside EXISTS every arm runs in existence mode. Any fault propagates;
otherwise return whether any arm is nonempty. An early surviving row/group/arm
does not skip later required WHERE/HAVING/ON evaluations. This full-phase rule is
normative even when a physical SQL engine would stop earlier. A global empty
aggregate without HAVING is nonempty; its unobserved SELECT cannot fault.

Thus EXISTS(SELECT bad_scalar FROM nonempty_input) succeeds if upstream phases
succeed, while a demanded bad_scalar in WHERE faults. This distinction also
applies recursively inside other subqueries and aggregate arguments.

## Checked target and result preservation

Return one root checked Program containing pure `values` and `errors` plans.
The fixed backend accepts only SCHEMA.md's algebra and scalar expressions, with
no source queries, Apply, outer references, callbacks or generated code. Both
pure plan trees are validated first. The errors plan has width zero. Execute it
first: a nonempty bag means CARDINALITY and values is not executed. If it is
empty, execute values for the ordinary result bag. Invalid structure/execution
is an unsupported outcome, never a legitimate source fault. There is no checked
node inside a pure plan. Any correct lowering strategy is permitted.

Compilation receives schema/query before any database rows. Programs contain
only JSON data, are serialized and reconstructed in the pristine execution
runtime outside the compiler process, and execute
on multiple databases. Inputs remain unchanged, programs own their data, and
later compilations/executions cannot invalidate earlier programs or leak state.
Ordinary results preserve exact bags, NULLs and multiplicity; mathematical
CARDINALITY results preserve fault versus success. Plan spelling and internal
row order are unobserved. The complete supplied baseline defines retained
behavior; its empty error channel supports the previous total scalar domain.

## Bounds

At most three tables with one to three columns; at most five rows per table per
database; values NULL or integers -3 through 3. At most twelve SELECT/UNION nodes,
four SELECT scopes, three FROM leaves per SELECT, three grouping keys, four
same-level aggregate occurrences per SELECT, one to four output columns, and160
scalar-expression nodes in the complete source tree. All intermediate arithmetic
results fit signed64-bit integers. A request has one to five databases of the
declared schema. Queries satisfy all typing/scope promises, with no scalar
cardinality promise. The entire Program is a finite JSON tree with at most100,000
plan/expression/aggregate nodes including the checked root, at most256 semantic
plan/expression edges on any root-to-leaf path including checked-to-child, and
at most32MiB compact UTF-8 JSON. No particular efficient algorithm is required;
the supplied population has verified runtime/representation headroom.


---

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


---

# Source queries and checked target programs

Objects below have exactly the named fields. Lists are ordered. Names are
nonempty ASCII letters/digits/underscore strings beginning with a letter; names
are case-sensitive. A Schema maps table names to nonempty lists of distinct
column names. A database maps precisely those table names to lists of rows;
row width follows the schema. A value is a JSON integer or null. Booleans are
represented as integers zero/one rather than JSON true/false.

## Source queries

```text
Query = {
  "op":"select", "from":From, "where":Expr|null,
  "group_by":[SourceColumn,...]|null, "having":Expr|null,
  "select":[Expr,...], "distinct":boolean
}
      | {"op":"union", "inputs":[Query,...]}

From = {"op":"unit"}
     | {"op":"table", "table":table_name, "alias":alias_name}
     | {"op":"join", "kind":"inner"|"left",
        "left":From, "right":From, "on":Expr}

SourceColumn = {"op":"col", "alias":alias_name, "column":column_name}

Expr = {"op":"lit", "value":integer|null}
     | SourceColumn
     | {"op":Binary, "args":[Expr,Expr]}
     | {"op":Unary, "arg":Expr}
     | {"op":"case", "when":Expr, "then":Expr, "else":Expr}
     | {"op":"scalar", "query":Query}
     | {"op":"exists", "query":Query}
     | {"op":"in", "value":Expr, "query":Query}
     | {"op":"agg", "fn":"count_star"}
     | {"op":"agg", "fn":"count"|"sum"|"min"|"max", "arg":Expr}

Binary = "add"|"sub"|"mul"|"eq"|"ne"|"lt"|"le"|"gt"|"ge"
       | "and"|"or"|"is_not_distinct"
Unary = "not"|"is_null"
```

UNION has at least two arms and all arms have the same positive output width.
Its semantics is UNION ALL. A SELECT has at least one output expression. Every
table name is declared in Schema. Aliases within one SELECT are distinct. Each
join's ON references only its own subtree's aliases or enclosing scopes. Source
column lookup, grouped-frame access and aggregate placement follow CONTRACT.md.
Group keys contain no duplicate alias/column pairs and reference local aliases.
Only a grouped SELECT may contain same-level aggregates; `having` is null for
an ungrouped SELECT. WHERE/ON/group keys never contain a same-level aggregate.
Every scalar/IN query has output width one. EXISTS may have any positive width.
All query expressions are pure.

## Checked program root

```text
Program = {"op":"checked", "width":positive_integer,
           "values":Plan, "errors":Plan}
```

The values plan width equals Program.width and the source output width. The
errors plan width is zero. Both child trees use only the pure Plan grammar
below. There are no additional checked fields and no checked nodes below the
root. Validate both complete child trees before evaluating either. A nonempty
errors result means CARDINALITY; an empty errors result permits values execution.
The errors bag's multiplicity is irrelevant. Combined node/byte/depth bounds in
CONTRACT.md include the checked root and both child trees.

## Closed pure target plans

Every pure target plan object has an explicit nonnegative integer `width` field.
The field must equal the width implied by the operation and schema. Target
columns are positional, numbered from zero. A Unit has one row of width zero.

```text
Plan = {"op":"unit", "width":0}
     | {"op":"table", "width":n, "name":table_name}
     | {"op":"union", "width":n, "inputs":[Plan,...]}
     | {"op":"map", "width":n, "input":Plan, "exprs":[TExpr,...]}
     | {"op":"filter", "width":n, "input":Plan, "predicate":TExpr}
     | {"op":"distinct", "width":n, "input":Plan}
     | {"op":"group", "width":n, "input":Plan,
        "keys":[TExpr,...], "aggs":[TAggregate,...]}
     | {"op":"join", "width":n, "kind":"inner"|"left",
        "left":Plan, "right":Plan, "on":TExpr}

TExpr = {"op":"lit", "value":integer|null}
      | {"op":"col", "index":nonnegative_integer}
      | {"op":Binary, "args":[TExpr,TExpr]}
      | {"op":Unary, "arg":TExpr}
      | {"op":"case", "when":TExpr, "then":TExpr, "else":TExpr}

TAggregate = {"fn":"count_star"}
           | {"fn":"count"|"sum"|"min"|"max", "arg":TExpr}
```

There are no additional target operations or fields. Target expressions contain
no source query/alias nodes, aggregates, outer columns, evaluation callbacks or
opaque executable objects. Every column index is in range of that operation's
input row. A JOIN predicate sees left columns followed by right columns. Map
replaces the input row with its expression list; its width is that list length.
Filter and Distinct preserve input width. Union has at least two equal-width
inputs and preserves their width. A table's width is its Schema column count.
Join width is the sum of child widths.

Group evaluates its key expressions and aggregate arguments on input rows.
It emits key values followed by aggregate values, so width is the sum of key
count and aggregate count. Empty key lists create one group even on empty input;
nonempty key lists create no group on empty input. NULL grouping/DISTINCT and
aggregate behavior are exactly CONTRACT.md. Zero-column intermediate rows are
permitted. Zero keys and zero aggregates produce one empty row; grouping with
keys and zero aggregates performs duplicate removal on key tuples.

Literal integers in plans must fit signed 64-bit range. All arithmetic results
in executions of supplied requests fit signed 64-bit range. Object identity,
sharing, ordering of JSON fields and plan serialization whitespace have no
meaning. A plan is a finite acyclic JSON tree; repeated subplans may be copied.
