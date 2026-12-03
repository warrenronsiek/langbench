"""Evaluator-only correction data. Expected answers were derived before native validation."""

import hashlib
import json
from copy import deepcopy
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREDECESSOR = HERE.parent / "domain-check-feedback-v1"
# Literal expected answers below are derived from the public task contracts,
# independently of reference-program execution. Docker validation checks them later.
REPLACEMENTS = (
    ("cs-cache", "feature-000", "3 4 3 0 2 7 42 1 5 7 0 1 6 7 0", "42 M",
     "Put key 7 at time 2 with expiry 6. The time-5 get returns 42; expiry <= 6 removes it before the next get."),
    ("cs-cache", "feature-003", "0 7 3 0 1 9 61 1 1 9 0 1 8 9 0", "M M",
     "Capacity zero evicts the put immediately. Both same-time and later gets miss."),
    ("cs-configuration", "feature-000", "4 3 2 0 0 17 2 0 99 2 0 2 0 1 1 0 1 3 0 0", "M N 99 0",
     "Layer one sets keys 0 and 2. Layer two deletes 0 and nulls 1. Layer three sets key 3 to integer zero; key 2 keeps 99."),
    ("cs-expressions", "regression-001", "4+5*6", "34",
     "Multiplication precedes addition: 5*6=30 and 4+30=34. No exponentiation is used."),
    ("cs-expressions", "feature-000", "3^2^3", "6561",
     "Right associativity gives 3^(2^3)=3^8=6561, whereas left association would give 729."),
    ("cs-expressions", "feature-001", "4*2^3+5", "37",
     "Power precedes multiplication and addition: 2^3=8, 4*8=32, 32+5=37."),
    ("cs-intervals", "feature-013", "1 -8 11 1 -3 4", "12",
     "The availability length is 19. The contained exclusion length is 7, leaving 12."),
    ("cs-intervals", "feature-014", "1 -5 8 2 -5 1 1 8", "0",
     "Two adjacent exclusion windows jointly cover the entire 13-unit availability interval."),
    ("cs-inventory", "regression-000", "17 0", "EMPTY | 17",
     "With no commands, the initial 17 units remain and the empty receipt marker is preserved."),
    ("cs-inventory", "feature-000", "4 1 1 7 9", "4 | 0",
     "A request for 9 receives the 4 available units. The receipt is 4 and stock becomes zero."),
    ("cs-inventory", "feature-001", "6 2 1 11 9 2 11 0", "6 6 | 6",
     "Reservation 11 requests 9 but receives 6. Cancelling restores the 6 fulfilled units, leaving the initial stock of 6."),
    ("cs-ledger", "feature-014", "4 A alpha 17 A alpha -999 A beta -6 R undo alpha", "-6",
     "Accept alpha +17, ignore its duplicate, accept beta -6, then reverse alpha once. The balance is 17-6-17=-6."),
    ("cs-planner", "regression-000", "5 4 4 2 2 0 0 3 3 1", "4 2 0 3 1",
     "The chain 4->2->0->3->1 forces this unique topological order. The predecessor empty graph was already public; this remains a uniquely-ordered-DAG regression."),
    ("cs-planner", "feature-001", "5 3 1 3 3 4 4 1", "CYCLE",
     "Nodes 1,3,4 form a directed cycle. Isolated nodes 0 and 2 do not permit a partial ordering to replace CYCLE."),
    ("cs-policy", "feature-013", "write zone/item/part 1 allow write zone/*", "1",
     "The requested action matches and zone/item/part is a descendant of zone, so the rule permits the request."),
    ("cs-policy", "feature-017", "write zone/item/part 2 allow * * deny write zone/*", "0",
     "Both rules match the nested descendant. The explicit descendant deny overrides the global allow."),
    ("cs-streaming", "feature-000", "7 0 2 0 4 9 1 11 0", "0",
     "The event at 4 is exactly the exclusive lower endpoint 11-7, so the time-11 window excludes it."),
    ("cs-streaming", "feature-001", "6 3 4 0 14 11 0 11 -4 0 10 80 1 14 0", "7",
     "The watermark is 14. Time 11 equals watermark-lateness and is admitted; time 10 is rejected. The query window includes admitted amounts 11 and -4, summing to 7."),
    ("cs-streaming", "feature-002", "8 0 3 0 18 -7 1 17 0 1 18 0", "0 -7",
     "The time-17 query excludes the future event at 18. The time-18 query includes its signed amount -7."),
    ("cs-workflow", "feature-000", "2 3 7 0 1 2 1 0 1 2 1 0 1 1 1 3 0", "cancelled:0 succeeded:3",
     "Job 1 fails twice, starts a third time and succeeds. Job 0 is cancelled while pending without consuming an attempt."),
    ("cs-workflow", "feature-001", "2 2 5 0 0 3 0 1 0 3 1 0 1", "cancelled:1 cancelled:0",
     "Job 0 starts then is cancelled; its later success is ignored. Job 1 is cancelled while pending and cannot subsequently start."),
)


def main():
    tasks = {}
    changes = []
    for task_id, case_id, stdin, stdout, derivation in REPLACEMENTS:
        predecessor_path = PREDECESSOR / task_id / "task.json"
        original = json.loads(predecessor_path.read_bytes())
        if task_id not in tasks:
            tasks[task_id] = deepcopy(original)
        previous = next(case for case in original["cases"] if case["id"] == case_id)
        assert tuple(stdin.split()) not in {tuple(case["stdin"].split()) for case in original["cases"]}, (task_id, case_id, "new input duplicates an old fixture")
        revised = next(case for case in tasks[task_id]["cases"] if case["id"] == case_id)
        revised.update(stdin=stdin, stdout=stdout)
        changes.append({
            "task": task_id,
            "case_id": case_id,
            "predecessor_task_sha256": hashlib.sha256(predecessor_path.read_bytes()).hexdigest(),
            "predecessor": previous,
            "replacement": deepcopy(revised),
            "reason": "The predecessor input was already present in a public contract example.",
            "derivation": derivation,
        })
    for task_id, revised in tasks.items():
        assert len(revised["cases"]) == 65
        path = HERE / task_id / "task.json"
        current = json.loads(path.read_bytes())
        original = json.loads((PREDECESSOR / task_id / "task.json").read_bytes())
        assert current in (original, revised), (task_id, "unexpected concurrent task edit")
        path.write_text(json.dumps(revised, indent=2) + "\n")
    manifest = {
        "schema_version": 1,
        "identity": "source-control-v1-cs-public-fixture-repair",
        "predecessor_catalog": "catalogs/domain-check-feedback-v1",
        "replacement_catalog": "catalogs/source-control-v1",
        "author": "Codex agent haiku_outcome_audit",
        "provenance": "Synthetic inputs and literal expected answers authored from the unchanged public contracts before Docker reference validation. Expected answers are not generated by running the reference implementation.",
        "motivation": "Remove the 21 public-example inputs from evaluator-only grading before prospective source-control reruns.",
        "preservation": "All task IDs, case IDs, case kinds, requirement labels, task counts and per-task 65-case counts are preserved. All public files and all business fixture bytes are preserved.",
        "coverage_note": "The planner empty graph has only one canonical valid input, which is public. Its replacement exercises a nonempty uniquely ordered DAG under the same existing requirement. Empty-graph behavior remains documented by its public example.",
        "changes": changes,
    }
    (HERE / "private-case-replacements.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("Replaced", len(changes), "CS cases in", len(tasks), "families")


if __name__ == "__main__":
    main()
