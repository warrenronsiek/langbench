# Public CFG analysis API

solve(line) receives mode block_count variable_count, then each block in ID order:
successor_count successorIDs... instruction_count (defined_variable used_mask)*.
The fixed runner calls solve once per line. Mode0 emits block_count reachable_mask,
then one block record in ascending ID order: block immediate_dominator
dominator_mask frontier_mask live_in_mask live_out_mask. Entry's idom=-1;
unreachable blocks have idom=-2 and all four masks0. Dominance-frontier includes
self for loops when appropriate. A used variable is read before the same
instruction's definition. Existing mode!=0 returns-7. The feature request replaces
mode1's unsupported response, preserving mode0. Every variable has an initial
parameter value; no undefined variable error is introduced. An instruction whose
defined>=0 and used_mask==(1<<defined) represents an identity COPY; other definitions
are opaque. The legacy graph analyses do not depend on this value distinction.
