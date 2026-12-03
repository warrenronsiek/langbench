# Layered service configuration

Extend a flat integer configuration resolver with explicit null and deletion entries.
A line contains `key_count layer_count`, then each layer as `entry_count` followed
by that many `key kind value` triples. Apply layers and entries in input order.
Keys are integers in `0..key_count-1`. Kind 0 sets an integer value (including zero),
kind 1 sets an explicit null, and kind 2 deletes the key. The value field is ignored
for kinds 1 and 2. Later entries override earlier entries, including within one layer.
An absent entry preserves its previous value; deleting an absent key does nothing.
A later set may restore a deleted key, and explicit null differs from a missing key.
Return the entire resulting configuration in ascending key order: one token per key,
`M` for missing, `N` for null, or the integer value, separated by single spaces.
There are 1..8 keys, 0..6 layers, 0..7 entries per layer, values 0..100.
Each line is independent, valid, and complete. Preserve ordinary integer overrides.

Visible examples:
- `3 0` => `M M M`
- `3 2 1 0 0 5 2 0 2 0 1 1 0` => `M N M`
- `1 2 1 0 1 0 1 0 0 9` => `9`
