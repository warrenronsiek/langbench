"""Deterministic evaluator-only assembly of one reentrant-control maintenance task.

Expected outputs are retained oracle artifacts, never native reference outputs.
Native generation/verification is separate; no specimen executes on the host.
"""

import argparse
import hashlib
import json
import shutil
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
FAMILY = ROOT / "reentrant-control"
QA = ROOT / "qa"
INPUTS = QA / "inputs"
LANGUAGES = {"python":"py", "javascript":"mjs", "rust":"rs", "c":"h"}
DOCUMENTS = ("API.md", "COMPILER_ABI.md", "VM_API.md", "CONTROL_API.md", "TOOLCHAIN.md")
STUBS = {
    "python": '\ndef solve_control(line):\n    return "UNSUPPORTED"\n\ndef compile_control(line):\n    return "UNSUPPORTED"\n\ndef run_control_ir(ir, inputs):\n    return "UNSUPPORTED"\n',
    "javascript": '\nexport function solve_control(line) { return "UNSUPPORTED"; }\nexport function compile_control(line) { return "UNSUPPORTED"; }\nexport function run_control_ir(ir, inputs) { return "UNSUPPORTED"; }\n',
    "rust": '\npub fn solve_control(_line: &str) -> String { "UNSUPPORTED".to_string() }\npub fn compile_control(_line: &str) -> String { "UNSUPPORTED".to_string() }\npub fn run_control_ir(_ir: &str, _inputs: &str) -> String { "UNSUPPORTED".to_string() }\n',
    "c": '\nstatic char *solve_control(const char *line) { (void)line; return "UNSUPPORTED"; }\nstatic char *compile_control(const char *line) { (void)line; return "UNSUPPORTED"; }\nstatic char *control_run_ir(const char *ir, const char *inputs) { (void)ir; (void)inputs; return "UNSUPPORTED"; }\n',
}
CONTRACT = """# Reentrant control, dynamic extents and late-input IR execution

Extend the supplied working interpreter/compiler/VM module with first-class,
multi-shot abortive continuations, reentrant dynamic wind extents, late inputs,
and canonical version2 compilation. This is one maintenance task with three new
entry points, not independent interpreter and compiler exercises.

Keep every existing mode0/mode1 behavior and exact version1 IR unchanged. Implement
`solve_control`, `compile_control` and `run_control_ir` (`control_run_ir` in C) as
specified in CONTROL_API.md. The fixed runner handles modes2..5, separates late
inputs from compilation, and prints complete normalized IR plus complete runtime
observables. Mode4 executes supplied IR with no source AST. Mode5 compiles once
and executes that same IR twice with separate late inputs and fresh runtime state.
Returning UNSUPPORTED marks an unfinished new endpoint in the supplied starter.

CONTROL_API.md is the complete new semantic contract, including application and
binding fuel, live stores, captured control snapshots, callback reentrancy,
identity-based wind-chain reconciliation, exact error/effect order, version2
boxing and bytecode templates, direct-IR validation and resource limits. API.md,
COMPILER_ABI.md and VM_API.md govern the existing language and mode0/mode1.
TOOLCHAIN.md specifies the fixed build/run environment and capture/time limits.
Read these public documents together. The example population demonstrates only
some behaviors; the entire bounded contract applies.

Only the designated solution module is editable. Preserve the supplied fixed
runner and use only the standard library. Each input line is independent. Return
the documented structured exact edits; empty edits may retain an already correct
module during later revision rounds. No code, runtime output or witness may be
truncated, summarized, hashed or delegated to source interpretation in the IR path.
"""


