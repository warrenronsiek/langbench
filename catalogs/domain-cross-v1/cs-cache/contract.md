# Expiring in-memory lookup cache

Extend the existing bounded LRU cache with absolute expiry measured from a put.
A line contains `capacity ttl operation_count`, followed by `kind time key value`
quadruples. Times are nondecreasing. Kind 0 puts/replaces a value and sets its
expiry to time+ttl. Kind 1 gets a key (value ignored), returning its value or `M`
for a miss. Before every operation, remove entries whose expiry <= time.
Successful puts and gets make the key most recently used; a get never extends
expiry, and misses never change recency. Replacing an existing key takes no extra
slot. After a new put, if capacity is exceeded evict the least recently used entry.
Operation order breaks ties even when times are equal. Capacity zero stores nothing.
Emit every get result in order, separated by single spaces, or `EMPTY` with no gets.
Each line resets state. Preserve LRU behavior when no entry has expired.
Capacity is 0..8, ttl 1..100, 0..100 operations, times 0..1000, keys 0..15,
values 0..100. All inputs are valid and complete.

Visible examples:
- `2 3 3 0 0 0 5 1 2 0 0 1 3 0 0` => `5 M`
- `1 9 3 0 0 0 1 0 0 1 2 1 0 0 0` => `M`
- `0 1 2 0 0 0 1 1 0 0 0` => `M`
