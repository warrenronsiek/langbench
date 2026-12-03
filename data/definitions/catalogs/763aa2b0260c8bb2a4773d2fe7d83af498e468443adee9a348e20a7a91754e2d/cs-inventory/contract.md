# Warehouse reservation service

Extend a single-item inventory service with partial fulfillment and cancellation.
A line contains `initial_stock operation_count`, then `kind reservation_id quantity`
triples. Process commands in order. Kind 0 restocks quantity (ID ignored), returning
new available stock. Kind 1 creates a reservation for min(quantity, available_stock)
and returns that fulfilled quantity. An already active ID returns 0 without change.
Even a zero-unit allocation creates an active reservation. Kind 2 cancels an active
reservation, returns its fulfilled units to stock, returns that quantity as its
receipt, and releases the ID for reuse. Unknown/repeated cancellation returns 0.
The quantity of kind 2 is ignored. Cancellation restores fulfilled units, not the
original requested quantity. Emit every command receipt in order separated by
single spaces, then ` | ` and final available stock. With no commands emit
`EMPTY | stock`. Each line resets state. Preserve fully satisfiable unique requests.
There are 0..100 commands, IDs 0..15, initial stock 0..1000, quantities 0..100.
Inputs are valid and complete. Stock is always nonnegative.

Visible examples:
- `3 1 1 0 5` => `3 | 0`
- `5 2 1 0 3 2 0 0` => `3 3 | 5`
- `0 0` => `EMPTY | 0`
