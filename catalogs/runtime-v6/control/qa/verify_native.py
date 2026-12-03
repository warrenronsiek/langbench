"""Retained native endpoint QA; specimen builds/execution only in DockerSandbox."""
import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from langbench.execution.sandbox import DockerSandbox

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = {"python": "py", "javascript": "mjs", "rust": "rs", "c": "h"}
WITNESSES = [
    {"id": "late-input", "program": "1 5 26 0 -1 -1 -1", "inputs": "1 7", "expected": "OK I 7 F 4 T 0 H 0 K 0 W 0 A 0"},
    {"id": "capture-identity", "program": "3 20 3 0 -1 -1 -1 4 0 0 -1 -1 24 0 1 -1 -1", "inputs": "0", "expected": "OK K 0 F 14 T 0 H 0 K 1 W 0 A 0"},
    {"id": "abortive-invocation", "program": "5 20 3 0 -1 -1 -1 0 9 -1 -1 -1 5 0 0 1 -1 4 0 2 -1 -1 24 0 3 -1 -1", "inputs": "0", "expected": "OK I 9 F 10 T 0 H 0 K 1 W 0 A 0"},
    {"id": "normal-wind", "program": "9 50 0 1 -1 -1 -1 17 0 0 -1 -1 4 0 1 -1 -1 0 7 -1 -1 -1 4 0 3 -1 -1 0 2 -1 -1 -1 17 0 5 -1 -1 4 0 6 -1 -1 25 0 2 4 7", "inputs": "0", "expected": "OK I 7 F 32 T 2 I 1 I 2 H 0 K 0 W 1 A 0"},
]


def run(flavor, language, witnesses):
    extension = LANGUAGES[language]
    source = "solution." + extension
    runner = "runner." + ("c" if language == "c" else extension)
    manifest = json.loads((ROOT / language / "manifest.json").read_text())
    sandbox = DockerSandbox("langbench-runtime:control-v6")
    inputs = []
    for witness in witnesses:
        inputs.extend("2 " + witness["program"] + " " + witness["inputs"] for _ in range(1))
        inputs.append("3 " + witness["program"] + " " + witness["inputs"])
    with TemporaryDirectory(prefix="langbench-control-native-") as temporary:
        workspace = Path(temporary) / "work"
        workspace.mkdir()
        shutil.copyfile(ROOT / language / flavor / source, workspace / source)
        shutil.copyfile(ROOT / language / runner, workspace / runner)
        build = sandbox.run(workspace, manifest["build"] or "true", timeout=60)
        execution = None
        if build.exit_code == 0:
            execution = sandbox.run(workspace, manifest["run"], stdin="\n".join(inputs) + "\n", timeout=30)
        return {"flavor": flavor, "language": language, "image": sandbox.image,
                "stdin": "\n".join(inputs) + "\n", "witnesses": witnesses,
                "build": build.model_dump(mode="json"),
                "execution": None if execution is None else execution.model_dump(mode="json")}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--red", action="store_true")
    parser.add_argument("--language", choices=tuple(LANGUAGES), action="append")
    parser.add_argument("--cases")
    args = parser.parse_args()
    witnesses = json.loads(Path(args.cases).read_text()) if args.cases else WITNESSES
    rows = []
    failures = []
    for language in args.language or LANGUAGES:
        row = run("starter" if args.red else "reference", language, witnesses)
        rows.append(row)
        build = row["build"]
        execution = row["execution"]
        if build["exit_code"] != 0 or execution is None or execution["exit_code"] != 0:
            failures.append({"language": language, "failure": "build/process", "row": row})
            continue
        lines = execution["stdout"].splitlines()
        if len(lines) != 2 * len(witnesses):
            failures.append({"language": language, "failure": "line protocol", "row": row})
            continue
        for index, witness in enumerate(witnesses):
            ast_output, ir_output = lines[2 * index:2 * index + 2]
            if args.red:
                if ast_output != "UNSUPPORTED" or ir_output != "UNSUPPORTED":
                    failures.append({"language": language, "id": witness["id"], "unexpected_red_output": [ast_output, ir_output]})
            elif ast_output != witness["expected"] or ir_output.split(" RUN ")[-1] != witness["expected"]:
                failures.append({"language": language, "id": witness["id"], "expected": witness["expected"], "ast": ast_output, "ir": ir_output})
        print("OBSERVED", language, "UNSUPPORTED behavioral failure" if args.red else "native outputs", flush=True)
    evidence = {"recorded_at_utc": datetime.now(timezone.utc).isoformat(),
                "purpose": "Real pre-feature UNSUPPORTED behavior before gold generation" if args.red else "Native AST/IR hand witnesses",
                "rows": rows, "failures": failures}
    path = ROOT / "qa" / ("red-unsupported.json" if args.red else "native-verification.json")
    path.write_text(json.dumps(evidence, indent=2) + "\n")
    assert not failures, failures[:2]
    print("PASS red capture" if args.red else "PASS native witness QA", flush=True)


if __name__ == "__main__":
    main()
