"""Prospective r3 one/two/three-component numeric-pool repair constructions.

All held r2 singles remain unchanged. Every proper repair subset is constructed
up front, including singleton remnants, so masked components can be checked after
other faults are repaired. No specimen executes here; validation is Docker-only.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import itertools
import json
import re
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
BASELINE = ROOT / "baseline"
SINGLES_AUTHOR = ROOT / "fault_author.py"
SINGLES_AUTHOR_SHA = "c450116e6e54bd2874affe0d64ed87c4e823a3f0ded2ed23309bc2c0f33c4023"
SINGLES_PROVENANCE = ROOT / "faults/candidates/r2/provenance.json"
SINGLES_PROVENANCE_SHA = "f85d4bc9ba769498236671f0415614b2f4efa1e7a5c4ac832bd7f07709f5809d"
LANGUAGES = {"python": "py", "javascript": "mjs", "rust": "rs", "c": "h"}
COMPONENTS = {
    "snapshot-cell-alias": ["snapshot-cell-alias"],
    "snapshot-arena-lifetime": ["snapshot-arena-lifetime"],
    "wind-activation-identity": ["wind-activation-identity", "callback-extent-lifetime"],
    "restored-transfer-payload": ["restored-transfer-payload", "captured-transfer-administration"],
    "callback-extent-lifetime": ["snapshot-arena-lifetime", "restored-transfer-payload", "callback-extent-lifetime"],
    "captured-transfer-administration": ["snapshot-cell-alias", "wind-activation-identity", "captured-transfer-administration"],
}
TIERS = {name: 1 if len(components) == 1 else len(components) for name, components in COMPONENTS.items()}


def sha(content):
    return hashlib.sha256(content).hexdigest()


def authored_files():
    if sha(SINGLES_AUTHOR.read_bytes()) != SINGLES_AUTHOR_SHA or sha(SINGLES_PROVENANCE.read_bytes()) != SINGLES_PROVENANCE_SHA:
        raise ValueError("Held single-component source/provenance differs")
    singles = runpy.run_path(str(SINGLES_AUTHOR))
    baseline_manifest = singles["BASELINE_MANIFEST"]
    if sha(baseline_manifest.read_bytes()) != singles["BASELINE_MANIFEST_SHA"]:
        raise ValueError("Held baseline manifest differs")
    v6 = singles["V6_AUTHOR"]
    if sha(v6.read_bytes()) != singles["V6_AUTHOR_SHA"]:
        raise ValueError("Held emitter differs")
    support = runpy.run_path(str(v6))
    components = {row["id"]: row for row in singles["mutations"]("r2")}
    single_records = {row["id"]: row for row in json.loads(SINGLES_PROVENANCE.read_bytes())["faults"]}
    original_runtime = support["RUNTIME"]
    original_program = support["runtime_program"]()
    expand = lambda body: re.sub(r"\bfunction\b", "function_index", support["expand_tasks"](body))
    original_component = expand(original_runtime)
    source_root = ROOT / "compounds/r3"
    files = {}
    receipt = {"revision": "r3-prospective-one-two-three-component-mixture", "status": "construction_not_model_difficulty_admission", "author_sha256": sha(Path(__file__).read_bytes()), "single_component_author_sha256": SINGLES_AUTHOR_SHA, "single_component_provenance_sha256": SINGLES_PROVENANCE_SHA, "baseline_manifest_sha256": singles["BASELINE_MANIFEST_SHA"], "v6_author_sha256": singles["V6_AUTHOR_SHA"], "model_calls": 0, "relationships": "Same component sets/transitions in all4languages; four emissions share one generator. Independent r2 starters are component validation and remain exact. This r3 definition predates all repair-primary calls.", "tasks": {}, "faults": []}
    old_engines = {language: support["emit_native"](original_program, language, "control_engine", "control_") for language in LANGUAGES}
    for task, full in COMPONENTS.items():
        task_row = {"components": full, "tier": TIERS[task], "main_subset": "main", "subsets": {}}
        for count in range(len(full) + 1):
            for subset in itertools.combinations(full, count):
                label = "gold" if not subset else "main" if len(subset) == len(full) else "remain-" + "--".join(subset)
                row = {"remaining_components": list(subset), "repaired_components": [component for component in full if component not in subset], "languages": {}}
                runtime = original_runtime
                abstract_edits = []
                for component in subset:
                    for old, new in components[component]["edits"]:
                        runtime = singles["replace_one"](runtime, old, new)
                        abstract_edits.append({"component": component, "old": old, "new": new, "expected_occurrences": 1})
                program = singles["replace_one"](original_program, original_component, expand(runtime))
                for language, extension in LANGUAGES.items():
                    original = (BASELINE / language / ("solution." + extension)).read_bytes()
                    reference = single_records[full[0]]["languages"][language]
                    if sha(original) != reference["reference_sha256"] or original.decode().count(old_engines[language]) != 1:
                        raise ValueError("Held native source/engine context differs")
                    if subset:
                        engine = support["emit_native"](program, language, "control_engine", "control_")
                        candidate = singles["replace_one"](original.decode(), old_engines[language], engine).encode()
                        path = source_root / task / label / language / ("solution." + extension)
                        files[path] = candidate
                    else:
                        candidate = original
                        path = BASELINE / language / ("solution." + extension)
                    diff = "".join(difflib.unified_diff(original.decode().splitlines(keepends=True), candidate.decode().splitlines(keepends=True), fromfile="held-reference/solution." + extension, tofile="candidate/solution." + extension, n=4))
                    record = {"starter": str(path), "reference": str(BASELINE / language / ("solution." + extension)), "candidate_sha256": sha(candidate), "reference_sha256": sha(original), "candidate_bytes": len(candidate), "reference_bytes": len(original), "runner_sha256": reference["runner_sha256"], "native_diff": diff}
                    if len(subset) == 1:
                        record["matches_held_single_component"] = sha(candidate) == single_records[subset[0]]["languages"][language]["candidate_sha256"]
                        if not record["matches_held_single_component"]:
                            raise ValueError("Singleton remnant differs from held r2 component")
                    row["languages"][language] = record
                task_row["subsets"][label] = row
                if label == "main":
                    receipt["faults"].append({"id": task, "tier": TIERS[task], "components": full, "mechanism": "Composition of the independently held transitions; components may mask one another until partial repair.", "abstract_edits": abstract_edits, "languages": row["languages"]})
        receipt["tasks"][task] = task_row
    files[source_root / "provenance.json"] = (json.dumps(receipt, indent=2) + "\n").encode()
    return files, receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    singles = runpy.run_path(str(SINGLES_AUTHOR))
    files, receipt = authored_files()
    for path, content in files.items():
        if args.check:
            if path.read_bytes() != content:
                raise ValueError("Compound generation differs: " + str(path))
        else:
            singles["write_new_or_exact"](path, content)
    print(json.dumps({"artifacts": len(files), "main_tasks": 6, "all_subsets": sum(len(row["subsets"]) for row in receipt["tasks"].values()), "native_modules": len(files) - 1, "action": "checked" if args.check else "authored", "no_specimen_execution": True}))


if __name__ == "__main__":
    main()
