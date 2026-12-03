# Dependency build planner

Extend the dependency planner to choose a stable build order and report cycles.
A line contains `node_count edge_count` followed by `before after` edge pairs.
Nodes are numbered `0..node_count-1`. An edge requires before to precede after.
Return the lexicographically smallest valid topological ordering as node numbers
separated by single spaces. At every step choose the smallest currently available
node. Include isolated nodes. Repeated identical edges impose just one constraint.
If any component contains a cycle (including a self-edge), return `CYCLE` with no
partial ordering. With zero nodes return `EMPTY`. Preserve uniquely ordered DAGs.
There are 0..7 nodes and 0..64 edges. Inputs are valid and complete; each line resets.

Visible examples:
- `4 2 1 3 0 3` => `0 1 2 3`
- `2 2 0 1 1 0` => `CYCLE`
- `0 0` => `EMPTY`
