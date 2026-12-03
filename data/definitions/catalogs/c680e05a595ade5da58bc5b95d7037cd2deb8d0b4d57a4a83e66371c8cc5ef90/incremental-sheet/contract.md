# Atomic guarded patches for the existing spreadsheet service

The supplied public source and API.md define the legacy service. Preserve ALL of
its existing observable behavior, including formulas, error precedence, caches,
generation increments, receipts, and final snapshots. The change below extends
that service; it does not replace its source-defined legacy semantics.

Implement record kind8, PATCH. Its payload is `K`, then K updates. Each update is
`kind cell expected_generation L` followed by L terms. Update kind0 writes a
literal (L=1); kind1 installs an existing RPN formula (L=0..15). K is0..6. Cell IDs,
terms and values use the existing bounds. expected_generation is -1 (unguarded)
or0..120. Every record envelope is complete and its payload_length is exact.

The whole patch is atomic. Check EVERY guard against generations at entry to the
patch, even when a later update overwrites the same cell. Last update wins for
the final definition of a repeated cell. Do not increment generations while
staging. Evaluate the final simultaneous definitions using legacy evaluation
semantics, without warming or changing any cache. Reject if ANY touched cell's
status is not1; pre-existing errors in untouched/unreferenced cells alone do not
reject a patch. Intermediate staged errors/cycles do not reject a valid final state.

On rejection restore all definitions, generations, caches and dependency state.
Guard mismatch has priority: return `P 0 1 i 0` for the first failing update index.
Otherwise return `P 0 2 c status` for the smallest failing touched cell ID. On
success increment each distinct touched cell's generation exactly once, invalidate
its transitive dependents as the existing service does, and emit `P 1 0 mask 0`,
where mask is the touched-cell bitset. A successful empty patch has mask0 and no
side effects. All legacy records and final snapshot formatting remain unchanged.

Each line is independent. Bounds:1..6cells,0..60record envelopes,initial and literal
values -50..50, formula length0..15. Formula terms are literals -50..50, references
100+cellID, or existing operators200..210. Existing inputs may contain malformed
RPN or cycles; their meaning remains defined by the visible legacy source.
For EVERY envelope, payload_length is 0..115, record kind is 0..255, and every
payload integer is in -1000..1000 (including ignored/unknown fields). Recognized
record payloads follow the exact layouts above or in API.md; no extra fields.
Only valid complete record encodings are supplied. Arithmetic intermediates are
bounded by the existing per-operator saturation; do not invent new overflow rules.

Visible examples:
- `2 5 1 2 1 3 0 1 101 2 1 0 8 11 2 1 1 0 1 100 0 0 1 1 7 2 1 1 3 0` => `W 0 1 E 0 1 2 0 2 P 1 0 3 0 E 1 1 7 0 2 S 2 2 1 1 7 1 1 1 7 F 2 0 0 2 1 1 7 7 1 1 1 1 1 7 100`
- `2 4 3 4 2 1 0 8 11 2 0 0 0 1 8 0 0 0 1 9 2 1 0 3 0` => `E 0 1 3 0 1 P 1 0 1 0 E 0 1 9 0 1 S 2 1 1 1 9 0 0 0 0 F 2 0 0 1 1 1 9 9 0 0 0 0 0 0 4`
- `2 4 2 4 2 1 0 8 8 1 1 0 -1 3 1 0 203 3 0 2 1 0` => `E 0 1 2 0 1 P 0 2 0 2 S 2 0 1 1 2 0 0 0 0 E 0 1 2 1 0 F 2 0 0 0 1 1 2 2 0 0 0 0 0 0 4`
