# Legacy lexical interpreter API

The entire module exposes `solve(line)` through the fixed language-specific runner.
One valid input line produces exactly one output line. Calls have independent state.
This is a small interpreter, with no compiler, host execution, external I/O, or
implicit standard library. All application programs are data interpreted by it.

Input is space-separated decimal integers: `N F`, then N records of five integers
`opcode payload child-a child-b child-c`. N is 1..48; F is 0..300. Root is N-1.
Node IDs are zero-based record positions. Every child precedes its parent. Unused
child fields are -1. Every nonroot node has exactly one parent: one tree, no shared
AST nodes, no cycles or unreachable records. Only the following shapes are valid.
Zero payload is required except where the table specifies another domain.

| opcode | expression | payload | children |
|---|---|---|---|
|0|integer|-1000..1000|none|
|1|boolean|0 false, 1 true|none|
|2|unit|0|none|
|3|variable|name 0..7|none|
|4|lambda|parameter name 0..7|body|
|5|application|0|function, argument|
|6|lexical let|name 0..7|initializer, body|
|7|binding assignment|name 0..7|new value|
|8|two-function recursive group|a+8*b, distinct names a,b in 0..7|first lambda, second lambda, body|
|9|pair|0|first, second|
|10|first projection|0|pair|
|11|second projection|0|pair|
|12|allocate reference|0|initial value|
|13|read reference|0|reference|
|14|write reference|0|reference, new value|
|15|conditional|0|condition, consequent, alternative|
|16|sequence|0|first, second|
|17|EMIT|0|value|
|18|add|0|left, right|
|19|subtract|0|left, right|
|20|multiply|0|left, right|
|21|integer less-than|0|left, right|
|22|integer equality|0|left, right|
|23|boolean negation|0|value|

Recursive RHS nodes must both be direct lambdas. All other syntactically valid
expressions are permitted, including unbound variables, type errors, diverging
applications, and assignments changing a binding's value type. Invalid encodings
are outside the API domain; there is no malformed-input recovery obligation.

Evaluation is lexical and eager, strictly left-to-right. Both operands of every
binary operation, including application/write/arithmetic, are evaluated before
checking operand types. Earlier failures stop evaluation immediately. `let`
evaluates its initializer in the old environment, then introduces a new mutable
binding for its body. Assignment searches the nearest lexical binding, evaluates
its RHS first, then replaces that binding's value and returns unit. Lambdas capture
the existing mutable bindings, not copies of their values. Each call introduces
a fresh parameter binding in the captured environment, so escaping closures and
independent factory calls work. Function arguments are evaluated in the caller.
The recursive group creates both fresh bindings before evaluating first lambda,
then second lambda, then body in that shared environment. Either function can call
or assign either group binding. Parameters can shadow group or outer names.

Conditional checks for a boolean and evaluates exactly the chosen branch. Sequence
returns its second value. EMIT appends its operand's value to the visible trace and
returns that same value. Pairs are immutable and projections return a component.
Reference allocation uses the next identity 0..31, with no deallocation or reuse;
read returns its stored value; write replaces it and returns unit. A 33rd allocation
fails after its initializer's effects. Reference IDs remain stable through aliasing
and closure calls. Binding allocation IDs are private and never rendered.
Arithmetic requires two integers and clamps each result to [-1000,1000]. Less-than
and equality require integers and return booleans. No implicit coercions exist;
equality of booleans, pairs, references and closures is unsupported. Negation
requires a boolean. A fully expanded pair value may contain at most 63 constructor
nodes, counting each repeated occurrence (each scalar, closure or reference counts
as one; a pair counts as one plus both sizes). Pair construction that would exceed
63 fails after evaluating both components. This bounds complete output, including
programs that duplicate a previously constructed pair. Reference contents and
closure environments do not contribute to a value's size.

Fuel is language semantics: each attempted expression entry consumes one unit
before any expression effects. Entering an expression with zero fuel fails without
consuming anything further. Each recursive RHS lambda is entered and charged like
any other lambda. Returning from an expression, creating bindings, checking types,
and rendering output consume no fuel. Fuel exhaustion is deterministic, including
for nonterminating recursion. At most 300 expression entries occur per call.

Output is whitespace-separated canonical text. A successful computation begins
`OK <value>`; a failure begins `ERROR <reason>`. Both continue with `F <remaining>
T <emission-count> <each emitted value in order> H <allocated-reference-count>
<id> <current value> ...`, listing every heap cell in ascending ID order, including
unreachable cells. No value or heap content is summarized or hashed. Errors preserve
all prior emissions and heap effects, but omit a final result. Reasons are `FUEL`,
`UNBOUND`, `TYPE`, `HEAP`, or `VALUE` with the semantics above. Only the first error
is reported. Result/trace/heap values use this self-delimiting prefix encoding:
`I <integer>`, `B <0-or-1>`, `U`, `C <source-lambda-node-id>`, `R <reference-id>`,
or `P <first-value> <second-value>`. Closure environments are opaque; the source
lambda ID identifies the source expression, and is independent of internal value
or binding allocation. Reference values display their ID, and their contents are
listed separately in the heap. EMIT stores the value at emission time: immutable
pairs/scalars keep their contents, while an emitted R continues to denote that
stable identity; the final heap displays the final contents. The canonical output
is below 100 KiB for the stated bounds. Native code has no runtime authoring
machinery dependency, and all generated program execution is networkless Docker.
