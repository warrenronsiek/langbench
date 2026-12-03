# Sound polymorphic bindings in the existing ML checker

The public source and API.md define the existing monomorphic type checker.
Preserve its behavior for every legacy expression. Implement two binding forms:

* Kind14, POLY: same fields as kind13. Infer the bound expression first. Generalize
  exactly its free type variables that are not free in the substituted surrounding
  environment, but ONLY when that bound expression is nonexpansive. A nonexpansive
  expression is a literal, variable, lambda, empty list, or a pair/cons whose two
  children are nonexpansive. Every other expression, including application,
  conditional, allocation, projection and dereference, is expansive. An expansive
  binding is monomorphic, including type variables reachable through its result.
  Each use of a generalized binding gets fresh instances of its quantified variables;
  variables free in the environment remain shared.
* Kind15, REC2: value=a+8*b encodes two DISTINCT binder names a,b in0..7; left and
  right are their RHS expressions and extra is the body. Each RHS is syntactically
  a lambda. Both names are in scope in both RHSs, with fresh monomorphic placeholder
  types. Unify each inferred RHS with its placeholder; do not permit polymorphic
  recursion. After solving both, generalize each binding against the substituted
  outer environment, then infer the body with separate fresh instances on use.
  The group shadows outer occurrences of BOTH names in its RHSs and body.

Keep kind13 monomorphic. Perform sound unification with an occurs check, apply
substitution to the environment before generalization, preserve lexical scope,
and enforce the value restriction so mutable references cannot become polymorphic.
Accept exactly the well-typed terms under these rules. Return the existing complete canonical
type DAG; error location or incidental allocation numbers are not output.
No evaluation of expressions is requested. The new forms obey the same public
input bounds. The entire resulting type is inferred and reported losslessly.

Visible examples:
- `10 3 1 -1 -1 -1 4 1 0 -1 -1 3 0 -1 -1 -1 0 0 -1 -1 -1 5 0 2 3 -1 3 0 -1 -1 -1 1 0 -1 -1 -1 5 0 5 6 -1 6 0 4 7 -1 14 0 1 8 -1` => `T 3 2 1 -1 -1 2 -1 -1 5 0 1`
- `13 3 1 -1 -1 -1 4 1 0 -1 -1 10 0 1 -1 -1 3 0 -1 -1 -1 0 0 -1 -1 -1 4 3 4 -1 -1 12 0 3 5 -1 3 0 -1 -1 -1 11 0 7 -1 -1 1 0 -1 -1 -1 5 0 8 9 -1 13 2 6 10 -1 14 0 2 11 -1` => `E`
- `14 3 2 -1 -1 -1 4 2 0 -1 -1 3 0 -1 -1 -1 3 3 -1 -1 -1 5 0 2 3 -1 4 3 4 -1 -1 3 1 -1 -1 -1 1 0 -1 -1 -1 5 0 6 7 -1 3 0 -1 -1 -1 0 0 -1 -1 -1 5 0 9 10 -1 6 0 8 11 -1 15 8 1 5 12` => `T 3 2 2 -1 -1 1 -1 -1 5 0 1`
