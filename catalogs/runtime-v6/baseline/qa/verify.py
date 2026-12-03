"""Evaluator-only exact packaging QA. Execute all specimens only in DockerSandbox."""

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
