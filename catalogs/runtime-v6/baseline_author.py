"""Mechanically package the frozen V5 interpreter, compiler, and public VM.

This authoring artifact does not execute specimen code. All specimen QA uses
DockerSandbox. Catalog authoring artifacts are exempt from harness style rules.
"""

import argparse
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
V5 = ROOT.parent / "compiler-v5"
BASELINE = ROOT / "baseline"
AUTHORED_AT = "2026-11-01T00:44:48Z"
LANGUAGES = {"python": "py", "javascript": "mjs", "rust": "rs", "c": "h"}
SOURCE_PINS = {
    "closure-cells/task.json": {
        "sha256": "7024a9d1ba5af2711db2ddd1be0108af4d3bddbc1ced255eb673436af030cce2",
        "bytes": 37096
    },
    "closure-cells/variants/python/descriptive/reference/solution.py": {
        "sha256": "ed7003a814ec9d3b2d8217387ea74758412185c1fc48c2a49366abace43a6813",
        "bytes": 26704
    },
    "public-vm/python/vm.py": {
        "sha256": "29e8565b614dea7e4569774161f28fb1440d5ee709b3d417dc4b136411509472",
        "bytes": 29669
    },
    "closure-cells/variants/python/descriptive/variant.json": {
        "sha256": "da2d366b02ca807e548243e6d48cbb2d7fb1e7e18242a1fd283d496d589ebe89",
        "bytes": 153
    },
    "closure-cells/variants/python/descriptive/starter/runner.py": {
        "sha256": "156bc7d675535b02542890614a3955953d19ef156241f9f18e0e88790f0568b0",
        "bytes": 317
    },
    "closure-cells/variants/python/descriptive/starter/API.md": {
        "sha256": "8334cf850dbdc7d363a2dd514737232f1e15b54beb323bdcb83b7c43f75d0d41",
        "bytes": 6193
    },
    "closure-cells/variants/python/descriptive/starter/COMPILER_ABI.md": {
        "sha256": "4417389e20012e9303fc3704265b0955eae164ad2f442db708a1bcfa905b8a55",
        "bytes": 10346
    },
    "closure-cells/variants/python/descriptive/starter/VM_API.md": {
        "sha256": "860f5cc6dd02faf7e020f7103f474aa9cf6dc150cad89be7d7042dc4bd07a7c4",
        "bytes": 5432
    },
    "closure-cells/variants/javascript/descriptive/reference/solution.mjs": {
        "sha256": "39449a2b8f33ec65b0f81ec421ca9183a74991b78752ffe06a5a278de15ef6bf",
        "bytes": 43941
    },
    "public-vm/javascript/vm.mjs": {
        "sha256": "c9b312e351d713156a730c6b2143cb380fabf0e5a0c9ec8e71f23d01942316c4",
        "bytes": 65830
    },
    "closure-cells/variants/javascript/descriptive/variant.json": {
        "sha256": "df3e3bda559aa969f67c20d67920a961a9068e06859c7490f03025170bfba3a7",
        "bytes": 156
    },
    "closure-cells/variants/javascript/descriptive/starter/runner.mjs": {
        "sha256": "ec34102e51ea2808d9f849a318aa039b82fc132a04e81f85f46eb4ea4a18b9bf",
        "bytes": 409
    },
    "closure-cells/variants/javascript/descriptive/starter/API.md": {
        "sha256": "8334cf850dbdc7d363a2dd514737232f1e15b54beb323bdcb83b7c43f75d0d41",
        "bytes": 6193
    },
    "closure-cells/variants/javascript/descriptive/starter/COMPILER_ABI.md": {
        "sha256": "4417389e20012e9303fc3704265b0955eae164ad2f442db708a1bcfa905b8a55",
        "bytes": 10346
    },
    "closure-cells/variants/javascript/descriptive/starter/VM_API.md": {
        "sha256": "860f5cc6dd02faf7e020f7103f474aa9cf6dc150cad89be7d7042dc4bd07a7c4",
        "bytes": 5432
    },
    "closure-cells/variants/rust/descriptive/reference/solution.rs": {
        "sha256": "4c31708adbf5435b61054c74f5879ce065c87e4b20ceb1de337c44bba8bb7165",
        "bytes": 48320
    },
    "public-vm/rust/vm.rs": {
        "sha256": "5a20cb2f53e19748f195bcc2242ea43f5ac08d305bd27fd1081206bc132b2895",
        "bytes": 68922
    },
    "closure-cells/variants/rust/descriptive/variant.json": {
        "sha256": "e255c2921f4f3381fea59d87d5935e5e06b00d72bd4cdc0bef2b885ac2b5f652",
        "bytes": 184
    },
    "closure-cells/variants/rust/descriptive/starter/runner.rs": {
        "sha256": "155fe5974d7280ecd2dd7491fb7d299eefddb2026341928370ed92196e37bdcb",
        "bytes": 335
    },
    "closure-cells/variants/rust/descriptive/starter/API.md": {
        "sha256": "8334cf850dbdc7d363a2dd514737232f1e15b54beb323bdcb83b7c43f75d0d41",
        "bytes": 6193
    },
    "closure-cells/variants/rust/descriptive/starter/COMPILER_ABI.md": {
        "sha256": "4417389e20012e9303fc3704265b0955eae164ad2f442db708a1bcfa905b8a55",
        "bytes": 10346
    },
    "closure-cells/variants/rust/descriptive/starter/VM_API.md": {
        "sha256": "860f5cc6dd02faf7e020f7103f474aa9cf6dc150cad89be7d7042dc4bd07a7c4",
        "bytes": 5432
    },
    "closure-cells/variants/c/descriptive/reference/solution.h": {
        "sha256": "5799820fbcf23e901c040462257b7a829170f45e8d3bcc6706c40043017b6364",
        "bytes": 44615
    },
    "public-vm/c/vm.h": {
        "sha256": "60249c4fcff26d27d49aab33c23ae14637bdb02a6f4b6b6dd947082e7faa3e21",
        "bytes": 66948
    },
    "closure-cells/variants/c/descriptive/variant.json": {
        "sha256": "99dd942beaf7b3b423794a86f0fef037e1f8beaa8bcf7281ebb9841c20e5bcaf",
        "bytes": 175
    },
    "closure-cells/variants/c/descriptive/starter/runner.c": {
        "sha256": "46cd3c5edd331df07a524cce43389f3e61d9cf9f10cf37f7d406808bc39a2590",
        "bytes": 356
    },
    "closure-cells/variants/c/descriptive/starter/API.md": {
        "sha256": "8334cf850dbdc7d363a2dd514737232f1e15b54beb323bdcb83b7c43f75d0d41",
        "bytes": 6193
    },
    "closure-cells/variants/c/descriptive/starter/COMPILER_ABI.md": {
        "sha256": "4417389e20012e9303fc3704265b0955eae164ad2f442db708a1bcfa905b8a55",
        "bytes": 10346
    },
    "closure-cells/variants/c/descriptive/starter/VM_API.md": {
        "sha256": "860f5cc6dd02faf7e020f7103f474aa9cf6dc150cad89be7d7042dc4bd07a7c4",
        "bytes": 5432
    }
}

