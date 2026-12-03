"""Author new Docker-shell engineering controls; never execute a specimen."""

import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "catalogs/shell-controls-v1"
BASELINE = ROOT / "catalogs/runtime-v7/baseline"
DEVELOPMENT = ROOT / "results/control-v7-development"
IMAGE = "sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754"
BASELINE_PROVENANCE_SHA256 = "fc1c6fb9faf8eca379e498e51ead6c6233d4ea80006c91f403f76ac21237138d"
AUTHORED_AT_UTC = "2026-11-01T05:32:02Z"
LANGUAGES = {"python": "py", "javascript": "mjs", "rust": "rs", "c": "h"}
STUBS = {
    "python": "\n\ndef transport_probe(value):\n    return value\n",
    "javascript": "\n\nexport function transport_probe(value) {\n    return value;\n}\n",
    "rust": "\n\npub fn transport_probe(value: i64) -> i64 {\n    value\n}\n",
    "c": "\n\nstatic long long transport_probe(long long value) {\n    return value;\n}\n",
}
REFERENCES = {
    "python": "\n\ndef transport_probe(value):\n    return value + 1\n",
    "javascript": "\n\nexport function transport_probe(value) {\n    return value + 1;\n}\n",
    "rust": "\n\npub fn transport_probe(value: i64) -> i64 {\n    value + 1\n}\n",
    "c": "\n\nstatic long long transport_probe(long long value) {\n    return value + 1;\n}\n",
}

CONTRACT = """# Increment one integer in the supplied module

The supplied module is a working interpreter, compiler and virtual machine.
Implement `transport_probe(value)` so it returns the integer `value + 1`.
The fixed runner calls this operation for input `6 value`; it prints that integer
as one decimal output line. Inputs satisfy -1000000 <= value <= 1000000.
Preserve all existing behavior in modes0 through5. Input lines remain independent.
No other language, compiler, VM or control-state behavior needs to change.

Use the supplied `langbench_shell` tool to read the source, edit the designated
solution file, build or syntax-check it, and execute the fixed runner on public
inputs. The source begins as a correct working module plus the small identity
implementation of this operation. Read `TOOLCHAIN.md` for filenames and commands.
Only the designated solution module is editable; the runner and documents remain
fixed during grading. Keep standard-library dependencies and the documented APIs.
The final solution must preserve the working module and implement the increment.
"""

TOOLCHAIN = f"""# Docker shell workspace

You have one tool: `langbench_shell`, with string arguments `command` and `stdin`.
It runs shell commands in `/work` inside the supplied networkless Docker runtime.
Use it to inspect files, edit the designated solution, build or syntax-check, and
run public tests. Read the module and leave the repaired source in that file.
Leave the repaired source in the designated file and report the checks you ran.

Native execution tools, MCP connectors, skills, host files and host commands are
not available. Do not attempt an alternate tool route. The shell is the provided
Docker tool, not a host shell. Use standard-library facilities; do not install
dependencies. The runner and public documents are read-only task inputs.

|Language|Editable module|Build or syntax check|Run|
|---|---|---|---|
|Python3.13.5|`solution.py`|`python3 -m py_compile solution.py runner.py`|`python3 runner.py`|
|Node20.19.2, ES modules|`solution.mjs`|`node --check solution.mjs && node --check runner.mjs`|`node runner.mjs`|
|Rust1.85.1, edition2021|`solution.rs`|`rustc --edition=2021 runner.rs -o program`|`./program`|
|GCC14.2.0, C11|`solution.h`|`gcc -std=c11 -O0 runner.c -o program`|`./program`|

`public-tests.json` contains the three public input/output examples. Pass each
example's `stdin` string to the run command and compare the complete output.
For example, mode6 input `6 41` produces `42`. Send input through the tool's
`stdin` argument or ordinary shell redirection. The fixed runner accepts a stream
of input lines and emits one output line per input line. Keep diagnostics off stdout.

Image: `{IMAGE}`. The runtime has one CPU,768MiB memory, no network and a read-only
container root; `/work` and `/tmp` are writable for editing and compilation. Each
tool command has at most90seconds, subject to the remaining conversation budget.
The evaluator uses40seconds for build and30seconds for the complete grading
stream. Combined stdout/stderr capture is1048576bytes. The editable UTF-8 module
must not exceed262144bytes. Do not write files or invoke subprocesses from the
solution itself. The conversation permits up to60model turns and1200seconds.
"""

