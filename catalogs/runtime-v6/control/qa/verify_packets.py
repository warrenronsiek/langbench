"""Exact fixed-runner packet QA; never execute a specimen on the host."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from langbench.execution.sandbox import DockerSandbox

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = {"python": "py", "javascript": "mjs", "rust": "rs", "c": "h"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("cases")
    parser.add_argument("evidence")
    parser.add_argument("--expect-fail", action="store_true")
    parser.add_argument("--starter", action="store_true")
    parser.add_argument("--language", choices=tuple(LANGUAGES), action="append")
    parser.add_argument("--sanitized-c", action="store_true")
    parser.add_argument("--batch-size", type=int)
    args = parser.parse_args()
    cases = json.loads(Path(args.cases).read_text())
    sandbox = DockerSandbox("langbench-runtime:control-v6")
    rows = []
    for language, extension in LANGUAGES.items():
        if args.language and language not in args.language:
            continue
        source_name = "solution." + extension
        runner_name = "runner." + ("c" if language == "c" else extension)
        manifest = json.loads((ROOT / language / "manifest.json").read_text())
        if args.sanitized_c and language == "c":
            manifest["build"] = "gcc -std=c11 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer runner.c -o program"
            manifest["run"] = "ASAN_OPTIONS=detect_leaks=0 ./program"
        with TemporaryDirectory(prefix="langbench-control-packets-") as temporary:
            workspace = Path(temporary) / "work"
            workspace.mkdir()
            shutil.copyfile(ROOT / language / ("starter" if args.starter else "reference") / source_name, workspace / source_name)
            shutil.copyfile(ROOT / language / runner_name, workspace / runner_name)
            snapshots = {}
            for name in (source_name, runner_name):
                content = (workspace / name).read_bytes()
                digest = hashlib.sha256(content).hexdigest()
                snapshot = ROOT / "qa/source-snapshots" / digest / name
                snapshot.parent.mkdir(parents=True, exist_ok=True)
                snapshot.write_bytes(content)
                snapshots[name] = {"sha256": digest, "bytes": len(content),
                                   "path": str(snapshot.relative_to(ROOT))}
            build = sandbox.run(workspace, manifest["build"] or "true", timeout=60)
            execution = None
            executions = []
            if build.exit_code == 0:
                batches = [cases]
                if args.batch_size:
                    batches = []
                    batch = []
                    output_bytes = 0
                    for case in cases:
                        size = len(case["stdout"].encode()) + 1
                        if batch and (len(batch) >= args.batch_size or output_bytes + size > 60000):
                            batches.append(batch)
                            batch = []
                            output_bytes = 0
                        batch.append(case)
                        output_bytes += size
                    if batch:
                        batches.append(batch)
                for batch in batches:
                    execution = sandbox.run(workspace, manifest["run"], stdin="\n".join(case["stdin"] for case in batch) + "\n", timeout=60)
                    executions.append({"case_ids": [case["id"] for case in batch],
                                       "process": execution.model_dump(mode="json")})
            lines = [line for observed in executions for line in observed["process"]["stdout"].splitlines()]
            results = [{**case, "actual": lines[index] if index < len(lines) else None,
                        "passed": index < len(lines) and lines[index] == case["stdout"]}
                       for index, case in enumerate(cases)]
            row = {"language": language, "build": build.model_dump(mode="json"),
                   "execution": None if execution is None else execution.model_dump(mode="json"),
                   "executions": executions,
                   "source_snapshots": snapshots, "build_command": manifest["build"],
                   "run_command": manifest["run"],
                   "cases": results}
            rows.append(row)
            print(language, sum(result["passed"] for result in results), "/", len(cases), flush=True)
    failures = [{"language": row["language"], "id": case["id"], "expected": case["stdout"], "actual": case["actual"]}
                for row in rows for case in row["cases"] if not case["passed"]]
    process_failures = [row["language"] for row in rows if row["build"]["exit_code"] != 0 or not row["executions"] or any(execution["process"]["status"] != "exited" or execution["process"]["exit_code"] != 0 for execution in row["executions"])]
    evidence = {"image": sandbox.image, "starter": args.starter, "rows": rows,
                "failures": failures, "process_failures": process_failures}
    Path(args.evidence).write_text(json.dumps(evidence, indent=2, ensure_ascii=False) + "\n")
    assert not process_failures, process_failures
    if args.expect_fail:
        assert failures, "Expected a real behavioral failure"
        print("RED: retained normal-process semantic mismatches", len(failures), flush=True)
    else:
        assert not failures, failures[:4]
        print("PASS exact packet QA", flush=True)


if __name__ == "__main__":
    main()
