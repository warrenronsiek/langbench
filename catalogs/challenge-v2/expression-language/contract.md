# Lazy integer rule expression language

Extend an arithmetic rule evaluator with comparisons, Boolean operators and lazy
evaluation. Each input line starts with three signed integer variable values
`x y z`, followed by an expression whose *every token is whitespace separated*.
The expression grammar admits unsigned decimal literals, variables x/y/z,
parentheses, prefix unary `+ - !`, and binary `+ - * / % < <= > >= == != && ||`.
Whitespace separates tokens, so `x+1` is an unknown token, not three tokens.

Precedence from tightest to loosest: unary operators (right associative),
`* / %`, `+ -`, `< <= > >=`, `== !=`, `&&`, `||`. All binary levels are left
associative, including chained comparisons. A comparison or Boolean result is
exactly 0 or 1; any nonzero integer is true. Unary ! returns 1 iff its operand is
zero. Division truncates toward zero; remainder is `a - trunc(a/b)*b` and keeps
the dividend's sign. Parentheses override precedence.

Parse the *entire* expression before evaluating it. Return `PARSE` on unknown
tokens, missing operands/operators, empty groups, or unmatched parentheses;
parse errors take priority even in unevaluated branches. Otherwise evaluate
left to right within each operator: `a && b` evaluates b only when a is nonzero;
`a || b` evaluates b only when a is zero. No division/remainder error may arise
from a skipped branch. Evaluated division/remainder by zero returns `DIV0`.
Otherwise return the exact signed integer result. Variables are read-only.

Bounds: 3 variable values -100..100, 1..200 expression tokens, literals 0..1000,
nesting <=40. Header values are always valid; expressions may be malformed.
Every intermediate value in any evaluated, well-formed expression is within
-1000000..1000000. Each line is independent. Preserve arithmetic-only behavior,
including unary +/-, variables, parse errors, and truncating division/remainder.

Visible examples:
- `2 -3 0 x > y && ! z` => `1`
- `0 1 2 x && ( 4 / 0 )` => `0`
- `0 1 2 1 || ( 4 + )` => `PARSE`
