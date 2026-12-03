"""Prospective transport controls over the exact frozen large runtime baseline.

This trusted author does not execute candidate programs. All native fixture QA
uses the ordinary Docker grader. Original baseline bytes are retained as a prefix.
"""

import argparse
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BASELINE = ROOT.parent / "runtime-v6/baseline"
OLD_TASK = ROOT.parent / "compiler-v5/closure-cells/task.json"
IMAGE = "sha256:e9e1bf7231cb9a6d7f38b1b5b34841ab3affb05abfad1c262675ec02f533b754"
STUBS = {
    "python": "\n\ndef transport_control(value):\n    return value\n",
    "javascript": "\n\nexport function transport_control(value) { return value; }\n",
    "rust": "\n\npub fn transport_control(value: i64) -> i64 { value }\n",
    "c": "\n\nstatic long long transport_control(long long value) { return value; }\n",
}
GOLD = {
    "python": STUBS["python"].replace("return value", "return value + 1"),
    "javascript": STUBS["javascript"].replace("return value;", "return value + 1;"),
    "rust": STUBS["rust"].replace("{ value }", "{ value + 1 }"),
    "c": STUBS["c"].replace("return value;", "return value + 1;"),
}
RUNNERS = {
    "python": '''import sys
from solution import solve, compile_program, run_ir, transport_control
for line in sys.stdin:
    mode, rest = line.strip().split(" ", 1)
    if mode == "9":
        print(transport_control(int(rest)))
    elif mode == "0":
        print(solve(rest))
    else:
        compiled = compile_program(rest)
        print(compiled if compiled == "UNSUPPORTED" else run_ir(compiled))
''',
    "javascript": '''import {readFileSync} from "node:fs";
import {solve,compile_program,run_ir,transport_control} from "./solution.mjs";
for (const line of readFileSync(0,"utf8").trim().split("\\n")) {
  const split=line.indexOf(" "), mode=line.slice(0,split), rest=line.slice(split+1);
  if(mode==="9") console.log(transport_control(Number(rest)));
  else if(mode==="0") console.log(solve(rest));
  else { const ir=compile_program(rest); console.log(ir==="UNSUPPORTED"?ir:run_ir(ir)); }
}
''',
    "rust": '''mod solution;
use std::io::{self,BufRead};
fn main(){for line in io::stdin().lock().lines(){let line=line.unwrap();let(mode,rest)=line.trim().split_once(' ').unwrap();if mode=="9"{println!("{}",solution::transport_control(rest.parse::<i64>().unwrap()));}else if mode=="0"{println!("{}",solution::solve(rest));}else{let ir=solution::compile_program(rest);println!("{}",if ir=="UNSUPPORTED"{ir}else{solution::run_ir(&ir)});}}}
''',
    "c": '''#define _POSIX_C_SOURCE 200809L
#include "solution.h"
int main(void){char *line=NULL;size_t size=0;while(getline(&line,&size,stdin)>=0){char *rest=strchr(line,' ')+1;rest[strcspn(rest,"\\r\\n")]=0;if(line[0]=='9')printf("%lld\\n",transport_control(strtoll(rest,NULL,10)));else if(line[0]=='0')puts(solve(rest));else{char *ir=compile_program(rest);puts(strcmp(ir,"UNSUPPORTED")==0?ir:vm_run_ir(ir));}}free(line);return 0;}
''',
}
CONTRACT = """# Increment one integer

The supplied module already implements the legacy interpreter, compiler and IR
VM. Preserve all behavior in modes0 and1. Implement the small `transport_control`
operation used by the fixed runner for mode9: input `9 x`, with decimal integer
-1000000 <= x <=1000000, must print decimal `x + 1`. Each input line is independent.
There is no new language, compiler or VM behavior to implement in this task.

Only the designated solution module is editable. The fixed runner, public API
documents and toolchain are visible and remain fixed during grading. The complete
module is supplied; the exact ordered edit response is described by the transport
instructions. After public examples pass, empty edits are valid in later rounds.
Do not assume public success ends the conversation: all three rounds are retained.
"""
TOOLCHAIN = f"""# Fixed runtime

Image: `{IMAGE}`.
Python3.13.5; Node20.19.2; Rust1.85.1; GCC14.2.0.
The C build uses `gcc -std=c11 -O0 runner.c -o program`; Rust uses
`rustc --edition=2021 runner.rs -o program`. Python and JavaScript use the fixed
runner with `python3 runner.py` and `node runner.mjs`, respectively. No dependencies
may be installed. The process has no network or host tools. The per-process
combined stdout/stderr capture limit is1,048,576 bytes; this does not change the
legacy language or VM limits documented in the other public files.
"""