README = """# Mechanical three-entry-point baseline

This baseline packages existing V5 closure-cells behavior. The author received a
mechanical assembly request containing no future feature and was instructed not
to read future feature material. No model calls or Nexus writes were made.

Each language has one editable `solution` module containing the existing `solve`,
`compile_program`, and public `run_ir` entry points (`vm_run_ir` in C). Its bytes
are exactly the V5 descriptive reference, one LF, and the matching V5 public VM.
No existing function body, helper, algorithm, declaration, or identifier changes.
The separate C helper prefixes already avoid collisions. Repeated C includes are
retained. Source bodies stay readable and retain their existing formatting.

The fixed runner preserves the existing mode0/mode1 dispatch and sentinel handling.
Only its module wiring changes: Python/JavaScript import all three functions from
solution; Rust removes `mod vm` and resolves `run_ir` through solution; C removes
the separate vm include. The three API documents are exact V5 copies. The three
public tests retain only V5 examples, with no hidden cases in the public packet.
`manifest.json` retains the old V5 build/run metadata for evaluator convenience.

`public-packets/LANGUAGE.json` uses the existing SourcePacket JSON shape and includes
only the solution, fixed runner, three API documents, and public tests. It does not
contain a new task/change request. Its exact byte count is reported in provenance;
this measures this recorded inventory only, excluding instructions, host context,
provider framing, and any later request. No token or billing estimate is invented.

Run `uv run python catalogs/runtime-v6/baseline_author.py` to regenerate authored
bytes and refresh the complete evidence hash inventory. Run the same command with
`--check` to compare all deterministic outputs and every retained evidence hash.
QA execution evidence is captured observation data, not regenerated timing data;
the check verifies its exact retained bytes through `output-hashes.json`.

Run `uv run python catalogs/runtime-v6/baseline/qa/verify.py` for Docker-only QA.
The retained V5 input snapshot includes all source, runners, metadata, API documents,
and the evaluator-only case record. The 64 hidden and three public inputs are run
through both original and assembled source, plus all 67 inputs through each old
mode separately. Full stdout, input, build/process records, per-case grades,
canonical IR, and complete observable comparisons are retained under `qa/`.
The files in `qa/` and all provenance are evaluator-only, outside public packets.
"""


