# Pricing expression evaluator

Extend the integer expression evaluator with exponentiation `^`. Existing syntax
is nonnegative decimal integers, `+`, `*`, and parentheses. Expressions contain no
whitespace. Power binds more tightly than multiplication, which binds more tightly
than addition. `^` is right associative: `2^3^2` means `2^(3^2)`. Addition and
multiplication keep their usual associativity. Parentheses override precedence.
Define `0^0` as 1. Return the exact decimal integer result. Preserve all expressions
using only addition, multiplication, and parentheses. Each line is independent.
Inputs are valid complete expressions of at most 200 characters, with no unary
operators, negatives, or division. Every literal, intermediate result, and final
result is in 0..1000000000; every evaluated exponent is at most 100.

Visible examples:
- `1+2*3` => `7`
- `2*3^2+1` => `19`
- `2^3^2` => `512`