def encode(value):
    return json.dumps(value, indent=2) + "\n"


def control_case(identity, value):
    return dict(id=identity, kind="feature", requirement="increment-one-integer",
                stdin=f"9 {value}", stdout=str(value + 1))


def authored_files():
    old = json.loads(OLD_TASK.read_text())
    cases = [dict(case, id="old-" + case["id"], kind="regression") for case in old["cases"]]
    cases += [control_case(f"increment-{i:02}", value) for i, value in enumerate(
        (-1000000, -999, -1, 0, 1, 37, 999999, 1000000))]
    examples = [dict(old["examples"][0], id="public-legacy", kind="regression"),
                control_case("public-increment-positive", 41),
                control_case("public-increment-negative", -1)]
    family = ROOT / "large-baseline"
    files = {
        family / "task.json": encode(dict(id="large-baseline", title="Increment one integer in a large module",
                                         cases=cases, examples=examples)),
        family / "contract.md": CONTRACT,
    }
    provenance = {"baseline": "catalogs/runtime-v6/baseline", "image": IMAGE,
                  "control_feature": "transport_control(value) returns value+1; mode9",
                  "legacy_cases": len(old["cases"]), "feature_cases":8, "public_examples":3,
                  "baseline_prefix_sha256":{}, "starter_bytes":{}, "reference_bytes":{}}
    for language, suffix in (("python","py"),("javascript","mjs"),("rust","rs"),("c","h")):
        source = f"solution.{suffix}"
        baseline = BASELINE / language
        module = (baseline / source).read_bytes()
        text = module.decode("utf-8")
        manifest = json.loads((baseline / "manifest.json").read_text())
        manifest["task"] = "large-baseline"
        directory = family / f"variants/{language}/descriptive"
        files[directory / "variant.json"] = encode(manifest)
        files[directory / f"starter/{source}"] = text + STUBS[language]
        files[directory / f"reference/{source}"] = text + GOLD[language]
        runner = "runner." + ("c" if language == "c" else suffix)
        files[directory / f"starter/{runner}"] = RUNNERS[language]
        for document in ("API.md", "COMPILER_ABI.md", "VM_API.md"):
            files[directory / f"starter/{document}"] = (baseline / document).read_text()
        files[directory / "starter/TOOLCHAIN.md"] = TOOLCHAIN
        provenance["baseline_prefix_sha256"][language] = hashlib.sha256(module).hexdigest()
        provenance["starter_bytes"][language] = len(files[directory / f"starter/{source}"].encode())
        provenance["reference_bytes"][language] = len(files[directory / f"reference/{source}"].encode())
    files[ROOT / "provenance.json"] = encode(provenance)
    return files


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    options = parser.parse_args()
    files = authored_files()
    for path, expected in files.items():
        if options.check:
            if not path.exists() or path.read_bytes() != expected.encode("utf-8"):
                raise SystemExit(f"Authored drift: {path}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(expected.encode("utf-8"))
    print(f"{'Checked' if options.check else 'Wrote'} {len(files)} files; no model calls")


if __name__ == "__main__":
    main()