QA_SCRIPT = r'''"""Evaluator-only exact packaging QA. Execute all specimens only in DockerSandbox."""

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from langbench.execution.sandbox import DockerSandbox


BASELINE = Path(__file__).resolve().parents[1]
QA = BASELINE / "qa"
INPUTS = QA / "source-inputs"
LANGUAGES = {"python": "py", "javascript": "mjs", "rust": "rs", "c": "h"}


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def checked_process(result):
    return result.status == "exited" and result.exit_code == 0


def main():
    task = json.loads((INPUTS / "closure-cells/task.json").read_text())
    cases = task["cases"] + task["examples"]
    assert len(task["cases"]) == 64 and len(task["examples"]) == 3
    rows = []
    programs = [case["stdin"].split(" ", 1)[1] for case in cases]
    packets = [case["stdin"] for case in cases]
    packets += ["0 " + program for program in programs]
    packets += ["1 " + program for program in programs]
    stdin = "\n".join(packets) + "\n"
    (QA / "all-inputs.txt").write_text(stdin)
    (QA / "fixture-expected-outputs.txt").write_text(
        "\n".join(case["stdout"] for case in cases) + "\n"
    )
    sandbox = DockerSandbox("langbench-runtime:pilot")
    all_language_outputs = None
    for language, extension in LANGUAGES.items():
        origin = INPUTS / "closure-cells/variants" / language / "descriptive"
        manifest = json.loads((origin / "variant.json").read_text())
        source_name = "solution." + extension
        runner_name = "runner." + ("c" if language == "c" else extension)
        observations = {}
        for packaging in ("original", "assembled"):
            with TemporaryDirectory(prefix="langbench-mechanical-qa-") as temporary:
                workspace = Path(temporary) / "work"
                workspace.mkdir()
                if packaging == "original":
                    shutil.copyfile(origin / "reference" / source_name, workspace / source_name)
                    shutil.copyfile(origin / "starter" / runner_name, workspace / runner_name)
                    shutil.copyfile(INPUTS / "public-vm" / language / ("vm." + extension),
                                    workspace / ("vm." + extension))
                else:
                    shutil.copyfile(BASELINE / language / source_name, workspace / source_name)
                    shutil.copyfile(BASELINE / language / runner_name, workspace / runner_name)
                build = sandbox.run(workspace, manifest["build"] or "true", timeout=40)
                execution = None
                if checked_process(build):
                    execution = sandbox.run(workspace, manifest["run"], stdin=stdin, timeout=20)
                observed = {
                    "build": build.model_dump(mode="json"),
                    "execution": None if execution is None else execution.model_dump(mode="json"),
                    "workspace_sources": {
                        path.name: {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                                    "bytes": path.stat().st_size}
                        for path in sorted(workspace.iterdir())
                        if path.name != "program"
                    },
                }
                observations[packaging] = observed
                write_json(QA / (language + "-" + packaging + "-process.json"), observed)
                if execution is not None:
                    (QA / (language + "-" + packaging + ".stdout")).write_text(execution.stdout)
                assert checked_process(build), (language, packaging, build)
                assert execution is not None and checked_process(execution), (language, packaging, execution)
                assert len(execution.stdout.splitlines()) == 3 * len(cases), (language, packaging)
        original = observations["original"]["execution"]["stdout"]
        assembled = observations["assembled"]["execution"]["stdout"]
        assert assembled == original, (language, "complete stdout mismatch")
        assert all_language_outputs is None or assembled == all_language_outputs, language
        all_language_outputs = assembled
        actual = assembled.splitlines()
        grades = []
        for index, case in enumerate(cases):
            expected = case["stdout"]
            observable = expected.split(" RUN ", 1)[-1]
            mode0 = actual[len(cases) + index]
            mode1 = actual[2 * len(cases) + index]
            assert actual[index] == expected, (language, case["id"], "fixture")
            assert mode0 == observable, (language, case["id"], "legacy observables")
            assert mode1.startswith("IR ") and " RUN " in mode1, (language, case["id"], "IR")
            assert mode1.split(" RUN ", 1)[1] == observable, (language, case["id"], "compiled observables")
            if case["stdin"].startswith("1 "):
                assert mode1 == expected, (language, case["id"], "canonical IR")
            grades.append({
                **case,
                "actual_fixture": actual[index],
                "fixture_passed": actual[index] == expected,
                "mode0_full_observables": mode0,
                "mode1_full_canonical_ir_and_observables": mode1,
                "mode0_expected_observables_passed": mode0 == observable,
                "mode1_expected_observables_passed": mode1.split(" RUN ", 1)[1] == observable,
                "mode1_original_exact_bytes_passed": True,
                "mode1_fixture_canonical_ir_expected": case["stdin"].startswith("1 "),
            })
        write_json(QA / (language + "-grades.json"), {
            "language": language,
            "hidden_case_count": 64,
            "public_case_count": 3,
            "complete_original_and_assembled_stdout_equal": assembled == original,
            "cases": grades,
        })
        rows.append({"language": language, "fixture_passed": len(cases),
                     "mode0_observable_passed": len(cases),
                     "mode1_observable_and_differential_passed": len(cases),
                     "fixture_canonical_ir_passed": sum(case["stdin"].startswith("1 ") for case in cases),
                     "exact_stdout_sha256": hashlib.sha256(assembled.encode()).hexdigest()})
        print("PASS", language, "67 fixtures + 67 mode0 + 67 mode1; complete original/assembled bytes equal", flush=True)
    write_json(QA / "verification.json", {
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "Mechanical assembly equivalence only; no new language behavior",
        "container_image": sandbox.image,
        "specimen_execution": "DockerSandbox('langbench-runtime:pilot') only",
        "model_calls": 0,
        "nexus_writes": 0,
        "hidden_population": 64,
        "public_population": 3,
        "language_count": 4,
        "fixture_comparisons": 268,
        "derived_mode_comparisons": 536,
        "original_and_assembled_output_lines_each": 804,
        "cross_language_complete_outputs_equal": True,
        "all_checks_passed": True,
        "languages": rows,
    })


if __name__ == "__main__":
    main()
'''


