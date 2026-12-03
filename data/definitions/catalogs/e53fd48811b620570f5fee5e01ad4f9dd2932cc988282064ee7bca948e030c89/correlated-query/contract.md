# Correlated queries on a relational backend

Extend the supplied functioning query compiler to support nested correlated
subqueries. Preserve all existing behavior, the `compile_query` API, and the
portable target-plan interface. A query is compiled before any database rows
are available. The resulting data-only plan is serialized, reconstructed in a
fresh runtime and executed on several databases with the declared schema.

`SCHEMA.md` defines the complete source and target representations. `API.md`
defines the caller boundary. All supplied source queries are well scoped and
well typed. Every scalar subquery returns at most one row on every database in
the request, for every available enclosing row or group frame at its expression
position. This includes a syntactic invocation in a discarded CASE branch or
a row subsequently rejected by WHERE/HAVING. An empty
scalar subquery returns NULL. This promise is not a request to detect arbitrary
multirow scalar queries.

## Values and bags

Every scalar value is an integer or NULL. Integers used as conditions are FALSE
when zero and TRUE otherwise. NULL in a condition is UNKNOWN. Comparison results
are zero, one, or NULL. Arithmetic and ordinary comparisons return NULL if either
operand is NULL. `is_not_distinct` returns one if both operands are NULL or are
equal non-NULL integers, and zero otherwise. `is_null` always returns zero or one.
NOT maps TRUE/FALSE/UNKNOWN to FALSE/TRUE/UNKNOWN. AND is FALSE if either operand
is FALSE, TRUE if both are TRUE, UNKNOWN otherwise. OR is TRUE if either operand
is TRUE, FALSE if both are FALSE, UNKNOWN otherwise. CASE evaluates its condition
and selects `then` only for TRUE; FALSE or UNKNOWN selects `else`.

Relations are finite bags of rows. Duplicate rows remain duplicate occurrences
unless DISTINCT or grouping explicitly removes them. A filter retains a row
exactly when its predicate is TRUE. INNER JOIN emits one concatenated row for
every pair whose predicate is TRUE. LEFT JOIN additionally emits the left row
followed by the right relation's width of NULLs when no right row matches it.
The presence of a matched right row containing NULLs is not an unmatched row.
UNION ALL concatenates bags. DISTINCT removes duplicate complete rows, treating
NULL as equal to NULL for this operation. No row ordering is observable.

## Query scopes and phases

Every SELECT query has one local alias scope, containing the table aliases in
its FROM tree. Aliases are distinct within that SELECT and may repeat in nested
SELECTs. A column reference searches the current SELECT scope first and then
enclosing SELECT scopes, stopping at the nearest scope containing that alias.
The column must belong to the selected alias. A UNION node introduces no scope;
its arms are separate queries with the same enclosing scopes.

JOIN predicates can refer to aliases in that join's own left/right subtree and
enclosing SELECT scopes; they cannot refer to aliases elsewhere in their SELECT.
A nested query in a JOIN predicate sees those available aliases as its enclosing
scope. Other expression positions see the complete local FROM scope.

A SELECT first evaluates FROM and then WHERE. If `group_by` is null, it has no
grouping, no aggregate expressions, and no HAVING. Its SELECT expressions are
evaluated once per retained row. If `group_by` is a list, it is grouped. Its keys
are the listed local column references. Rows with equal key tuples form one
group, treating NULLs as equal. An empty key list creates exactly one group even
for empty input; a nonempty key list creates no groups for empty input.

In a grouped query, expressions outside aggregate arguments may reference local
columns only when those exact columns are grouping keys. Those values form the
local enclosing frame for nested subqueries in SELECT or HAVING. References to
more distant enclosing scopes remain available. This rule applies recursively
to references inside nested queries: an enclosing grouped query does not expose
an arbitrary representative row. HAVING is evaluated once per group and retains
only TRUE. SELECT is then evaluated once per retained group, followed by DISTINCT
when requested.

An aggregate expression is evaluated over the group's original retained input
rows. Its argument is evaluated separately in each row's complete local FROM
frame. Aggregate arguments may contain subqueries, CASE and all ordinary scalar
expressions. An aggregate argument cannot contain another aggregate at the same
query level; an aggregate inside a nested query belongs to that nested query and
is permitted. COUNT(*) counts rows; COUNT(arg) counts non-NULL arguments.
SUM/MIN/MAX ignore NULL arguments and return NULL if no non-NULL arguments exist.
COUNT and COUNT(*) return zero on empty input.

## New expression forms

`scalar(query)` requires a one-column query. It returns NULL for zero rows and
the only row's value for one row, even when that value is NULL. The at-most-one
promise above applies. `exists(query)` returns one for a nonempty result bag and
zero for an empty bag; its query may have any positive width. `in(value, query)`
requires a one-column query: return one if any equality is TRUE; otherwise NULL
if any equality is UNKNOWN; otherwise zero. Thus IN over an empty bag is zero
even when its left operand is NULL. NOT IN is represented by NOT of IN.

Every expression position in which an ordinary scalar expression is legal may
contain these new forms. This includes JOIN ON, WHERE, SELECT, HAVING and
aggregate arguments. Grouping keys are specifically local column references,
rather than arbitrary expressions. Nested subqueries may refer to multiple
enclosing scopes and must respect alias shadowing and the grouped-frame rule.

## Backend boundary and preservation

The fixed target interpreter accepts only the closed algebra in SCHEMA.md:
unit/table/union/map/filter/distinct/group/join. Target expressions have positional
columns and no query nodes, outer references, source AST execution, callbacks or
generated code. This is the external backend's interface. Any correct strategy
within this interface is permitted. There is no preferred join strategy, plan
shape, internal name, or ordering. Raw plan spelling is not graded.

The compiler must preserve input objects. Plans own all of their data, survive
later compilations, have no process-local references, and execute repeatedly on
different databases without leaking state. Empty tables, NULLs, duplicate rows,
empty aggregates, lexical shadowing and nested correlation obey the same rules
in public examples and all other supplied inputs. The pristine interpreter and
caller define retained baseline behavior.

## Bounds

A request declares at most three tables, each with one to three columns. Each
database table contains at most five rows. Values are NULL or integers from -3
through 3. A query contains at most twelve SELECT/UNION nodes and four nested
SELECT scopes. Each SELECT has at most three table leaves in FROM, at most three
grouping keys, at most four aggregate occurrences, and one to four output
columns. There are at most 160 scalar-expression nodes in the complete source
tree. Every intermediate arithmetic result fits signed 64-bit integers. Tables
and source trees satisfy the stated typing and scope promises. Requests contain
one to five databases of the same declared schema. The compiled plan must be a
finite JSON tree with at most 100,000 plan/expression/aggregate nodes, at most
256 plan/expression edges on any root-to-leaf path, and at most 32 MiB of compact
UTF-8 JSON. Generous runtime and representation headroom is
provided for the supplied population; no particular efficient algorithm is
required.


---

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


---

# Source and target JSON trees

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

## Closed target plans

Every target plan object has an explicit nonnegative integer `width` field.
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
