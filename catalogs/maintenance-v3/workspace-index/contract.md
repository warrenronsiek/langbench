# Atomic directory moves in the workspace index

Maintain the supplied workspace-index implementation. Its public source defines
the existing command language, receipts, normalization/alias behavior, stable IDs,
dependency updates, generation/dirty ordering, lookup cache, and build receipts.
Preserve every existing behavior, including exact-file RENAME. Rewrites are allowed;
only the designated solution module is editable, and the visible caller stays fixed.

Extend RENAME (opcode 9, two path operands) to an *implicit directory*: a canonical
source prefix with at least one active file strictly below it and no exact file.
Normalize both operands using existing code and the pre-command alias state.
Replace that prefix in every descendant file path, on a slash boundary. Preserve
file IDs, contents, and every dependency edge; names like /ab are outside /a.
Existing exact-file rename remains governed by the supplied legacy implementation.

For directory moves, apply these checks in order: either canonical operand is root
=> ROOT; no source descendants => MISS; equal source/destination => SAME; destination
strictly below source => CYCLE. These receipts change nothing. Otherwise calculate
all rewritten file paths and rewrite each alias prefix equal to or strictly below
the source (including aliases currently pointing to a missing descendant). Aliases
outside the source remain unchanged. If any rewritten file/alias exceeds 64 bytes,
return LONG. If final active file paths duplicate or put one file above another,
return COLLISION. Disjoint implicit destination directories may merge. Failures are
atomic: no paths, aliases, generations, dirty state, build metadata, or lookup cache
may change. Root rejection applies only to this new directory branch.

A successful directory move is one mutation: advance the existing generation once,
stamp every moved file with that generation, and apply the existing invalidation
rules to all moved files and their reverse dependents. Existing dirty-since values
are retained; newly dirty files use this one generation. Invalidate the whole lookup
cache exactly as for existing successful path mutations; preserve cached build
metadata until normal rebuilding. Return `MOVED count id...`, moved IDs ascending.
Subsequent commands use the new paths/aliases. Do not change error/no-op semantics
of any legacy operation or add additional output.

Input envelope/bounds: each line is an independent complete batch of 0..60 commands.
Command schemas and all legacy semantics are in the supplied source. Path tokens
are nonempty ASCII, at most 64 bytes; components use lowercase letters, digits,
underscore or hyphen, plus . and .. and repeated slash separators. An optional
leading @0..@3 expands that alias and is followed by end-of-token or a slash.
Undefined aliases and fully normalized expanded paths over 64 bytes retain the existing ERR behavior.
Alias IDs are 0..3; content integers -99..99. The existing twelve lifetime-file-ID
limit and four-entry lookup cache remain unchanged. Preserve complete receipts and
state witnesses, not summaries. Public examples below include legacy setup commands;
read the source to understand their existing behavior.

Public examples:
- `10 0 /a/x 1 0 /b 9 2 /b /a/x 7 /b 4 0 /a 5 @0/x 9 /a /z 5 @0/x 7 /b 8` => `PUT 0 PUT 1 EDGE 1 0 BUILD 2 0 1 1 1 2 10 TOTAL 10 ALIAS 0 LOOK 0 MISS MOVED 1 0 LOOK 0 MISS BUILD 2 0 3 1 1 4 10 TOTAL 10 STATE 5 4 2 0 /z/x 1 5 0 3 1 0 1 /b 9 3 0 4 10 1 0 ALIASES 1 0 /z CACHE 1 /z/x 0`
- `7 0 /src/x 2 0 /dst/x 3 4 0 /src 5 @0/x 9 /src /dst 5 @0/x 8` => `PUT 0 PUT 1 ALIAS 0 LOOK 0 MISS COLLISION LOOK 0 HIT STATE 3 0 2 0 /src/x 2 1 1 0 0 0 1 /dst/x 3 2 2 0 0 0 ALIASES 1 0 /src CACHE 1 /src/x 0`
- `10 0 /src/z 3 0 /src/a 2 0 /other/k 7 2 /other/k /src/a 7 /other/k 4 0 /src 9 /src/./ /dst/../merged 6 7 /other/k 8` => `PUT 0 PUT 1 PUT 2 EDGE 2 1 BUILD 2 1 1 2 2 2 9 TOTAL 9 ALIAS 0 MOVED 2 0 1 DIRTY 3 0 1 6 /merged/z 1 6 6 /merged/a 2 6 4 /other/k BUILD 2 1 3 2 2 4 9 TOTAL 9 STATE 6 4 3 0 /merged/z 3 6 1 0 0 0 1 /merged/a 2 6 0 3 2 0 2 /other/k 7 4 0 4 9 1 1 ALIASES 1 0 /merged CACHE 0`
