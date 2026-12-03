# Integer protocol

The fixed driver reads one complete problem from each nonempty input line and
writes one complete result line. Tokens are base-ten integers separated by ASCII
spaces or tabs. Lines use LF or CRLF; the last input line may omit its newline.
All integers are nonnegative and have at most eight decimal digits. Leading zeros
are permitted. There is no other text. Input lines are at most 16,384 bytes before
their line ending. Output uses space-separated integers and one trailing LF.
The benchmark supplies only valid problems within CONTRACT.md's bounds.

Lists below are concatenations of tokens. A `term` is recursively encoded.

## Problem

`1 T type1 ... type(T-1) C constant_types M meta_declarations E equations`

The first token is protocol version 1. `1 <= T <= 16`. Type zero is `o` and has
no record. Type `i`, for `1 <= i < T`, is a pair `domain codomain`, both less
than `i`, denoting that arrow type. No pair is repeated; thus type identities are
unique for their structural types. All type orders are at most two.
The table contains the computed type of every input term and subterm, including
each lambda's complete result arrow type and every type's component types.

`0 <= C <= 8`; `constant_types` is exactly `C` type indices, declaring constants
numbered `0,...,C-1`.

`0 <= M <= 8`; each meta declaration is `K p0 ... p(K-1)`, where `0 <= K <= 6`
and each `pj` is a type index. These are original unknowns numbered `0,...,M-1`.
Parameter type order is oldest first and may contain repetitions.

`0 <= E <= 8`; each equation is
`K context_type0 ... context_type(K-1) left_term right_term`, where `0 <= K <= 6`
and the context is oldest first. Its two terms have the same type.

## Terms

* `0 A body`: a lambda with parameter type index `A` and term `body`.
* `1 I N arg0 ... arg(N-1)`: bound-variable head index `I` with `N` term arguments.
* `2 C N arg0 ... arg(N-1)`: constant head identity `C` with `N` term arguments.
* `3 M K i0 ... i(K-1)`: unknown identity `M` with `K` variable indices. `K`
  matches the declaration's arity. These are integers, not recursive term nodes.

The node count includes each lambda, rigid-head occurrence, and unknown
occurrence, and all recursively encoded term arguments. Parameter indices and
types do not add term nodes. A bound index is relative to the whole current
context, including lambdas surrounding that occurrence.

## Result

Failure is exactly `0`.

Success is `1 R residual_declarations M image0 ... image(M-1)`.

`0 <= R <= M`. Each residual declaration has the same `K type0 ... type(K-1)`
shape as an input unknown declaration. Each arity is at most the maximum original
arity, or zero if `M=0`. The repeated `M` must equal the input count. Image `j`
is a term of type `o` in original unknown `j`'s parameter context.

In result terms, the unknown constructor's identity refers only to residuals
`0,...,R-1`. This is a separate namespace from the input original unknowns. There
are no assignments for residuals and no original-unknown occurrences in images.
All output terms follow the same typing and normal-form rules. All residuals
occur in the images. The combined image-node count is at most 4,096.

Correct principal results can differ in bytes. Residual declaration order,
identity, and parameter order can vary when corresponding occurrences vary
consistently. Any principal result satisfying CONTRACT.md is accepted.
