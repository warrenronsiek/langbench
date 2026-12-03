"""Normally executing wrong-rule native mutants, never installed into gold."""
import argparse
import hashlib
import json
import runpy
import shutil
from pathlib import Path

from langbench.execution.sandbox import DockerSandbox

ROOT = Path(__file__).resolve().parents[1]
AUTHOR = ROOT.parent / "control_author.py"


def observation(line):
    tokens = line.split()
    position = 0

    def value():
        nonlocal position
        tag = tokens[position]
        position += 1
        if tag == "P":
            return (tag, value(), value())
        if tag == "U":
            return (tag,)
        if tag not in ("I", "B", "C", "R", "K"):
            raise ValueError(tag)
        number = int(tokens[position])
        position += 1
        return (tag, number)

    tag = tokens[position]
    position += 1
    if tag == "OK":
        result = (tag, value())
    elif tag == "ERROR":
        result = (tag, tokens[position])
        position += 1
    else:
        raise ValueError(tag)
    assert tokens[position] == "F"
    position += 2  # Fuel is deliberately excluded from semantic mutant evidence.
    assert tokens[position] == "T"
    count = int(tokens[position + 1])
    position += 2
    trace = tuple(value() for _ in range(count))
    assert tokens[position] == "H"
    count = int(tokens[position + 1])
    position += 2
    heap = []
    for _ in range(count):
        identity = int(tokens[position])
        position += 1
        heap.append((identity, value()))
    return (result, trace, tuple(heap))


def semantic_parts(line):
    if " RUN1 " in line:
        return [observation(part) for part in line.split(" RUN1 ", 1)[1].split(" RUN2 ")]
    if " RUN " in line:
        return [observation(line.split(" RUN ", 1)[1])]
    return [observation(line)]


