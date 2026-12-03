"""Docker-only whole-stream fault construction QA; never an implementing-model run.

Retain failures/survivors without weakening the stream, bounds or semantic rule.
Only five SHA-pinned pure observable parsers are loaded from the held calculator;
the primary analyzer and control_observation are never imported or called.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import shutil
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from typing import Any

from langbench.execution.sandbox import DockerSandbox

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT.parents[1]
BASELINE = ROOT / "baseline"
IMAGE = "sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754"
CALCULATOR_SHA = "1b97149a6e8b68ec01f0a784224efc332bab62dc3aa34bda8aec45d7759e2fe2"
LANGUAGES = {"python": "py", "javascript": "mjs", "rust": "rs", "c": "h"}
BUILD = {"python": "true", "javascript": "true", "rust": "rustc --edition=2021 runner.rs -o program", "c": "gcc -std=c11 -O0 runner.c -o program"}
RUN = {"python": "python3 runner.py", "javascript": "node runner.mjs", "rust": "./program", "c": "./program"}
IR_REASONS = {"SIZE", "TOKEN", "HEADER", "LENGTH", "BINDER", "FUNCTION", "OPCODE", "OPERAND", "STACK", "STORAGE", "RESOURCE", "GUARD"}


def sha(content: bytes):
    return hashlib.sha256(content).hexdigest()


def parser():
    path = PROJECT / "scripts/control_analysis.py"
    content = path.read_bytes()
    if sha(content) != CALCULATOR_SHA:
        raise ValueError("Held calculator parser SHA differs")
    names = {"Observable", "observable", "case_observables", "effect_core", "fuel_termination_only"}
    nodes = [node for node in ast.parse(content).body if isinstance(node, (ast.ClassDef, ast.FunctionDef)) and node.name in names]
    if {node.name for node in nodes} != names:
        raise ValueError("Pure parser inventory differs")
    namespace = {"dataclass": dataclass, "Any": Any, "re": re}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), namespace)
    return SimpleNamespace(**{name: namespace[name] for name in names})


def classify(case, actual, parsed):
    expected = case["stdout"]
    mode = case["stdin"].split()[0]
    row = {**case, "actual": actual, "passed": actual == expected, "wellformed": False, "category": "missing_or_invalid"}
    if actual is None:
        return row
    if actual.startswith("IR_ERROR "):
        row["wellformed"] = actual.removeprefix("IR_ERROR ") in IR_REASONS
        row["category"] = "exact_match" if actual == expected else "ir_rejection"
        return row
    if expected.startswith("IR_ERROR "):
        try:
            parsed.case_observables(actual, mode)
            row.update(wellformed=True, category="expected_ir_error_disagreement")
        except (ValueError, IndexError):
            pass
        return row
    try:
        wanted = parsed.case_observables(expected, mode)
        observed = parsed.case_observables(actual, mode)
    except (ValueError, IndexError):
        return row
    if len(wanted) != len(observed):
        return row
    row["wellformed"] = True
    if mode in {"0", "1"}:
        row["category"] = "exact_match" if actual == expected else "legacy_disagreement"
    elif observed == wanted:
        row["category"] = "exact_match" if actual == expected else "canonical_only"
    else:
        effects = [(a, e) for a, e in zip(observed, wanted) if parsed.effect_core(a) != parsed.effect_core(e)]
        if any(not parsed.fuel_termination_only(a, e) for a, e in effects):
            row["category"] = "state_effect"
        elif effects:
            row["category"] = "fuel_termination_only"
        elif tuple(a.core for a in observed) != tuple(e.core for e in wanted):
            row["category"] = "identity_only"
        elif tuple(a.fuel for a in observed) != tuple(e.fuel for e in wanted):
            row["category"] = "fuel_only"
        else:
            row["category"] = "metadata_only"
    return row


def run_one(label, language, source, runner, cases, output, parsed, sanitized=False):
    sandbox = DockerSandbox(IMAGE, output_limit=1048576)
    source_name = "solution." + LANGUAGES[language]
    runner_name = "runner." + ("c" if language == "c" else LANGUAGES[language])
    build_command, run_command = BUILD[language], RUN[language]
    if sanitized:
        build_command = "gcc -std=c11 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer runner.c -o program"
        run_command = "ASAN_OPTIONS=detect_leaks=0 ./program"
    with TemporaryDirectory(prefix="langbench-v7-fault-") as temporary:
        workspace = Path(temporary) / "work"
        workspace.mkdir()
        shutil.copyfile(source, workspace / source_name)
        shutil.copyfile(runner, workspace / runner_name)
        build = sandbox.run(workspace, build_command, timeout=40)
        execution = None
        if build.status == "exited" and build.exit_code == 0:
            execution = sandbox.run(workspace, run_command, stdin="\n".join(case["stdin"] for case in cases) + "\n", timeout=30)
        lines = execution.stdout.splitlines() if execution else []
        normal = (build.status == "exited" and build.exit_code == 0 and execution is not None and execution.status == "exited" and execution.exit_code == 0 and len(lines) == len(cases))
        results = [classify(case, lines[index] if index < len(lines) else None, parsed) for index, case in enumerate(cases)]
        state = [row["id"] for row in results if row["category"] == "state_effect"]
        row = {"label": label, "language": language, "image": sandbox.image, "source": str(source), "source_sha256": sha(source.read_bytes()), "source_bytes": source.stat().st_size, "runner": str(runner), "runner_sha256": sha(runner.read_bytes()), "build_command": build_command, "run_command": run_command, "build": build.model_dump(mode="json"), "execution": execution.model_dump(mode="json") if execution else None, "complete_whole_stream": normal, "whole_stream_wellformed": normal and all(case["wellformed"] for case in results), "expected_cases": len(cases), "observed_lines": len(lines), "exact_passes": sum(case["passed"] for case in results), "strict_state_effect_case_ids": state if normal else [], "unconfirmed_state_effect_case_ids": state if not normal else [], "categories": {name: sum(case["category"] == name for case in results) for name in sorted({case["category"] for case in results})}, "cases": results, "output_limit": 1048576, "program_seconds": 30, "no_batching": True, "sanitized": sanitized}
    with (output / (label + "-" + language + ".json")).open("x") as stream:
        stream.write(json.dumps(row, indent=2) + "\n")
    print(json.dumps({key: row[key] for key in ("label", "language", "complete_whole_stream", "whole_stream_wellformed", "exact_passes", "categories")}), flush=True)
    return row


def main():
    args_parser = argparse.ArgumentParser(description=__doc__)
    args_parser.add_argument("--revision", default="r1")
    args_parser.add_argument("--output", type=Path, required=True)
    args_parser.add_argument("--candidate", action="append")
    args_parser.add_argument("--language", choices=tuple(LANGUAGES), action="append")
    args_parser.add_argument("--extra-cases", type=Path)
    args_parser.add_argument("--sanitized-c", action="store_true")
    args = args_parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    task_path = BASELINE / "evaluator/task.json"
    task = json.loads(task_path.read_bytes())
    cases = [{**case, "origin": origin} for key, origin in (("cases", "held_v6_hidden"), ("examples", "held_v6_public")) for case in task[key]]
    if len(task["cases"]) != 300 or len(task["examples"]) != 8:
        raise ValueError("Held existing population differs")
    if args.extra_cases:
        cases += json.loads(args.extra_cases.read_bytes())
    provenance = json.loads((ROOT / "faults/candidates" / args.revision / "provenance.json").read_bytes())
    parsed = parser()
    jobs = []
    for language, extension in LANGUAGES.items():
        if args.language and language not in args.language:
            continue
        runner = BASELINE / language / ("runner." + ("c" if language == "c" else extension))
        jobs.append(("gold", language, BASELINE / language / ("solution." + extension), runner))
        for fault in provenance["faults"]:
            if args.candidate and fault["id"] not in args.candidate:
                continue
            source = Path(fault["languages"][language]["starter"])
            if sha(source.read_bytes()) != fault["languages"][language]["candidate_sha256"]:
                raise ValueError("Candidate source differs")
            jobs.append((fault["id"], language, source, runner))
    rows = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(run_one, *job, cases, args.output, parsed, args.sanitized_c and job[1] == "c") for job in jobs]
        for future in as_completed(futures):
            rows.append(future.result())
    summaries = []
    for label in sorted({row["label"] for row in rows}):
        group = [row for row in rows if row["label"] == label]
        admitted = all(row["whole_stream_wellformed"] and bool(row["strict_state_effect_case_ids"]) for row in group)
        if label == "gold":
            admitted = all(row["complete_whole_stream"] and row["exact_passes"] == len(cases) for row in group)
        summaries.append({"label": label, "languages": [row["language"] for row in group], "construction_status": "observed_existing_stream_state_effect_kill" if admitted and label != "gold" else "gold_exact_pass" if admitted else "construction_blocked_or_unwitnessed", "strict_state_effect_kills": {row["language"]: len(row["strict_state_effect_case_ids"]) for row in group}, "whole_stream_wellformed": all(row["whole_stream_wellformed"] for row in group)})
    summary = {"purpose": "Prospective V7 construction, not model observations; every candidate including survivors retained", "created_at": datetime.now(timezone.utc).isoformat(), "image": IMAGE, "revision": args.revision, "hidden": 300, "public": 8, "extra_cases": len(cases) - 308, "task_sha256": sha(task_path.read_bytes()), "candidate_provenance_sha256": sha((ROOT / "faults/candidates" / args.revision / "provenance.json").read_bytes()), "verifier_sha256": sha(Path(__file__).read_bytes()), "calculator_parser_sha256": CALCULATOR_SHA, "no_specimen_host_execution": True, "no_model_calls": True, "no_case_selection_from_model_results": True, "normal_execution_required_for_state_witness": True, "summaries": summaries}
    with (args.output / "summary.json").open("x") as stream:
        stream.write(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
