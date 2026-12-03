# Globally optimal bounded job allocation

Replace input-order cheapest-fit assignment with a globally optimal assignment.
Input: `job_count worker_count budget`, each worker's capacity, then each job's
`reward demand allowed_worker_mask cost_for_worker_0 ... cost_for_worker_M-1`.
Jobs and workers use ascending input-position IDs. A mask bit 1<<w permits worker w.
Each job is either assigned to exactly one allowed worker or left unassigned.
Assigned jobs consume demand capacity only on their chosen worker, incur that
worker's cost, and earn reward exactly once. Total cost must not exceed budget;
each worker's total demand must not exceed its capacity. Unassigned jobs consume
and earn nothing. A mask of zero, zero capacity, zero cost and zero reward are valid.

Choose the assignment maximizing total reward. Among equal rewards minimize total
cost. Among equal reward/cost choose the lexicographically smallest complete job
assignment vector: worker IDs 0..M-1 sort before unassigned, which sorts as M.
These priorities are strict; a cheaper assignment with lower reward loses. Job
order affects only this final tie break, not greedy admission. Leaving a zero-reward
job unassigned can be necessary to minimize cost or free capacity for another job.

Return `total_reward total_cost |` followed by one token per job in ID order:
its worker ID or `-` for unassigned. The full witness is graded, not just its totals.
For zero jobs return `0 0 |`. All state resets per line. Bounds: 0..8 jobs,
1..3 workers, capacities 0..6, budget 0..20, rewards 0..20, demands 1..4,
costs 0..9. Inputs are valid, bounded, and complete. Preserve independent positive
jobs with a unique permitted worker when all jobs fit capacities and budget.

Visible examples:
- `3 1 5 2 2 2 1 1 8 1 1 2 7 1 1 2` => `15 4 | - 0 0`
- `2 2 2 1 1 5 1 3 1 1 5 1 3 1 1` => `10 2 | 0 1`
- `2 2 0 0 2 0 1 3 0 0 6 1 2 0 0` => `6 0 | 1 1`