def encode(value):
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot_native(reason=None):
    """Explicit one-time capture after native/public-document owner HOLD signals."""
    manifest = []
    copies = {}
    for language, suffix in LANGUAGES.items():
        native = PROJECT / "catalogs/runtime-v6/control" / language
        baseline = PROJECT / "catalogs/runtime-v6/baseline" / language
        source = "solution." + suffix
        runner = "runner." + ("c" if language == "c" else suffix)
        for role in ("starter", "reference"):
            copies[native / role / source] = f"native/{language}/{role}/{source}"
        copies[native / runner] = f"native/{language}/{runner}"
        copies[native / "manifest.json"] = f"native/{language}/manifest.json"
        copies[baseline / source] = f"baseline/{language}/{source}"
        for document in ("API.md", "COMPILER_ABI.md", "VM_API.md"):
            copies[baseline / document] = f"public/{language}/{document}"
    for document in ("CONTROL_API.md", "TOOLCHAIN.md"):
        copies[PROJECT / "catalogs/runtime-v6" / document] = "public/" + document
    copies[PROJECT / "catalogs/runtime-v6/control/provenance.json"] = "native-provenance.json"
    copies[PROJECT / "catalogs/runtime-v6/control/output-hashes.json"] = "native-output-hashes.json"
    copies[PROJECT / "catalogs/runtime-v6/control_author.py"] = "native-author.py"
    manifest_path = QA / "native-input-manifest.json"
    previous = json.loads(manifest_path.read_text()) if manifest_path.exists() else None
    if previous is not None and not reason:
        raise ValueError("native input snapshot already exists; use an explicit revision reason")
    revision = None
    before = {}
    if previous is not None:
        before = {item["target"]:item for item in previous}
        for item in previous:
            assert sha(INPUTS / item["target"]) == item["sha256"], item["target"]
        revisions = QA / "native-snapshot-revisions"
        revisions.mkdir(exist_ok=True)
        revision = revisions / f"{len(list(revisions.iterdir())) + 1:04}"
        revision.mkdir(exist_ok=False)
        (revision / "previous-manifest.json").write_bytes(manifest_path.read_bytes())
    changed = []
    for source, target in copies.items():
        destination = INPUTS / target
        if destination.exists() and previous is None:
            raise ValueError("native input snapshot target already exists: " + target)
        if destination.exists() and destination.read_bytes() != source.read_bytes():
            assert revision is not None
            old = revision / "previous-files" / target
            old.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(destination, old)
            changed.append(dict(target=target, previous_sha256=before[target]["sha256"],
                                revised_sha256=sha(source)))
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        manifest.append(dict(source=str(source.relative_to(PROJECT)), target=target,
                             sha256=sha(destination), bytes=destination.stat().st_size))
    manifest_path.write_text(encode(manifest))
    if revision is not None:
        (revision / "receipt.json").write_text(encode(dict(reason=reason, changed=changed,
             scope="Precall native/public input correction; previous manifest and every changed old input retained. No implementing-model result rescored.")))


def source_cases():
    old = json.loads((INPUTS / "legacy-task.json").read_text())
    inventory = json.loads((INPUTS / "inventory-expected.json").read_text())
    direct = json.loads((INPUTS / "direct-ir-expected.json").read_text())
    supplement = json.loads((INPUTS / "supplement-expected.json").read_text())
    assert len(old["cases"]) == 64
    assert len(inventory["programs"]) == 95 and len(inventory["mode5"]) == 10
    assert len(direct) == 19 and len(supplement["cases"]) == 8
    cases, origins = [], []

    def append(identity, kind, requirement, stdin, stdout, artifact, source_id, origin, mode):
        cases.append(dict(id=identity, kind=kind, requirement=requirement, stdin=stdin, stdout=stdout))
        origins.append(dict(id=identity, input_artifact=artifact, source_case_id=source_id,
                            origin=origin, mode=mode))

    for case in old["cases"]:
        append("legacy-" + case["id"], "regression", "legacy-" + case["requirement"],
               case["stdin"], case["stdout"], "inputs/legacy-task.json", case["id"],
               "Exact inherited V5 closure-cells input and expected output; original role " + case["kind"],
               case["stdin"].split()[0])
    for case in inventory["programs"]:
        for mode, prefix in ((2,"ast"),(3,"compiled")):
            append(prefix + "-" + case["id"], "feature", "control-" + case["id"],
                   case[f"mode{mode}_stdin"], case[f"mode{mode}_expected"],
                   "inputs/inventory-expected.json", case["id"], case["origin"], str(mode))
    for case in inventory["mode5"]:
        append("twice-" + case["id"], "feature", "late-input-fresh-execution",
               case["stdin"], case["expected"], "inputs/inventory-expected.json", case["id"],
               "First10 retained seeded grammar programs, each executed with two prospective input packets", "5")
    for case in direct:
        append("ir-" + case["id"], "feature", "direct-ir-" + case["id"],
               case["mode4_stdin"], case["mode4_expected"], "inputs/direct-ir-expected.json", case["id"],
               "Independent agent-authored direct-IR witness with hand-derived boundary expectation", "4")
    for case in supplement["cases"]:
        for mode, prefix in ((2,"ast"),(3,"compiled")):
            append("supplement-" + prefix + "-" + case["id"], "feature", "supplement-" + case["id"],
                   case[f"mode{mode}_stdin"], case["expected"] if mode==2 else case["mode3_expected"],
                   "inputs/supplement-expected.json", case["id"],
                   "All8 precall coverage-amendment programs after normally executing K-as-CALLCC-procedure mutant survived95sourceprograms", str(mode))
    raw = json.loads((QA / "raw-cr-oracle/raw-cr-expected.json").read_text())
    append("ir-" + raw["id"], "feature", "direct-ir-raw-ascii-cr", raw["stdin"], raw["stdout"],
           "raw-cr-oracle/raw-cr-expected.json", raw["id"], raw["origin"], "4")
    assert len(cases) == 300 and len({c["id"] for c in cases}) == 300
    return cases, origins


