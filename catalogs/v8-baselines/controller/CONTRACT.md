# Finite graph and Boolean toolkit

This is a complete legacy toolkit. It provides reachability, strongly connected
components, checking one supplied full-state action policy, and propositional SAT.
All source is standard-library-only. `solution.py`, `solution.mjs`, `solution.rs`
and `solution.h` expose the same operations; `runner.py`, `runner.mjs`, `runner.rs`
and `runner.c` are fixed stdin transports.

## Domain and callable API

A graph is an ordered sequence of `n` successor bitmasks, `0 <= n <= 16`.
Bit `i` means state `i`. Masks contain no bits outside `0..n-1`. Empty successor
sets, empty initial sets, and zero-state graphs are allowed.

- Python: `reachable(rows, initial) -> int`; `strong_components(rows) -> list[list[int]]`;
  `check_policy(actions, policy, initial, unsafe) -> PolicyResult`;
  `solve_cnf(n, clauses, assumptions) -> list[int] | None`.
- JavaScript: named exports `reachable(rows, initial)`, `strongComponents(rows)`,
  `checkPolicy(actions, policy, initial, unsafe)`, `solveCnf(n, clauses, assumptions)`.
  Return shapes match Python, using `null` for UNSAT.
- Rust: `pub fn reachable(rows: &[u32], initial: u32) -> u32`;
  `pub fn strong_components(rows: &[u32]) -> Vec<Vec<usize>>`;
  `pub fn check_policy(actions: &[[u32; 2]], policy: &[usize], initial: u32, unsafe_states: u32) -> PolicyResult`;
  `pub fn solve_cnf(n: usize, clauses: &[Vec<i32>], assumptions: &[i32]) -> Option<Vec<u8>>`.
- C: `uint32_t reachable(const uint32_t rows[16], int n, uint32_t initial)`;
  `Components strong_components(const uint32_t rows[16], int n)`;
  `PolicyResult check_policy(const uint32_t actions[16][2], const int policy[16], int n, uint32_t initial, uint32_t unsafe_states)`;
  `SatResult solve_cnf(int n, const Clause clauses[96], int clause_count, const int assumptions[20], int assumption_count)`.
  `Clause` has `int length; int literals[20]`; clauses may have up to 20 literals.
  `Components` has `int count; int lengths[16]; int states[16][16]`.
  `SatResult` has `int satisfiable; int values[20]`.

Callable operations require domain-valid arguments. They are deterministic and
total on this finite domain. They do not mutate caller-owned inputs. Returned
arrays/lists are caller-owned. Rust and C use only bounded integer arithmetic.
`PolicyResult` has fields `safe`, `reached`, and `path` in Python/JavaScript/Rust;
`safe` is Boolean, `reached` a bitmask, `path` a state sequence. In C `safe` is
0/1 and the remaining fields are `uint32_t reached; int path_length; int path[16]`.

Reachability includes every initial state and all finite successor paths. SCCs
partition every graph state, including isolated states. States within each SCC
are ascending; SCCs are sorted lexicographically by their state lists.

For policy checking, `actions[s][a]` is the successor mask of action `a` in state
`s`, and `policy[s]` is 0 or 1. Zero means the action is disabled. An enabled action
has a nonempty successor set. The environment may choose any successor of the
supplied action. The result is safe iff no reachable state is unsafe and the
chosen action is enabled in every reachable state. `reached` is the complete
reachable closure under the chosen actions, including successors of unsafe
states. If unsafe, `path` is a shortest initial-to-losing-state path; ties use
lexicographically smallest state sequence. A losing state is unsafe or has a
disabled chosen action. A zero-length path means safe (also for empty initials).
No action policy is selected by this operation.

CNF has `0 <= n <= 20` variables, at most 96 clauses, at most 20 literals per
clause, at most 256 total clause literals, and at most 20 assumptions. A literal
is a nonzero integer with absolute value at most `n`; `+v` means variable `v` is
true and `-v` means false. Empty clauses, duplicate literals, tautological clauses,
repeated assumptions and contradictory assumptions are allowed. An assignment
must satisfy every clause and assumption. Values are indexed by variables
`1..n`, encoded 0/1. The answer is the lexicographically smallest full assignment
(0 before 1), including otherwise unconstrained variables, or UNSAT. The solver
is complete backtracking with unit propagation; no external solver is used.

## Numeric line transport

Every input line is independent, including a last line without newline. Tokens
are signed decimal integers (`-?[0-9]+`, no `+`) separated by ASCII space, tab or
carriage return. Leading zeros and `-0` are accepted. Each token has at most 7
characters and value in `[-65535,65535]`. A line has at most 16,384 bytes excluding
newline. Empty lines, malformed tokens, missing/extra tokens, and out-of-domain
values produce exactly `ERROR\n`; processing then continues. Inputs use ASCII.
Public APIs assume valid inputs; runners perform all input validation.

Modes and exact output (all lists are complete, not summaries):

1. Input `1 n initial row0 ... row(n-1)`.
   Output `count state0 ...`, the ascending reachable-state list.
2. Input `2 n row0 ... row(n-1)`.
   Output `component_count length states... length states...` in canonical order.
3. Input `3 n initial unsafe action0_0 action0_1 ... action(n-1)_0 action(n-1)_1 policy0 ... policy(n-1)`.
   Output `safe reached_count reached_states... path_length path_states...`.
4. Input `4 n clause_count assumption_count assumption_literals... length clause_literals... length clause_literals...`.
   Output `0` for UNSAT, otherwise `1 n value1 ... value(n)`.

All fields use single spaces, with no trailing spaces. Every response ends in
one newline. Zero-count lists add no fields. No diagnostics go to stdout.

## Native builds

Python 3.13: `python3 runner.py`; Node 20: `node runner.mjs`.
Rust 1.85 standard library: `rustc --edition=2021 -O runner.rs -o /tmp/controller-rust`.
C11 GCC 14: `gcc -std=c11 -O2 -Wall -Wextra -Werror runner.c -o /tmp/controller-c`.
Executables are run only inside the pinned networkless runtime container.
