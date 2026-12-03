"""Evaluator-only matched repair catalog assembly from exact held dependencies.

Grading is self-contained in this catalog. Regeneration reads hash-pinned external
baseline/fault/witness construction artifacts, archived once rather than duplicated
in every attempt's catalog archive. No specimen execution occurs in this author.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
BASELINE = PROJECT / "catalogs/runtime-v7/baseline"
BASELINE_MANIFEST = PROJECT / "results/control-v7-development/baseline-manifest.json"
FAULT_PROVENANCE = PROJECT / "catalogs/runtime-v7/compounds/r3/provenance.json"
FAULT_HOLD = PROJECT / "catalogs/runtime-v7/faults/qa/hold-r2-six-validated.json"
PACKETS = PROJECT / "results/control-v7-development/witnesses/packets-compound-draft1.json"
WITNESS_HOLD = PACKETS.with_name("hold-manifest.json")
PINS = {
    BASELINE_MANIFEST: "42f32e4162f21a909d281a0f0cb1c2dd9d3d065cc10118c46eb0a1acc2013950",
    FAULT_PROVENANCE: "0988707bd9bb096531b765b726d071334a25eec8bfc4889998e879a03b23f79b",
    FAULT_HOLD: "912da97f2c682dab8222fc50321b2da7d3ea62e02efc3f23f68f4e6edb16fd64",
    PACKETS: "e7065abfd078190d04d525fae7cd67e6915f14dd9d8b7063d87e46fd73229c01",
    WITNESS_HOLD: "8694307324b79287b24783ec40ffb141feb10d949267ee9435ba3e509099089e",
}
LANGUAGES = {"python": "py", "javascript": "mjs", "rust": "rs", "c": "h"}
BUILD = {"python": "python3 -m py_compile solution.py runner.py", "javascript": "node --check solution.mjs && node --check runner.mjs", "rust": "rustc --edition=2021 runner.rs -o program", "c": "gcc -std=c11 -O0 runner.c -o program"}
RUN = {"python": "python3 runner.py", "javascript": "node runner.mjs", "rust": "./program", "c": "./program"}
DOCUMENTS = ("API.md", "COMPILER_ABI.md", "VM_API.md", "CONTROL_API.md")
TASKS = {
    "snapshot-cell-alias": ("Repair resumed mutable bindings", "After a saved computation resumes, writes and later reads through retained bindings and closures can disagree. They must observe the shared mutable binding required by the API."),
    "snapshot-arena-lifetime": ("Repair saved computations after later captures", "An earlier saved computation must remain usable after resumption and another capture. Some such sequences currently change the arithmetic result."),
    "wind-activation-identity": ("Repair repeated dynamic extents", "Reusing callback procedures for distinct dynamic extents can omit exit and entry effects when saved control moves between activations. Every activation must obey the documented wind behavior."),
    "restored-transfer-payload": ("Repair values delivered after callback resumption", "A resumed callback can deliver its own invocation value where an already pending transfer's original value is required. The callback and the older transfer must retain their documented meanings."),
    "callback-extent-lifetime": ("Repair effects around an exiting callback", "Reentering a callback captured while leaving an extent can produce unexpected before or after effects. Preserve the documented dynamic extent of every callback."),
    "captured-transfer-administration": ("Repair saved callbacks during transfers", "Resuming a callback captured during a transfer can lose the remaining transfer behavior. A normal callback return must continue the pending work defined by the API."),
}
TOOLCHAIN = """# Fixed build, tools and execution environment

The editable solution is one UTF-8 module. The runner and documentation are fixed
during grading. Use only the standard library. The solution must not read/write
files, invoke other programs, access the network or install dependencies. Every
input line produces exactly one complete output line.

|Language|Installed version|Exact build|Exact run|
|---|---|---|---|
|Python|3.13.5|`python3 -m py_compile solution.py runner.py`|`python3 runner.py`|
|JavaScript|Node20.19.2, ECMAScript modules|`node --check solution.mjs && node --check runner.mjs`|`node runner.mjs`|
|Rust|rustc1.85.1, edition2021|`rustc --edition=2021 runner.rs -o program`|`./program`|
|C|GCC14.2.0, C11|`gcc -std=c11 -O0 runner.c -o program`|`./program`|

The immutable image is
`sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754`.
Every build/run takes place in a networkless Docker workspace with one CPU,
768MiB memory and a read-only container root. The public workspace is writable
through the supplied shell tool for source editing, builds and local test inputs.
The grading build deadline is40seconds and a complete grading execution receives
30seconds. Combined stdout/stderr capture is1,048,576 UTF-8 bytes; exceeding this
is an explicit output-limit outcome. Keep diagnostics off stdout. The final
solution may contain at most262,144 UTF-8 bytes.

Use the Docker-backed shell tool to inspect current public files, edit the
designated solution, compile, and run public or self-authored inputs. Only the
designated source is collected; grading reconstructs the fixed runner. Do not
change the runner or rely on extra files. The task contract and public examples
are in TASK.md and public-tests.json. Hidden checks are unavailable.
Available text tools include grep, sed and python3. Use grep for text searches;
rg is not installed in this image.

