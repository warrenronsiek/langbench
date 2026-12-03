# Job workflow state machine

Extend a job-state tracker with bounded retry and cancellation. A line contains
`job_count max_attempts event_count`, followed by `kind job_id` pairs. Every job
starts pending with zero attempts. Kind 0 starts a pending job, makes it running,
and increments attempts. Kind 1 succeeds a running job. Kind 2 fails a running job:
return it to pending if attempts < max_attempts, otherwise make it failed. Kind 3
cancels either a pending or running job. Succeeded, failed, and cancelled are terminal;
all later events for terminal jobs are ignored. Any event incompatible with the
current state is ignored (e.g. success before start or a second start while running).
Cancellation does not increment attempts. Return all jobs in ascending ID order as
`state:attempts` tokens separated by single spaces, using lowercase full state names.
Each line resets all state. Preserve existing single-attempt behavior without cancel.
There are 1..8 jobs, max_attempts 1..4, 0..100 events; IDs are in range.
All inputs are valid and complete.

Visible examples:
- `1 2 4 0 0 2 0 0 0 1 0` => `succeeded:2`
- `1 1 3 3 0 0 0 1 0` => `cancelled:0`
- `2 1 0` => `pending:0 pending:0`