def json_bytes(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def fingerprint(content):
    return {"sha256": hashlib.sha256(content).hexdigest(), "bytes": len(content)}


def source_inputs():
    inputs = {}
    for name, expected in SOURCE_PINS.items():
        content = (V5 / name).read_bytes()
        if fingerprint(content) != expected:
            raise ValueError("Frozen V5 input changed: " + name)
        inputs[name] = content
    return inputs


def authored_files():
    inputs = source_inputs()
    files = {BASELINE / "README.md": README.encode(), BASELINE / "qa/verify.py": QA_SCRIPT.encode()}
    task = json.loads(inputs["closure-cells/task.json"])
    examples = json_bytes(task["examples"])
    rows = []
    for language, extension in LANGUAGES.items():
        origin = "closure-cells/variants/" + language + "/descriptive/"
        source_name = "solution." + extension
        runner_name = "runner." + ("c" if language == "c" else extension)
        reference_name = origin + "reference/" + source_name
        vm_name = "public-vm/" + language + "/vm." + extension
        reference = inputs[reference_name]
        vm = inputs[vm_name]
        combined = reference + b"\n" + vm
        runner = inputs[origin + "starter/" + runner_name]
        if language == "python":
            old = b"from solution import solve, compile_program\nfrom vm import run_ir\n"
            new = b"from solution import solve, compile_program, run_ir\n"
            runner_change = "Replace two imports with one import from solution."
        elif language == "javascript":
            old = b'import {solve,compile_program} from "./solution.mjs";\nimport {run_ir} from "./vm.mjs";\n'
            new = b'import {solve,compile_program,run_ir} from "./solution.mjs";\n'
            runner_change = "Replace two imports with one import from solution."
        elif language == "rust":
            old, new = b"mod vm;\n", b""
            runner_change = "Remove mod vm and replace vm::run_ir with solution::run_ir."
        else:
            old, new = b'#include "vm.h"\n', b""
            runner_change = "Remove the separate vm.h include."
        if runner.count(old) != 1:
            raise ValueError("Runner packaging anchor changed: " + language)
        runner = runner.replace(old, new)
        if language == "rust":
            if runner.count(b"vm::run_ir") != 1:
                raise ValueError("Rust VM call anchor changed")
            runner = runner.replace(b"vm::run_ir", b"solution::run_ir")
        directory = BASELINE / language
        public = {source_name: combined, runner_name: runner, "public-tests.json": examples}
        for name in ("API.md", "COMPILER_ABI.md", "VM_API.md"):
            public[name] = inputs[origin + "starter/" + name]
        for name, content in public.items():
            files[directory / name] = content
        for name in (source_name, runner_name):
            files[BASELINE / "qa/assembled-source" / language / name] = public[name]
        files[directory / "manifest.json"] = inputs[origin + "variant.json"]
        packet = json.dumps(
            {"editable_file": source_name, "files": [
                {"path": name, "content": public[name].decode()}
                for name in sorted(public)
            ]}, ensure_ascii=False, separators=(",", ":")
        ).encode()
        files[BASELINE / "public-packets" / (language + ".json")] = packet
        rows.append({
            "language": language,
            "source": str((directory / source_name).relative_to(ROOT)),
            "entry_points": ["solve", "compile_program", "vm_run_ir" if language == "c" else "run_ir"],
            "source_inputs": [reference_name, vm_name],
            "packaging": "reference bytes + one LF byte + VM bytes; no source body edits or renames",
            "segments": [
                {"origin": reference_name, "start": 0, "end": len(reference), **fingerprint(reference)},
                {"literal_hex": "0a", "start": len(reference), "end": len(reference) + 1},
                {"origin": vm_name, "start": len(reference) + 1, "end": len(combined), **fingerprint(vm)},
            ],
            "combined_source": fingerprint(combined),
            "runner_transformation": runner_change,
            "runner_exact_replacements": [{"old": old.decode(), "new": new.decode()}] + (
                [{"old": "vm::run_ir", "new": "solution::run_ir"}] if language == "rust" else []
            ),
            "public_inventory": {name: fingerprint(content) for name, content in sorted(public.items())},
            "public_files_total_bytes": sum(map(len, public.values())),
            "exact_public_packet": fingerprint(packet),
        })
    for name, content in inputs.items():
        files[BASELINE / "qa/source-inputs" / name] = content
    files[BASELINE / "provenance.json"] = json_bytes({
        "authored_at_utc": AUTHORED_AT,
        "source": "Existing frozen compiler-v5 closure-cells descriptive references, public VMs, fixed runners and API documents",
        "mechanical_request_contains_no_future_feature": True,
        "future_feature_material_read": False,
        "specimen_execution": "DockerSandbox('langbench-runtime:pilot') only; never host execution",
        "model_calls": 0,
        "nexus_writes": 0,
        "algorithm_changes": [],
        "source_input_fingerprints": SOURCE_PINS,
        "languages": rows,
        "packet_scope": "Exact retained SourcePacket JSON inventory only; excludes any task/change request, instructions, host context, provider framing and revisions",
        "tokenizer_proxy": None,
        "billing_usage": "No model calls; no tokenizer proxy represented as billing",
        "hash_inventory": "output-hashes.json records every owned file except itself, including baseline_author.py and QA evidence; a hash of the inventory belongs in the independent freeze record",
    })
    return files


def output_inventory():
    paths = sorted(path for path in BASELINE.rglob("*") if path.is_file() and path.name != "output-hashes.json")
    paths.append(Path(__file__).resolve())
    return {
        str(path.relative_to(ROOT)): fingerprint(path.read_bytes())
        for path in sorted(paths)
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    arguments = parser.parse_args()
    files = authored_files()
    inventory_path = BASELINE / "output-hashes.json"
    if arguments.check:
        mismatches = [str(path.relative_to(ROOT)) for path, content in files.items()
                      if not path.is_file() or path.read_bytes() != content]
        if mismatches:
            raise SystemExit("Authored bytes differ: " + ", ".join(mismatches))
        if not inventory_path.is_file() or json.loads(inventory_path.read_text()) != output_inventory():
            raise SystemExit("Owned output hashes differ; regenerate only after reviewing changed evidence")
        print("PASS: exact authored bytes, frozen source inputs, and all retained evidence hashes")
    else:
        for path, content in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        inventory_path.write_bytes(json_bytes(output_inventory()))
        print("WROTE", len(files), "deterministic artifacts and complete owned-output hash inventory")


if __name__ == "__main__":
    main()
