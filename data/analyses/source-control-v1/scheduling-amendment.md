# Route-isolated admission amendment

The original eight-case pool allowed seven DeepInfra jobs to occupy its workers
while only two could dispatch requests. DeepInfra HTTP 429 backoffs then delayed
unrelated SiliconFlow and Venice work. The four seeded arm streams have the same
model order. The saved old-phase proof distinguishes exact trace evidence from
reported point observations of queue occupancy.

The old controller admitted 113 new attempts in 1,201.21 wall seconds. Its observed
429 waits range from 1.07 to 57.30 seconds; overlapping waits are not summed as
wall time. A SIGUSR1 drain on 2026-11-25 at 18:27:33.243480 UTC stopped admissions
and let every active attempt finish. Session 003 closed cleanly at 18:32:02 UTC:
2,911 recorded, graded and archived; 3,089 pending; zero partials or operational
errors. Completed results and conversations are retained.

The amendment partitions the exact original pending tuple by endpoint and provider
pin. Each queue uses the unchanged frozen `run_bound_batch` with two case workers.
The three queues share the original admission control, cancellation/session group,
spending monitor and serialized result callback. SiliconFlow has 765 pending IDs,
DeepInfra has 1,548, and Venice has 776. Six case workers fit within the released
eight-worker ceiling; the existing maximum two HTTP requests per route remains.

Case admission stays FIFO within each route. Concurrent HTTP order is unspecified.
Global admission order and the allocation of queue/infrastructure waiting time
change, so timing differences across scheduling phases require that qualification.
This scheduling policy uses provider configuration, not solution outcomes. It
does not change cases, solver context, model/routing parameters, compiler policy,
per-attempt limits, grading or the original USD 50 key-wide spending guard.
Rate-limited providers still use the original until-success recovery policy.

The main-only operational wrapper is a separately captured augmentation. It
temporarily replaces the original controller's imported batch function and
restores that binding on exit. The original controller retains preflight, locking,
spending, exact attempt identities, archival and numbered closure handling.
The original frozen controller and core source remain the declared base; this
amendment explicitly records the additional execution source.

`prepared/operation.json` seals the wrapper, base batch, predecessor closures and
exact selection/route order. `prepared/implementation-verification.json` preserves
the focused RED/GREEN evidence. The canonical validation and a verified Nexus
source publication must pass before the separate admission and launch.
