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
