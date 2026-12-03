# Resource constrained build scheduler

Extend a sequential single-attempt DAG scheduler to concurrent scheduling with
two renewable resources, retry limits, and failure propagation. Each line resets.
Input: `job_count capacity_A capacity_B max_attempts edge_count`, then each job's
`duration demand_A demand_B failures_before_success`, then `before after` edges.
Job IDs are input positions. Duplicate edges impose one dependency. Inputs form
a DAG. A job may start only after all predecessors have succeeded.

At time zero and after each completion time, first finish *all* due attempts in
ascending job ID and release their resources. Attempt k fails iff
k <= failures_before_success. A failed attempt returns to pending if
k < max_attempts, otherwise its job becomes terminal failed. Successful jobs are
terminal. Mark every pending descendant of failed/blocked jobs terminal blocked
before admitting new work. Blocked jobs run no further attempts.

Then scan pending jobs once in ascending ID. Start each eligible job whose two
demands both fit currently free capacities, reserving its resources immediately.
Skip a job that does not fit and continue scanning; admission is greedy, not a
makespan optimization. An exhausted failure blocks dependents, but an ordinary
retry does not. A retry competes by its job ID with other ready jobs. Attempts run
for exactly duration time units without preemption. Simultaneous completions all
precede admission, so resources released at t are reusable at t. Demand zero is
allowed; duration is positive. Finish when every job is succeeded, failed, or blocked.

Output `L attempt_count`, then one `job start end outcome` quadruple per attempt
in *start order*, outcome `S` or `F`; then `| makespan |`, then `state attempts`
for every job in ID order, state `S`, `F`, or `B`. Separate every token by one space.
An empty DAG returns `L 0 | 0 |`. Bounds: 0..8 jobs, capacities 1..4,
each demand 0..capacity, duration 1..5, failures 0..2, max_attempts 1..3,
0..64 edges. Every job demands a positive amount of at least one resource.
Preserve sequential successful schedules when each job consumes a full resource.

Visible examples:
- `3 1 1 1 2 2 1 0 0 1 0 1 0 1 1 1 0 0 2 1 2` => `L 3 0 0 2 S 1 0 1 S 2 2 3 S | 3 | S 1 S 1 S 1`
- `2 1 1 2 1 1 1 1 1 2 1 1 0 0 1` => `L 3 0 0 1 F 0 1 2 S 1 2 4 S | 4 | S 2 S 1`
- `2 1 1 1 1 1 1 0 2 1 0 1 0 0 1` => `L 1 0 0 1 F | 1 | F 1 B 0`
