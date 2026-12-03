# Copy-aware pruned SSA and cyclic trivial-phi elimination

Extend the supplied CFG analysis module with mode1. Mode0 and its entire output
remain exactly as defined by the public source/API. Only the designated module is
editable. Whole rewrites are allowed. No execution of the represented program occurs.

Mode1 first emits the SAME legacy analysis as mode0, then the SSA witness below.
Only blocks reachable from entry0 participate; ignore edges from unreachable blocks.
An edge is identified by (source block, successor slot), including parallel edges.
Each variable has a distinct implicit parameter definition at function entry.

1. Compute pruned phi placement: start each variable's definition worklist with
entry0 and every reachable block containing its definition. Insert a phi for it
at each iterated dominance-frontier block where it is live-in. Inserted phis are
themselves definitions and propagate placement to convergence. All placement is
computed before trivial-phi elimination; do not use post-elimination liveness.
2. Rename by depth-first preorder of the immediate-dominator tree, entry first,
children ascending block ID. Each variable's counter starts0; parameter version
is variable*128. On block entry, define its phis in ascending variable order; then
visit its instructions in source order. Each instruction reads BEFORE its optional
definition. For every phi or instruction definition increment only that variable's
counter; version=variable*128+counter. Restore current versions when leaving a
dominator subtree. Instruction uses are ordered by ascending variable ID.
3. Each phi has one incoming operand per reachable predecessor EDGE, in source
block then slot order. That operand is its variable's current version at the end
of that predecessor. Loops and irreducible CFGs are valid.
4. Fold identity COPY definitions: an instruction with defined>=0 and used_mask
exactly (1<<defined) is an identity assignment, and its new version aliases its
read version. All other definitions produce opaque distinct values, even when
their inputs coincide. Keep COPY version IDs/counters and resolve alias chains.
Then eliminate trivial phi SCCs to a fixed point. In the graph of still-active phis,
phi-to-phi operand references are directed edges. Use MAXIMAL strongly connected
components of the current active-phi graph, not arbitrary subsets. A component
whose operands outside the component resolve to exactly ONE version is replaced
by that version, for every member. Apply transitively and repeat. A singleton
without a self edge is also an SCC. Zero outside versions or two distinct outside
versions are not trivial. Keep original version IDs
and counters: do NOT renumber remaining definitions. Resolve every surviving-phi
operand and every instruction READ through all eliminations and identity copies.
Instruction definition records retain original IDs, including COPY aliases.
Elimination order must not change the quotient.
This pass is the specified maximal-SCC normalization; do not additionally collapse
proper subsets/individual phis inside a nontrivial SCC. More aggressive valid SSA
optimizations would change the requested canonical intermediate witness.

Append these integer tokens after the legacy analysis:
777 total_inserted_phis; then for every inserted phi sorted(block,variable):
block variable original_version final_representative.
Then identity_copy_count; for each identity COPY sorted(block,local_index):
block local_index original_version final_representative.
Then surviving_phi_count; for each survivor sorted(block,variable):
block variable version incoming_edge_count (predecessor slot resolved_version)*.
Then reachable_instruction_count; for each instruction sorted(block,local_index):
block local_index definition_version_or_-1 use_count (variable resolved_version)*.
Then888 followed by each variable's final counter in variable order.
All counts are concrete stream counts; output the entire witness, not a hash.

Input bounds: mode0or1;1..8 blocks;1..4 variables. Each block has0..2 successor
slots and0..3 instructions. A successor is a block ID1..n-1 (entry has no incoming
edges); duplicates, self edges on nonentry blocks, unreachable blocks and multiple
exits are valid. Each instruction is (defined,used_mask), defined=-1or a variableID,
used_mask=0..(1<<variable_count)-1. Reads occur before definition even when both name
the same variable. No other integers or malformed encodings occur. Each input line
is an independent CFG. Existing source defines all mode0 analysis conventions.

Visible examples:
- `1 4 1 2 1 2 0 1 3 1 0 0 1 3 1 0 0 0 1 -1 1` => `4 15 0 -1 1 0 0 0 1 0 3 8 0 1 2 0 5 8 0 1 3 0 9 0 1 0 777 1 3 0 3 3 0 1 3 0 3 2 1 0 1 2 0 2 3 1 0 1 0 2 0 2 0 3 0 -1 1 0 3 888 3`
- `1 3 1 1 1 0 2 1 2 1 0 1 0 0` => `3 7 0 -1 1 0 1 1 1 0 3 2 1 1 2 1 7 0 0 0 777 1 1 0 1 0 1 1 0 2 0 0 1 1 0 2 1 0 0 888 2`
- `1 4 2 2 1 2 0 2 2 3 1 0 1 2 1 3 1 1 1 0 1 -1 3` => `4 15 0 -1 1 0 3 3 1 0 3 12 3 3 2 0 5 10 1 3 3 0 9 0 3 0 777 5 1 0 1 0 1 1 129 129 2 0 3 0 3 0 4 0 3 1 131 131 1 1 0 2 0 2 1 1 129 2 0 0 128 2 0 130 3 1 131 2 1 1 129 2 1 130 3 1 0 2 1 0 0 2 0 130 1 0 0 3 0 -1 2 0 0 1 131 888 4 3`
