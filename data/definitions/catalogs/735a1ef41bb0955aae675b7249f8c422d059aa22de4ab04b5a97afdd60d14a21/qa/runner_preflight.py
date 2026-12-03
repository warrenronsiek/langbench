"""Prove exact raw-IR routing with tiny probes independent of the runtime engine.

These are trusted evaluator probes, never benchmark starter modules. Every probe
executes only in Docker with the actual final fixed runner.
"""

import hashlib
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from langbench.execution.sandbox import DockerSandbox


ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = {"python":"py", "javascript":"mjs", "rust":"rs", "c":"h"}
IMAGE = "sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754"


def probe(language, raw, observed):
    raw, observed = json.dumps(raw), json.dumps(observed)
    names = ("solve", "compile_program", "run_ir", "solve_control", "compile_control")
    if language == "python":
        return "\n".join(f'def {name}(value): return "UNSUPPORTED"' for name in names) + (
            f'\ndef run_control_ir(ir, inputs):\n    return {observed} if ir == {raw} and inputs == "0" else "IR_ERROR ROUTING"\n')
    if language == "javascript":
        return "\n".join(f'export function {name}(value) {{ return "UNSUPPORTED"; }}' for name in names) + (
            f'\nexport function run_control_ir(ir, inputs) {{ return ir === {raw} && inputs === "0" ? {observed} : "IR_ERROR ROUTING"; }}\n')
    if language == "rust":
        return "\n".join(f'pub fn {name}(_value: &str) -> String {{ "UNSUPPORTED".into() }}' for name in names) + (
            f'\npub fn run_control_ir(ir: &str, inputs: &str) -> String {{ if ir == {raw} && inputs == "0" {{ {observed}.into() }} else {{ "IR_ERROR ROUTING".into() }} }}\n')
    names = ("solve", "compile_program", "vm_run_ir", "solve_control", "compile_control")
    return '#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n' + "\n".join(
        f'static char *{name}(const char *value) {{ (void)value; return "UNSUPPORTED"; }}' for name in names) + (
        f'\nstatic char *control_run_ir(const char *ir, const char *inputs) {{ return strcmp(ir, {raw}) == 0 && strcmp(inputs, "0") == 0 ? {observed} : "IR_ERROR ROUTING"; }}\n')


def main():
    output = ROOT / "qa/runner-preflight"
    output.mkdir(exist_ok=False)
    case = json.loads((ROOT / "qa/raw-cr-oracle/raw-cr-expected.json").read_text())
    raw = case["stdin"].split(" ",2)[2].rsplit(" ",1)[0]
    assert "\r" in raw
    observed = case["stdout"].split(" RUN ",1)[1]
    sandbox = DockerSandbox(IMAGE, output_limit=1048576)
    rows = []
    for language, suffix in LANGUAGES.items():
        variant = ROOT / "reentrant-control/variants" / language / "descriptive"
        metadata = json.loads((variant / "variant.json").read_text())
        source = "solution." + suffix
        runner = "runner." + ("c" if language == "c" else suffix)
        retained = output / language
        retained.mkdir()
        (retained / source).write_text(probe(language,raw,observed))
        shutil.copyfile(variant / "starter" / runner, retained / runner)
        with TemporaryDirectory(prefix="langbench-runner-preflight-") as temporary:
            workspace = Path(temporary)
            for name in (source,runner): shutil.copyfile(retained/name,workspace/name)
            build = sandbox.run(workspace,metadata["build"] or "true",timeout=40)
            execution = None if build.exit_code else sandbox.run(workspace,metadata["run"],stdin=case["stdin"]+"\n",timeout=30)
        passed = execution is not None and execution.status=="exited" and execution.exit_code==0 and execution.stdout==case["stdout"]+"\n"
        rows.append(dict(language=language,passed=passed,
                         source_sha256=hashlib.sha256((retained/source).read_bytes()).hexdigest(),
                         runner_sha256=hashlib.sha256((retained/runner).read_bytes()).hexdigest(),
                         build=build.model_dump(mode="json"),
                         execution=None if execution is None else execution.model_dump(mode="json")))
        print(language,"PASS" if passed else "FAIL",flush=True)
    report = dict(scope="Fixed-runner-only routing preflight with tiny exact-string probe; independent of all AST/IR runtime semantics and not an implementing-model attempt.",
                  image=sandbox.image,stdin=case["stdin"],expected=case["stdout"],raw_ir=raw,
                  rows=rows,passed=all(row["passed"] for row in rows))
    (output/"evidence.json").write_text(json.dumps(report,indent=2)+"\n")
    assert report["passed"]


if __name__ == "__main__":
    main()