Each conversation allows up to60 model turns,1200seconds and720000 reported
tokens, subject to provider-default response output. A shell command receives
up to90seconds within remaining attempt time; each provider turn has the existing
120second deadline. Tool errors can be inspected and corrected within that budget.
Finish after the intended module is saved and checked. The final source receives
one hidden grade; there are no retries after that grade.
"""


def sha(content: bytes):
    return hashlib.sha256(content).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2) + "\n").encode()


def reverse_patch(candidate: str, patch: str) -> str:
    """Independently reverse an exact unified text diff, checking every native context."""
    source = candidate.splitlines(keepends=True)
    lines = patch.splitlines(keepends=True)
    result = []
    consumed = 0
    position = 2
    while position < len(lines):
        match = re.fullmatch(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@\n", lines[position])
        if match is None:
            raise ValueError("Invalid native diff context header")
        begin = int(match[3]) - 1
        if begin < consumed:
            raise ValueError("Overlapping native diff context")
        result.extend(source[consumed:begin])
        consumed = begin
        old_count = new_count = 0
        position += 1
        while position < len(lines) and not lines[position].startswith("@@ "):
            line = lines[position]
            mark, body = line[0], line[1:]
            if mark in " +":
                if consumed >= len(source) or source[consumed] != body:
                    raise ValueError("Native diff context differs")
                consumed += 1
                new_count += 1
            if mark in " -":
                result.append(body)
                old_count += 1
            if mark not in " +-":
                raise ValueError("Unknown native diff context record")
            position += 1
        if old_count != int(match[2] or 1) or new_count != int(match[4] or 1):
            raise ValueError("Native diff context length differs")
    result.extend(source[consumed:])
    return "".join(result)


def dependencies():
    for path, pin in PINS.items():
        if sha(path.read_bytes()) != pin:
            raise ValueError("Held generation dependency differs: " + str(path))
    return {"baseline": json.loads(BASELINE_MANIFEST.read_bytes()), "faults": json.loads(FAULT_PROVENANCE.read_bytes()), "packets": json.loads(PACKETS.read_bytes()), "witness_hold": json.loads(WITNESS_HOLD.read_bytes()), "original": json.loads((BASELINE / "evaluator/task.json").read_bytes())}


def contract(task_id, fresh):
    title, symptom = TASKS[task_id]
    example = next(c for c in fresh["public"] if c["stdin"].startswith("3 "))
    observation = example["stdout"].split(" RUN ", 1)[1]
    return f"""# {title}

Repair the supplied complete interpreter/compiler/VM module. Its behavior must
satisfy the existing public language, compiler and control contracts for every
bounded input. Preserve the current public interfaces and canonical output.
The module may contain multiple issues; the reported example is not exhaustive.

## Reported behavior

{symptom}

The reproducible public example `{example['id']}` must have this complete runtime
observation after its full canonical IR: `{observation}`. The complete input and
expected output are in public-tests.json. Neighboring examples also remain valid.

## Complete required behavior

Read API.md, COMPILER_ABI.md, VM_API.md and CONTROL_API.md together. These supplied
documents define the entire finite input domain, value/type/error rules, evaluation
order, fuel events, shared mutable stores, captured control, reentrant callbacks,
dynamic extent identities, canonical version1/version2 code and direct-IR safety.
They are the behavior to preserve and repair; no new language feature is requested.
The entire contract applies beyond the reported example.

Outer mode0 evaluates the original source language. Mode1 retains its exact
version1 compiler/VM output. Mode2 directly evaluates the extended language;
mode3 compiles it then runs the returned version2 IR with separate late inputs.
Mode4 executes supplied version2 IR without a source AST. Mode5 compiles once and
executes that same IR twice with separate inputs and completely fresh run state.
Preserve exact complete IR, result/error, remaining fuel, emissions, visible heap
and control metadata in the formats specified by those documents. Each line is
independent. Do not summarize, truncate, hash or special-case outputs, or replace
the IR execution path with source interpretation.