CONFIG = """# Proposed only; not frozen, registered or called before root review.
name = "shell-controls-v1"
interaction = "agentic-shell"
repetitions = 1
parallelism = 4
seed = 20261101
variants = [
  "large-baseline/c/descriptive",
  "large-baseline/javascript/descriptive",
  "large-baseline/python/descriptive",
  "large-baseline/rust/descriptive",
]

[models.terra]
provider = "codex"
model = "gpt-6.1-terra"
reasoning_effort = "medium"
codex = {version = "codex-cli 0.162.1", sha256 = "74c6a6d263f40d65f99c27a815275f5b4ed0bcc2baecc396b4cf3255498bdfc0"}

[models.luna]
provider = "codex"
model = "gpt-6-luna"
reasoning_effort = "medium"
codex = {version = "codex-cli 0.162.1", sha256 = "74c6a6d263f40d65f99c27a815275f5b4ed0bcc2baecc396b4cf3255498bdfc0"}

[budget]
max_turns = 60
max_output_tokens = "provider-default"
max_reported_tokens = 720000
max_seconds = 1200
tool_seconds = 90
runtime_output_bytes = 1048576
program_seconds = 30
"""


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2) + "\n").encode()


def replace_once(text, before, after):
    assert text.count(before) == 1, before
    return text.replace(before, after, 1)


def runner(language, original):
    if language == "python":
        text = replace_once(original, "run_control_ir\n", "run_control_ir, transport_probe\n")
        return replace_once(text, '    if mode == "0":', '    if mode == "6":\n        print(transport_probe(int(rest)))\n    elif mode == "0":')
    if language == "javascript":
        text = replace_once(original, 'run_control_ir} from "./solution.mjs";', 'run_control_ir, transport_probe} from "./solution.mjs";')
        return replace_once(text, '    if(mode==="0")', '    if(mode==="6") console.log(transport_probe(Number(rest)));\n    else if(mode==="0")')
    if language == "rust":
        return replace_once(original, '        if mode == "0"', '        if mode == "6" { println!("{}", solution::transport_probe(rest.parse::<i64>().unwrap())); }\n        else if mode == "0"')
    return replace_once(original, "        if (line[0] == '0') puts(solve(rest));", "        if (line[0] == '6') printf(\"%lld\\n\", transport_probe(strtoll(rest, NULL, 10)));\n        else if (line[0] == '0') puts(solve(rest));")


def probe(identity, value):
    return {"id": identity, "kind": "feature", "requirement": "increment-one-integer", "stdin": f"6 {value}", "stdout": str(value + 1)}