def authored_files():
    for name in ("oracle-input-manifest.json", "supplement-input-manifest.json", "native-input-manifest.json"):
        for item in json.loads((QA / name).read_text()):
            assert sha(INPUTS / item["target"]) == item["sha256"], item["target"]
    cases, origins = source_cases()
    public = json.loads((QA / "public-oracle-initial/public-expected.json").read_text())
    assert len(public) == 8
    examples = [dict(id=case["id"], kind="regression" if case["stdin"][0] in "01" else "feature",
                     requirement=case["id"], stdin=case["stdin"], stdout=case["stdout"]) for case in public]
    assert not ({c["stdin"] for c in cases} & {c["stdin"] for c in examples})
    review = json.loads((QA / "direct_ir_review.json").read_text())
    assert not review["ambiguous_case_ids"] and len(review["cases"]) == 19
    files = {
        FAMILY / "task.json": encode(dict(id="reentrant-control", title="Reentrant continuations and dynamic wind", cases=cases, examples=examples)),
        FAMILY / "contract.md": CONTRACT,
        QA / "case-origins.json": encode(origins),
    }
    sources = {}
    for language, suffix in LANGUAGES.items():
        source = "solution." + suffix
        runner = "runner." + ("c" if language == "c" else suffix)
        native = INPUTS / "native" / language
        baseline = (INPUTS / "baseline" / language / source).read_bytes()
        starter = (native / "starter" / source).read_bytes()
        reference = (native / "reference" / source).read_bytes()
        assert starter.startswith(baseline) and reference.startswith(baseline), language
        assert len(starter) <= 262144 and len(reference) <= 262144, language
        tail = starter[len(baseline):].decode()
        assert tail == STUBS[language], language
        directory = FAMILY / "variants" / language / "descriptive"
        manifest = json.loads((native / "manifest.json").read_text())
        manifest["task"] = "reentrant-control"
        files[directory / "variant.json"] = encode(manifest)
        files[directory / "starter" / source] = starter.decode("utf-8")
        files[directory / "reference" / source] = reference.decode("utf-8")
        files[directory / "starter" / runner] = (native / runner).read_bytes().decode("utf-8")
        for document in DOCUMENTS:
            path = INPUTS / "public" / document if document in ("CONTROL_API.md", "TOOLCHAIN.md") else INPUTS / "public" / language / document
            files[directory / "starter" / document] = path.read_bytes().decode("utf-8")
        sources[language] = dict(baseline_sha256=hashlib.sha256(baseline).hexdigest(),
                                 starter_sha256=hashlib.sha256(starter).hexdigest(),
                                 reference_sha256=hashlib.sha256(reference).hexdigest(),
                                 starter_bytes=len(starter), reference_bytes=len(reference),
                                 appended_starter_text=tail,
                                 starter_new_behavior="Only3UNSUPPORTED endpoint stubs; exact legacy baseline prefix")
    expected_bytes = sum(len(c["stdout"].encode()) + 1 for c in cases)
    public_bytes = sum(len(c["stdout"].encode()) + 1 for c in examples)
    assert expected_bytes < 1048576
    provenance = dict(
        family_count=1, variant_count=4, naming="descriptive only; no naming treatment", cases=len(cases),
        populations=dict(inherited_legacy=64, initial_source_programs=95, initial_ast_checks=95,
                         initial_compiled_checks=95, late_two_runs=10, direct_ir=19, raw_ir_framing=1,
                         precall_supplement_programs=8, precall_supplement_checks=16, public_examples=8),
        mode_counts=dict(Counter(c["stdin"].split()[0] for c in cases)),
        origins="Synthetic agent-authored contract/grammar/fuel/direct-IR cases; no production incidents; exact origins in qa/case-origins.json",
        independence="Native gold uses flat storage/control machines. Evaluator oracle authored separately uses high-level frames/cells and declarative compiler analysis. Its AST and IR execution intentionally share the value/application/wind semantic kernel; they are not two independent semantic oracles.",
        shared_native_generator="All4 native languages are translations from one generator; their agreement is not4 independent implementations.",
        precall_amendment=dict(original_draft_cases=283, registered_or_model_scored=False,
            original95_inputs_unchanged=True, additions=16,
            reason="Normally executing reject-K-as-CALLCC-procedure native mutant survived original95sourceprograms; all8 independent supplemental programs admitted without selection before any implementing-model attempt.",
            correction="One hand closure identity13 was subtree-relative;8 preceding LET-initializer nodes make actual serialized lambda ID21 (second lambda22). Original literals, failed check and explicit correction retained; oracle semantics unchanged.",
            evidence="qa/inputs/supplement-hand-correction.json"),
        precall_runner_correction=dict(previous_construction_cases=299, final_cases=300,
            previous_revision="qa/construction-revisions/299-initial", model_scoring_before_correction=False,
            reason="Independent valid-mode4 internal ASCII CR witness exposed fixed C runner exit139 from truncation at firstCR. Fixed runner repaired and independently gated before any V6 implementing-model call.",
            case_added="ir-internal-CR-mode4", expected_source="qa/raw-cr-oracle/raw-cr-expected.json",
            initial_red="qa/inputs/raw-cr-counterexample-red.json",
            note="Routing defect is a harness/construction finding, not a model error. Valid CR parsing is also a published editable-VM obligation. IR rejection cannot establish semantic difficulty."),
        direct_ir_ambiguity_review="All19 individually reviewed; no ambiguous multi-category expected reason identified; no case dropped or oracle answer changed.",
        public_examples="8 fresh inputs, hand-observable derivations retained before trusted Docker oracle; disjoint exact stdin from all300hidden inputs",
        output=dict(expected_whole_hidden_stream_bytes=expected_bytes, public_stream_bytes=public_bytes,
                    capture_limit_bytes=1048576, observed_expected_headroom_bytes=1048576-expected_bytes,
                    maximum_expected_line_bytes=max(len(c["stdout"].encode()) for c in cases),
                    whole_stream_program_seconds=30, no_batching=True, no_lossy_summaries=True,
                    domain_bound="CONTROL_API: each complete mode5 line below262144ASCII bytes; this finite full-case stream measured separately"),
        sources=sources,
        snapshot_manifests=["qa/oracle-input-manifest.json", "qa/supplement-input-manifest.json", "qa/native-input-manifest.json"],
        limitations="One related task family, paired AST/IR checks and clustered fuel cases;300cases are not300 independent problems. Common agent authorship and cross-language native translation remain shared-error risks. Passing finite fixtures/mutants is not a full-domain proof.")
    files[FAMILY / "provenance.json"] = encode(provenance)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture-native", action="store_true")
    parser.add_argument("--revision-reason")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.capture_native:
        snapshot_native(args.revision_reason)
        print("Captured held native/public inputs; no programs executed")
        return
    files = authored_files()
    drift = []
    for path, text in files.items():
        if args.check:
            if not path.is_file() or path.read_bytes() != text.encode("utf-8"):
                drift.append(str(path.relative_to(ROOT)))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text.encode("utf-8"))
    if drift:
        raise SystemExit("Catalog drift: " + ", ".join(drift))
    print(f"{'Checked' if args.check else 'Wrote'}{len(files)} artifacts; one family,300hidden,8public,4variants")


if __name__ == "__main__":
    main()