TOOLCHAIN.md specifies exact builds, Docker tools and limits. Only the designated
module is collected; the transport runner and documentation are fixed. Use only
the standard library. Save the repaired module and check it using the public
examples or inputs you construct. Public examples demonstrate required behavior
but do not exhaust the contract.
"""


def authored_files():
    dep = dependencies()
    if set(dep["packets"]["tasks"]) != set(TASKS) or len(dep["original"]["cases"]) != 300:
        raise ValueError("Held task population differs")
    baseline = {row["language"]: row for row in dep["baseline"]["languages"]}
    faults = {row["id"]: row for row in dep["faults"]["faults"]}
    files = {}
    for task_id, (title, _) in TASKS.items():
        fresh = dep["packets"]["tasks"][task_id]
        task = {"id": task_id, "title": title, "cases": dep["original"]["cases"] + fresh["hidden"], "examples": fresh["public"]}
        files[ROOT / task_id / "task.json"] = encoded(task)
        files[ROOT / task_id / "contract.md"] = contract(task_id, fresh).encode()
        mutation = faults[task_id]
        provenance = {"family": "One synthetic runtime family; six repairs with prospectively fixed1/1/2/2/3/3-component sets on the same working core, not independent application domains.", "tier": mutation["tier"], "original300": "Exact inherited V6 hidden Case dictionaries and order; includes64 old-mode regressions and fixed internal-CR runner case.", "fresh_hidden": 12, "public": 8, "witness_origins": "Independent hand derivations held before trusted oracle/native execution; compound case mixes reuse only preheld inputs/correct outputs. Original lexical-scope error/correction and invalid cached-prefix candidate preserved upstream.", "source_origins": "Reference exact held V6 baseline; starter exact r3 composition, fixed runner exact baseline. Same abstract component set in all4languages; no transport_probe or new feature scaffold. r2 singles remain component evidence and are not the compound main tasks.", "dependencies": {str(path.relative_to(PROJECT)): pin for path, pin in PINS.items()}, "baseline_archive": "langbench-control-v7-baseline-3a74ab8eec15ea7cdf26bb86", "external_validation": "Raw fault/witness and final fixture execution evidence is archived once separately; exact dependency/member hashes above define the regeneration closure. No raw execution histories are duplicated in this catalog.", "abstract_fault": {k: v for k, v in mutation.items() if k != "languages"}, "private_component_coverage": {k:v for k,v in fresh.items() if k not in {"hidden", "public"}}, "languages": {}}
        for language, extension in LANGUAGES.items():
            source_name = "solution." + extension
            runner_name = "runner." + ("c" if language == "c" else extension)
            correct = (BASELINE / language / source_name).read_bytes()
            wrong = (PROJECT / "catalogs/runtime-v7/compounds/r3" / task_id / "main" / language / source_name).read_bytes()
            runner = (BASELINE / language / runner_name).read_bytes()
            record = mutation["languages"][language]
            if sha(correct) != baseline[language]["source_sha256"] or sha(correct) != record["reference_sha256"] or sha(wrong) != record["candidate_sha256"] or sha(runner) != record["runner_sha256"]:
                raise ValueError("Held native bytes differ")
            if reverse_patch(wrong.decode(), record["native_diff"]).encode() != correct:
                raise ValueError("Reverse native patch does not restore exact gold")
            directory = ROOT / task_id / "variants" / language / "descriptive"
            files[directory / "variant.json"] = encoded({"task": task_id, "language": language, "naming": "descriptive", "source": source_name, "build": BUILD[language], "run": RUN[language]})
            files[directory / "reference" / source_name] = correct
            files[directory / "starter" / source_name] = wrong
            files[directory / "starter" / runner_name] = runner
            for document in DOCUMENTS:
                files[directory / "starter" / document] = (BASELINE / language / document).read_bytes()
            files[directory / "starter/TOOLCHAIN.md"] = TOOLCHAIN.encode()
            provenance["languages"][language] = {"reference_sha256": sha(correct), "starter_sha256": sha(wrong), "runner_sha256": sha(runner), "reference_bytes": len(correct), "starter_bytes": len(wrong), "native_diff": record["native_diff"], "reverse_diff_exact_gold": True}
        files[ROOT / task_id / "provenance.json"] = encoded(provenance)
    validate_generated(files)
    return files


def validate_generated(files):
    dep = dependencies()
    inherited = dep["original"]["cases"]
    for task_id in TASKS:
        task = json.loads(files[ROOT / task_id / "task.json"])
        if task["cases"][:300] != inherited or len(task["cases"]) != 312 or len(task["examples"]) != 8:
            raise ValueError("Exact inherited/fresh population differs")
        hidden = {c["stdin"] for c in task["cases"]}
        public = {c["stdin"] for c in task["examples"]}
        if len(hidden) != 312 or len(public) != 8 or hidden & public:
            raise ValueError("Input population duplicate/overlap")
        for language, extension in LANGUAGES.items():
            directory = ROOT / task_id / "variants" / language / "descriptive"
            names = {str(p.relative_to(directory / "starter")) for p in files if p.is_relative_to(directory / "starter")}
            if names != {*DOCUMENTS, "TOOLCHAIN.md", "solution." + extension, "runner." + ("c" if language == "c" else extension)}:
                raise ValueError("Public starter inventory differs")
            for path, content in files.items():
                if path.is_relative_to(directory / "starter") and (b"transport_probe" in content or b"source-edits" in content or b"structured exact edits" in content):
                    raise ValueError("Wrong instrument/helper entered public context")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    files = authored_files()
    for path, content in files.items():
        if args.check:
            if path.read_bytes() != content:
                raise ValueError("Catalog regeneration differs: " + str(path))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
    print(json.dumps({"artifacts": len(files), "tasks": 6, "variants": 24, "hidden_per_task": 312, "public_per_task": 8, "action": "checked" if args.check else "authored"}))


if __name__ == "__main__":
    main()