def authored_files():
    baseline_provenance = BASELINE / "provenance.json"
    assert sha256(baseline_provenance.read_bytes()) == BASELINE_PROVENANCE_SHA256
    origins = json.loads(baseline_provenance.read_bytes())["copied_inputs"]
    task_path = BASELINE / "evaluator/task.json"
    old = json.loads(task_path.read_bytes())
    assert len(old["cases"]) == 300 and sha256(task_path.read_bytes()) == "8b1371337000c9e08e24f59f92442c7a410b9dd9a6e23216fdb3f611f3982434"
    cases = [dict(case, id="old-" + case["id"], kind="regression") for case in old["cases"]]
    cases += [probe(f"increment-{i:02}", x) for i, x in enumerate((-1000000, -999, -37, 0, 1, 17, 999999, 1000000))]
    examples = [dict(old["examples"][0], id="public-old-mode", kind="regression"), probe("public-positive", 41), probe("public-negative", -1)]
    family = CATALOG / "large-baseline"
    files = {family / "task.json": encoded({"id": "large-baseline", "title": "Increment one integer with the Docker shell", "cases": cases, "examples": examples}), family / "contract.md": CONTRACT.encode()}
    provenance = {"authored_at_utc": AUTHORED_AT_UTC, "status": "Prepared for root review; not registered or called", "baseline": str(BASELINE.relative_to(ROOT)), "baseline_provenance_sha256": BASELINE_PROVENANCE_SHA256,
                  "image": IMAGE, "control": "transport_probe(value) returns value+1 through fixed runner mode6", "old_hidden_regressions": 300, "new_probe_cases": 8, "public_examples": 3,
                  "old_case_transformations": "ID prefix old- and kind regression only; every old stdin/stdout/requirement remains exact", "module_transformations": "Exact working baseline bytes, then LF separators and one transport_probe definition. No old function body changed.",
                  "runner_transformations": "Add probe import for Python/JavaScript and mode6 dispatch before existing0..5 branches. Old branch bodies, raw mode4 framing and C terminal-LF/CR handling remain exact.",
                  "document_transformations": "Copy existing API/COMPILER_ABI/VM_API/CONTROL_API documents exactly. Replace historical TASK/TOOLCHAIN with the new agentic-shell contract only in this fresh catalog.",
                  "execution": "Author reads/hashes/writes specimen data only. All specimen execution is DockerSandbox with the pinned image.", "model_calls": 0, "nexus_writes": 0, "languages": {}, "source_inputs": {}}
    for language, extension in LANGUAGES.items():
        source = f"solution.{extension}"
        runner_name = "runner." + ("c" if language == "c" else extension)
        names = [f"{language}/{source}", f"{language}/{runner_name}", *(f"{language}/{doc}" for doc in ("API.md", "COMPILER_ABI.md", "VM_API.md", "CONTROL_API.md")), f"evaluator/variants/{language}/variant.json"]
        for name in names:
            data = (BASELINE / name).read_bytes(); expected = origins[name]
            assert sha256(data) == expected["sha256"] and len(data) == expected["bytes"], name
            provenance["source_inputs"][name] = {"sha256": sha256(data), "bytes": len(data)}
        module = (BASELINE / language / source).read_bytes()
        assert b"transport_probe" not in module
        directory = family / "variants" / language / "descriptive"
        variant = json.loads((BASELINE / "evaluator/variants" / language / "variant.json").read_bytes())
        variant["task"] = "large-baseline"
        if language == "python": variant["build"] = "python3 -m py_compile solution.py runner.py"
        elif language == "javascript": variant["build"] = "node --check solution.mjs && node --check runner.mjs"
        files[directory / "variant.json"] = encoded(variant)
        files[directory / "starter" / source] = module + STUBS[language].encode()
        files[directory / "reference" / source] = module + REFERENCES[language].encode()
        original_runner = (BASELINE / language / runner_name).read_text()
        files[directory / "starter" / runner_name] = runner(language, original_runner).encode()
        for document in ("API.md", "COMPILER_ABI.md", "VM_API.md", "CONTROL_API.md"):
            files[directory / "starter" / document] = (BASELINE / language / document).read_bytes()
        files[directory / "starter/TOOLCHAIN.md"] = TOOLCHAIN.encode()
        provenance["languages"][language] = {"baseline_bytes": len(module), "baseline_sha256": sha256(module), "starter_bytes": len(files[directory / "starter" / source]), "reference_bytes": len(files[directory / "reference" / source]), "runner_sha256": sha256(files[directory / "starter" / runner_name]), "source_limit_bytes": 262144}
        assert max(provenance["languages"][language][k] for k in ("starter_bytes", "reference_bytes")) <= 262144
    provenance["source_inputs"]["evaluator/task.json"] = {"sha256": sha256(task_path.read_bytes()), "bytes": task_path.stat().st_size}
    files[CATALOG / "provenance.json"] = encoded(provenance)
    files[DEVELOPMENT / "shell-controls-config.toml"] = CONFIG.encode()
    metric = {"status": "Proposal for root review; not a published metric", "name": "shell-engineering-gate", "population": "Exactly8 scheduled conversations:4languages xTerra/Luna medium x1repetition; no retries or exclusions", "interaction": "agentic-shell", "admission_requirements": {"recorded_terminal_outcomes": 8, "correct_complete_hidden_grades": 8, "hidden_cases_per_attempt": 308, "old_regressions_per_attempt": 300, "probe_cases_per_attempt": 8, "public_examples_per_attempt": 3, "attempts_with_actual_source_read_trace": 8, "attempts_with_actual_source_edit_trace": 8, "attempts_with_successful_build_or_syntax_check_trace": 8, "attempts_with_successful_fixed_runner_execution_trace": 8, "attempts_with_final_source_changed_from_starter": 8, "operational_or_tool_route_failures": 0, "outer_retries": 0},
              "tool_evidence": "Retain tools.json, normalized turns, provider RPC/tool trace, initial/final source hashes, command/stdin and returned stdout/stderr/status. Review actual command/source evidence for read/edit/build/run stages; command spelling alone does not certify execution. Stages can share a command only when complete trace evidence demonstrates each stage. An identity/no-op final source is not accepted. Successful required tool stages must normally exit0.",
              "failure_accounting": "Keep every scheduled slot. Provider/infrastructure/submission/refusal/truncation and native/MCP/unknown-tool routing outcomes reject admission; do not retry or silently drop them. Ordinary interim test/build failures remain disclosed and are distinguished from tool-transport failure; final required build/run and all hidden grades must pass.", "usage": "Known reported tokens are lower bounds; complete native tokens and allocated subscriptionUSD stay null when unavailable, never invented zero.", "interpretation": "Engineering prerequisite for the existing agentic Docker shell only, not semantic task difficulty, language ranking or an independent task sample. All8 modules share the same prior control runtime and all8 edits implement the same trivial increment.", "freeze_requirement": "Root must review concrete catalog, Docker QA, config and this proposal before any freeze, registration or model call."}
    files[DEVELOPMENT / "shell-controls-metric-proposal.json"] = encoded(metric)
    files[CATALOG / "output-hashes.json"] = encoded({str(path.relative_to(ROOT)): {"sha256": sha256(data), "bytes": len(data)} for path, data in sorted(files.items())})
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.add_argument("--check", action="store_true"); args = parser.parse_args()
    for path, data in authored_files().items():
        if args.check: assert path.is_file() and path.read_bytes() == data, path
        else: path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(data)
    print("Checked" if args.check else "Authored", "shell-controls-v1; no specimen/model/Nexus execution")


if __name__ == "__main__":
    main()