def mutations():
    invoke = '''            if value_kinds[a] == 7:
                task_count = 0
                operand_count = 0
                local_count = 0
                push_task(7, value_first[a], b)'''
    return [
        {"id": "skip-after-on-transfer-exit", "runtime": [
            ("            push_task(7, a, b)\n            push_task(3, wind_after[wind], 0)", "            push_task(7, a, b)")
        ]},
        {"id": "skip-before-on-transfer-entry", "runtime": [
            ("            push_task(8, wind, a, b)\n            push_task(3, wind_before[wind], 0)", "            active_winds[active_count] = wind\n            active_count += 1\n            push_task(7, a, b)")
        ]},
        {"id": "v1-boxing-instead-of-all-assigned", "compiler": [
            ("if binding_assigned[binding] == 1:", "if binding_assigned[binding] == 1 and binding_captured[binding] == 1:")
        ]},
        {"id": "nonabortive-continuation-application", "runtime": [
            (invoke, "            if value_kinds[a] == 7:\n                result = b\n                push_result = 1")
        ]},
        {"id": "restored-transfer-uses-new-invocation-value", "runtime": [
            ("                task_b[index] = snapshot_b[source]", "                task_b[index] = snapshot_b[source]\n                if task_kind[index] == 7:\n                    task_b[index] = b")
        ]},
        {"id": "activate-wind-before-before-callback", "runtime": [
            ("            wind_count += 1\n            push_task(4, wind)", "            wind_count += 1\n            active_winds[active_count] = wind\n            active_count += 1\n            push_task(4, wind)"),
            ("            active_winds[active_count] = a\n            active_count += 1\n            push_task(5, a)", "            push_task(5, a)")
        ]},
        {"id": "reject-continuation-as-callcc-procedure", "runtime": [
            ("    if capture_procedure >= 0 and ir_error == 0 and language_error == 0:\n        if fuel == 0:", "    if capture_procedure >= 0 and ir_error == 0 and language_error == 0:\n        if value_kinds[capture_procedure] == 7:\n            language_error = 3\n        elif fuel == 0:")
        ]},
        {"id": "single-shot-continuations", "runtime": [
            ("k_count = 0\nwind_before = [0] * 1024", "k_count = 0\nk_used = [0] * 1024\nwind_before = [0] * 1024"),
            (invoke, "            if value_kinds[a] == 7:\n                if k_used[value_first[a]] == 1:\n                    language_error = 3\n                else:\n                    k_used[value_first[a]] = 1\n                    task_count = 0\n                    operand_count = 0\n                    local_count = 0\n                    push_task(7, value_first[a], b)")
        ]},
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--coverage-amendment", action="store_true")
    args = parser.parse_args()
    author = runpy.run_path(str(AUTHOR))
    runtime_function = author["runtime_program"]
    globals_ = runtime_function.__globals__
    template = globals_["RUNTIME"]
    compiler = author["compiler_program"]()
    baseline = (ROOT.parent / "baseline/python/solution.py").read_bytes()
    wrapper = author["WRAPPERS"]["python"].encode()
    emit = author["emit_native"]
    ordinary = baseline + b"\n" + emit(compiler, "python", "compile_control", "control_compile_").encode() + b"\n" + emit(runtime_function(), "python", "control_engine", "control_").encode() + wrapper
    assert ordinary == (ROOT / "python/reference/solution.py").read_bytes()
    cases = json.loads((ROOT / "qa/whole-inventory-packets.json").read_text())
    if args.coverage_amendment:
        cases += json.loads((ROOT / "qa/supplement-packets.json").read_text())
    sandbox = DockerSandbox("langbench-runtime:control-v6")
    rows = []
    for mutation in mutations():
        if args.coverage_amendment and mutation["id"] != "reject-continuation-as-callcc-procedure":
            continue
        native_template = template
        native_compiler = compiler
        anchors = []
        for owner in ("runtime", "compiler"):
            for old, new in mutation.get(owner, []):
                body = native_template if owner == "runtime" else native_compiler
                assert body.count(old) == 1, (mutation["id"], old, body.count(old))
                body = body.replace(old, new)
                if owner == "runtime":
                    native_template = body
                else:
                    native_compiler = body
                anchors.append({"owner": owner, "old": old, "new": new, "occurrences": 1})
        globals_["RUNTIME"] = native_template
        source = baseline + b"\n" + emit(native_compiler, "python", "compile_control", "control_compile_").encode() + b"\n" + emit(runtime_function(), "python", "control_engine", "control_").encode() + wrapper
        globals_["RUNTIME"] = template
        workspace = ROOT / "qa/mutants" / mutation["id"]
        workspace.mkdir(parents=True, exist_ok=True)
        (workspace / "solution.py").write_bytes(source)
        shutil.copyfile(ROOT / "python/runner.py", workspace / "runner.py")
        execution = sandbox.run(workspace, "PYTHONDONTWRITEBYTECODE=1 python3 runner.py", stdin="\n".join(case["stdin"] for case in cases) + "\n", timeout=30)
        lines = execution.stdout.splitlines()
        substantive = []
        differences = []
        for index, case in enumerate(cases):
            actual = lines[index] if index < len(lines) else None
            if actual != case["stdout"]:
                differences.append(case["id"])
                try:
                    if actual is not None and semantic_parts(actual) != semantic_parts(case["stdout"]):
                        substantive.append(case["id"])
                except (ValueError, IndexError, AssertionError):
                    pass
        row = {"id": mutation["id"], "source_sha256": hashlib.sha256(source).hexdigest(),
               "source_bytes": len(source), "anchors": anchors,
               "execution": execution.model_dump(mode="json"), "output_lines": len(lines),
               "cases": [{**case, "actual": lines[index] if index < len(lines) else None} for index, case in enumerate(cases)],
               "difference_case_ids": differences, "substantive_case_ids": substantive,
               "normally_executing": execution.status == "exited" and execution.exit_code == 0 and len(lines) == len(cases),
               "substantive_kill": bool(substantive)}
        if args.coverage_amendment:
            original = workspace / "evidence.json"
            row["original95_survival_evidence_sha256"] = hashlib.sha256(original.read_bytes()).hexdigest()
            row["coverage_amendment"] = "Root-approved PRECALL addition of all8 independently authored supplemental programs, preserving the original95 inputs unchanged"
        (workspace / ("coverage-amendment-evidence.json" if args.coverage_amendment else "evidence.json")).write_text(json.dumps(row, indent=2) + "\n")
        rows.append({key: value for key, value in row.items() if key not in ("execution", "cases")})
        print(mutation["id"], "normal", row["normally_executing"], "substantive", len(substantive), flush=True)
        assert row["normally_executing"], mutation["id"]
    (ROOT / "qa/mutants" / ("coverage-amendment-summary.json" if args.coverage_amendment else "summary.json")).write_text(json.dumps({"gold_sha256": hashlib.sha256(ordinary).hexdigest(),
        "image": sandbox.image, "scope": "Original95 source programs plus all8 independent supplements (103 program entries);10mode5+64legacy" if args.coverage_amendment else "All frozen95-source inventory mode2/3 packets +10mode5 +64unchangedlegacy cases",
        "substantive_definition": "Different result/source error, complete trace or heap; excludes IR-only/fuel/K/W/A-only differences",
        "mutants": rows}, indent=2) + "\n")


if __name__ == "__main__":
    main()
