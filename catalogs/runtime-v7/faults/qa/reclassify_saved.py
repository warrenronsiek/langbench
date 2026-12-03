"""Correct the documented IR-reason enum typo using retained outputs only.

Original r1 evidence and verifier are preserved. This operation performs no
specimen, Docker, provider, oracle, grading or primary-analysis call.
"""
import hashlib
import json
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    original = HERE / "r1-existing308"
    output = HERE / "r1-existing308-corrected"
    output.mkdir(exist_ok=False)
    tools = runpy.run_path(str(HERE / "verify_faults.py"))
    parsed = tools["parser"]()
    records = []
    for path in sorted(original.glob("*.json")):
        if path.name == "summary.json":
            continue
        row = json.loads(path.read_bytes())
        execution = row["execution"]
        lines = execution["stdout"].splitlines() if execution else []
        if [c["actual"] for c in row["cases"]] != [lines[i] if i < len(lines) else None for i in range(len(row["cases"]))]:
            raise ValueError("Saved per-case output differs from original raw stdout")
        previous = hashlib.sha256(path.read_bytes()).hexdigest()
        cases = [tools["classify"](c, c["actual"], parsed) for c in row["cases"]]
        if any(a["category"] != b["category"] or a["passed"] != b["passed"] for a, b in zip(row["cases"], cases)):
            raise ValueError("Enum correction unexpectedly alters semantic categories or exact verdicts")
        row.update(cases=cases, whole_stream_wellformed=row["complete_whole_stream"] and all(c["wellformed"] for c in cases), previous_evidence_sha256=previous,
                   correction="Original verifier omitted public typed IR reasons LENGTH/OPERAND. Reclassify saved stdout only; all exact and state/effect verdicts unchanged.",
                   reclassification_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                   corrected_classifier_sha256=hashlib.sha256((HERE / "verify_faults.py").read_bytes()).hexdigest())
        with (output / path.name).open("x") as stream:
            stream.write(json.dumps(row, indent=2) + "\n")
        records.append(row)
    summary = {"purpose": "Saved-output correction, no specimen execution/regrading/model calls", "original_summary_sha256": hashlib.sha256((original / "summary.json").read_bytes()).hexdigest(), "normal_streams": sum(r["complete_whole_stream"] for r in records), "wellformed_streams": sum(r["whole_stream_wellformed"] for r in records), "cases_per_stream": 308, "summaries": []}
    for label in sorted({r["label"] for r in records}):
        group = [r for r in records if r["label"] == label]
        summary["summaries"].append({"label": label, "whole_stream_wellformed": all(r["whole_stream_wellformed"] for r in group), "exact_passes": {r["language"]: r["exact_passes"] for r in group}, "strict_state_effect_kills": {r["language"]: len(r["strict_state_effect_case_ids"]) for r in group}})
    with (output / "summary.json").open("x") as stream:
        stream.write(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
