"""Evaluator-only, exact matched numeric-pool fault construction over frozen V6 gold.

No generated program is executed by this author. All semantic checks use the
separate Docker-only QA operation. Candidate revisions are write-once; failed
constructions are retained rather than silently replaced.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
BASELINE = ROOT / "baseline"
BASELINE_MANIFEST = PROJECT / "results/control-v7-development/baseline-manifest.json"
BASELINE_MANIFEST_SHA = "42f32e4162f21a909d281a0f0cb1c2dd9d3d065cc10118c46eb0a1acc2013950"
V6_AUTHOR = ROOT.parent / "runtime-v6/control_author.py"
V6_AUTHOR_SHA = "ec004acb55b881a4644b4eda9eb49036821d42244922dbd13a48c3b1765ceb75"
LANGUAGES = {"python": "py", "javascript": "mjs", "rust": "rs", "c": "h"}
IMAGE = "sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754"
BUILD = {"python": "true", "javascript": "true", "rust": "rustc --edition=2021 runner.rs -o program", "c": "gcc -std=c11 -O0 runner.c -o program"}
RUN = {"python": "python3 runner.py", "javascript": "node runner.mjs", "rust": "./program", "c": "./program"}


def sha(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def replace_one(source: str, old: str, new: str) -> str:
    if not old or source.count(old) != 1:
        raise ValueError("Candidate context must occur exactly once: " + repr(old[:120]))
    return source.replace(old, new, 1)


def write_new_or_exact(path: Path, content: bytes) -> None:
    if path.exists():
        if path.read_bytes() != content:
            raise ValueError("Preserve earlier candidate bytes; choose a fresh revision: " + str(path))
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(content)


def mutations(revision="r1"):
    restore = """            for index in range(local_count):
                local_values[index] = snapshot_locals[k_local_start[a] + index]
            result = b"""
    clone_restore = """            for index in range(local_count):
                restored_raw = snapshot_locals[k_local_start[a] + index]
                if restored_raw >= 0 and value_kinds[restored_raw] == 6:
                    if value_count >= 131072:
                        ir_error = 11
                    else:
                        value_kinds[value_count] = value_kinds[restored_raw]
                        value_first[value_count] = value_first[restored_raw]
                        value_second[value_count] = value_second[restored_raw]
                        value_env[value_count] = value_env[restored_raw]
                        value_sizes[value_count] = value_sizes[restored_raw]
                        local_values[index] = value_count
                        value_count += 1
                else:
                    local_values[index] = restored_raw
            result = b"""
    capture = """            k_task_start[k_count] = snapshot_task_count
            k_task_count[k_count] = task_count
            for index in range(task_count):
                target = snapshot_task_count + index
                snapshot_kind[target] = task_kind[index]
                snapshot_a[target] = task_a[index]
                snapshot_b[target] = task_b[index]
                snapshot_c[target] = task_c[index]
                snapshot_d[target] = task_d[index]
                snapshot_e[target] = task_e[index]
                snapshot_f[target] = task_f[index]
                snapshot_g[target] = task_g[index]
            snapshot_task_count += task_count"""
    filtered = """            k_task_start[k_count] = snapshot_task_count
            saved_task_count = 0
            for index in range(task_count):
                if task_kind[index] != 7 and task_kind[index] != 8:
                    target = snapshot_task_count + saved_task_count
                    snapshot_kind[target] = task_kind[index]
                    snapshot_a[target] = task_a[index]
                    snapshot_b[target] = task_b[index]
                    snapshot_c[target] = task_c[index]
                    snapshot_d[target] = task_d[index]
                    snapshot_e[target] = task_e[index]
                    snapshot_f[target] = task_f[index]
                    snapshot_g[target] = task_g[index]
                    saved_task_count += 1
            k_task_count[k_count] = saved_task_count
            snapshot_task_count += saved_task_count"""
    prefix = "active_winds[common] == snapshot_winds[k_wind_start[a] + common]"
    current = "active_winds[common]"
    destination = "snapshot_winds[k_wind_start[a] + common]"
    callbacks = " and ".join(f"{pool}[{current}] == {pool}[{destination}]" for pool in ("wind_before", "wind_body", "wind_after"))
    candidates = [
        {"id": "snapshot-cell-alias", "tier": 1, "mechanism": "Clone kind6 cell records at raw-local restore; captured closure aliases retain original cell IDs.", "edits": [(restore, clone_restore)]},
        {"id": "snapshot-arena-lifetime", "tier": 1, "mechanism": "Rewind task snapshot arena to the restored K slice end despite younger reachable K handles.", "edits": [("            task_count = k_task_count[a]\n            for index in range(task_count):", "            snapshot_task_count = k_task_start[a] + k_task_count[a]\n            task_count = k_task_count[a]\n            for index in range(task_count):")]},
        {"id": "wind-activation-identity", "tier": 2, "mechanism": "Use reusable callback value handles instead of distinct W activation IDs in common-prefix comparison.", "edits": [(prefix, callbacks)]},
        {"id": "restored-transfer-payload", "tier": 2, "mechanism": "Overwrite a restored pending task7 payload with the latest invocation argument.", "reused_v6_qa_fault": "restored-transfer-uses-new-invocation-value", "edits": [("                task_b[index] = snapshot_b[source]", "                task_b[index] = snapshot_b[source]\n                if task_kind[index] == 7:\n                    task_b[index] = b")]},
        {"id": "live-wind-reconciliation", "tier": 3, "mechanism": "Cache common-prefix length through task7.c/task8.d across callbacks.", "suspected_semantic_equivalence": "A normally returning callback retains its original wind chain; a resumed captured callback reconciles to its captured chain before work resumes. Candidate may preserve the common prefix and must not be called a fault without evidence.", "edits": [
            ("    elif task == 7:\n        common = 0", "    elif task == 7:\n        common = c"),
            ("            push_task(7, a, b)\n            push_task(3, wind_after[wind], 0)", "            push_task(7, a, b, common)\n            push_task(3, wind_after[wind], 0)"),
            ("            push_task(8, wind, a, b)\n            push_task(3, wind_before[wind], 0)", "            push_task(8, wind, a, b, common)\n            push_task(3, wind_before[wind], 0)"),
            ("            push_task(7, b, c)", "            push_task(7, b, c, d)"),
        ]},
        {"id": "captured-transfer-administration", "tier": 3, "mechanism": "Filter task7/8 administration from captured control while compacting retained records.", "edits": [(capture, filtered)]},
    ]
    if revision == "r2":
        candidates[4] = {"id": "callback-extent-lifetime", "tier": 3, "mechanism": "Keep an exiting W active inside its after callback; defer pop to pending task7.c=1 resumption.", "amends": "live-wind-reconciliation candidate was independently found invariant-preserving and retained in r1; replacement prospectively root-authorized before implementing calls.", "edits": [
            ("    elif task == 7:\n        common = 0", "    elif task == 7:\n        if c == 1:\n            active_count -= 1\n        common = 0"),
            ("        if active_count > common:\n            active_count -= 1\n            wind = active_winds[active_count]\n            push_task(7, a, b)", "        if active_count > common:\n            wind = active_winds[active_count - 1]\n            push_task(7, a, b, 1)"),
        ]}
    elif revision != "r1":
        raise ValueError("Unspecified candidate revision; preserve definitions and explicitly authorize a new one")
    return candidates


def authored_files(revision: str):
    if re.fullmatch(r"[a-z0-9][a-z0-9-]*", revision) is None:
        raise ValueError("Invalid candidate revision")
    if sha(BASELINE_MANIFEST.read_bytes()) != BASELINE_MANIFEST_SHA or sha(V6_AUTHOR.read_bytes()) != V6_AUTHOR_SHA:
        raise ValueError("Held baseline or shared emitter source differs")
    manifest = json.loads(BASELINE_MANIFEST.read_bytes())
    baseline_rows = {row["language"]: row for row in manifest["languages"]}
    support = runpy.run_path(str(V6_AUTHOR))
    original_runtime = support["RUNTIME"]
    original_program = support["runtime_program"]()
    expand = lambda body: re.sub(r"\bfunction\b", "function_index", support["expand_tasks"](body))
    original_component = expand(original_runtime)
    root = ROOT / "faults/candidates" / revision
    files = {}
    archived_author = ROOT / "faults/qa/fault_author-r1.py.txt"
    author_bytes = archived_author.read_bytes() if revision == "r1" and archived_author.exists() else Path(__file__).read_bytes()
    receipt = {"revision": revision, "status": "candidate_construction_not_semantic_admission", "image": IMAGE, "baseline_manifest_sha256": BASELINE_MANIFEST_SHA, "v6_author_sha256": V6_AUTHOR_SHA, "author_sha256": sha(author_bytes), "references": "Every reference source and runner is byte-identical to the held complete baseline.", "scope": "One shared abstract numeric-pool transition mutation per candidate, translated by the same pinned emitter for all four languages. No implementing-model calls, oracle edits or host specimen execution.", "faults": []}
    for fault in mutations(revision):
        runtime = original_runtime
        edits = []
        for old, new in fault["edits"]:
            runtime = replace_one(runtime, old, new)
            edits.append({"old": old, "new": new, "expected_occurrences": 1, "old_sha256": sha(old.encode()), "new_sha256": sha(new.encode())})
        program = replace_one(original_program, original_component, expand(runtime))
        row = {key: value for key, value in fault.items() if key != "edits"}
        row.update(abstract_edits=edits, abstract_original_sha256=sha(original_program.encode()), abstract_candidate_sha256=sha(program.encode()), languages={})
        for language, extension in LANGUAGES.items():
            source_name = "solution." + extension
            original = (BASELINE / language / source_name).read_bytes()
            if sha(original) != baseline_rows[language]["source_sha256"]:
                raise ValueError("Baseline source differs: " + language)
            old_engine = support["emit_native"](original_program, language, "control_engine", "control_")
            new_engine = support["emit_native"](program, language, "control_engine", "control_")
            text = replace_one(original.decode(), old_engine, new_engine)
            if text.count(new_engine) != 1:
                raise ValueError("Generated candidate engine context differs")
            directory = root / fault["id"] / language
            reference = directory / "reference" / source_name
            starter = directory / "starter" / source_name
            runner_name = "runner." + ("c" if language == "c" else extension)
            files[reference] = original
            files[starter] = text.encode()
            files[directory / runner_name] = (BASELINE / language / runner_name).read_bytes()
            files[directory / "manifest.json"] = (json.dumps({"language": language, "source": source_name, "build": BUILD[language], "run": RUN[language]}, indent=2) + "\n").encode()
            diff = list(difflib.unified_diff(original.decode().splitlines(keepends=True), text.splitlines(keepends=True), fromfile="held-reference/" + source_name, tofile="candidate/" + source_name, n=4))
            row["languages"][language] = {"reference": str(reference), "starter": str(starter), "reference_sha256": sha(original), "candidate_sha256": sha(text.encode()), "reference_bytes": len(original), "candidate_bytes": len(text.encode()), "old_engine_sha256": sha(old_engine.encode()), "new_engine_sha256": sha(new_engine.encode()), "old_engine_occurrences": original.decode().count(old_engine), "new_engine_occurrences": text.count(new_engine), "changed_lines": sum(line[0] in "+-" for line in diff[2:]), "native_diff": "".join(diff), "runner_sha256": sha(files[directory / runner_name])}
        receipt["faults"].append(row)
    files[root / "provenance.json"] = (json.dumps(receipt, indent=2) + "\n").encode()
    return files, receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", default="r1")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    files, receipt = authored_files(args.revision)
    for path, content in files.items():
        if args.check:
            if path.read_bytes() != content:
                raise ValueError("Generated candidate differs: " + str(path))
        else:
            write_new_or_exact(path, content)
    print(json.dumps({"revision": args.revision, "artifacts": len(files), "fault_candidates": len(receipt["faults"]), "action": "checked" if args.check else "authored", "no_specimen_execution": True}))


if __name__ == "__main__":
    main()
