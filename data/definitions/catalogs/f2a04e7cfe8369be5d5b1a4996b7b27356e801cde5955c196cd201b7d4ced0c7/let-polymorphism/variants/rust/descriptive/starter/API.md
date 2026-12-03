# Existing type-checker API

`solve(line)` checks one closed expression. Input is N, then N postorder records
`kind value left right extra`. N=1..48, with at most6 variable-occurrence (kind3) nodes. Every non-root node is used exactly once
as a child; each child precedes its parent. Unused child slots are -1; unused
values are0. Variable names are integers0..7 and lexical shadowing is allowed.
All expressions are syntactically complete trees; free variables are semantic
errors. There are at most3 nodes of kinds14 and15 combined.

Existing node kinds:0 integer,1 Boolean,2 unit,3 variable(value=name),4 lambda
(value=parameter,left=body),5 application(left=function,right=argument),6 pair,
7 first projection,8 second projection,9 conditional(left=condition,right=then,
extra=else),10 allocate mutable reference(left=initial),11 dereference(left),
12 assignment(left=reference,right=new value),13 monomorphic let(value=name,
left=bound expression,right=body),16 integer addition,17 integer equality,
18 empty list,19 cons(left=head,right=tail),20 list head. Other unused slots
are -1 or0 as above. References and lists have ordinary invariant element types.
Assignment returns unit; equality accepts integers only. All branches are checked.
Lambda and kind13 bindings are monomorphic. Infinite/recursive types are errors.

Types are variables(code0), integer1,Boolean2,unit3,function4,pair5,reference6,
list7. A failure outputs `E`. Success outputs a COMPLETE alpha-canonical type DAG:
`T K ROOT`, followed by K records `kind left right`. Visit the full type in left-first
postorder and intern structurally identical records; IDs are their first record
indices0..K-1. Primitive records have both fields -1. A variable record is
`0 alpha_index -1`; alpha indices start at0 on first occurrence during this traversal.
Binary kinds4/5 have both child IDs; unary kinds6/7 have left child and right=-1.
No type is truncated. Identity is `T 2 1 0 0 -1 4 0 0`. The records and explicit
backreferences retain every constructor and variable-sharing relationship.
