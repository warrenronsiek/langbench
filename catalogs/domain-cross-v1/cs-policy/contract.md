# Access policy: descendant scopes

Extend an access-policy evaluator with descendant resource scopes.
Each line contains a requested action, requested resource, a rule count N, then N
triples `effect action scope`. Effect is `allow` or `deny`. Rule action matches if
it equals the requested action or is `*`. Resource paths are nonempty lowercase
ASCII segments separated by `/`, with no leading/trailing slash. Scope is an exact
resource path, `*` (all resources), or a resource path followed by `/*` (descendants).
A descendant scope `team/*` matches `team/doc` and `team/doc/part`, but neither
`team` itself nor `teammate/doc`. This descendant scope is the new feature.
Any matching deny overrides all matching allows, regardless of order. Otherwise
return 1 if at least one allow matches, 0 if none matches. Each line is independent.
N is 0..100. Input is valid. Preserve exact and global-scope behavior.

Visible examples:
- `read team/doc 1 allow read team/doc` => `1`
- `read team/doc 1 allow read team/*` => `1`
- `read team/doc 2 allow * * deny read team/*` => `0`
