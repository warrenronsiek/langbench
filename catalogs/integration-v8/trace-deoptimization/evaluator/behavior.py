"""Behavioral comparison of bounded numeric data; never executes candidate code."""
import importlib.util
from pathlib import Path
import sys


def _load(name, filename):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


_core = _load("_langbench_v8_trace_oracle_core", "oracle.py")
_validation = _load("_langbench_v8_trace_oracle_validation", "validation.py")
Invalid, Reader, derive, parse_packet, trace, run_trace, numeric_tokens = (_core.Invalid, _core.Reader, _core.derive, _core.parse_packet, _core.trace, _core.run_trace, _core.numeric_tokens)
observable, parse_observable, same_behavior, validate_trace = (_validation.observable, _validation.parse_observable, _validation.same_behavior, _validation.validate_trace)


def observe(stdin, expected, actual):
    result = {"exact_success": False, "behavioral_success": False,
              "strict_semantic_failure": False, "complete_semantic_output": False,
              "raw_whole_line_identity": isinstance(actual, str) and isinstance(expected, str) and actual.rstrip('\n') == expected.rstrip('\n'),
              "classification": "malformed_or_incomplete", "witness": None}
    try:
        truth = derive(stdin)
        mode, data = parse_packet(stdin)
        r = Reader(numeric_tokens(actual))
        artifact = None
        compile_error = None
        if mode in (1, 4):
            marker = r.take(0, 1)
            if marker == 1:
                compile_error = r.take(1, 4)
                claims = []
            else:
                artifact = trace(r.block())
                claims = []
                for _ in range(2 if mode == 4 else 1):
                    block = r.block()
                    claims.append(parse_observable(block))
                    block.done()
        else:
            claims = [parse_observable(r)]
        r.done()
        executions = []
        if artifact is not None:
            _, description, state, late_a, late_b = data
            if artifact.late_count != description.late:
                raise Invalid("artifact late schema mismatch")
            for late in [late_a] if mode == 1 else [late_a, late_b]:
                validate_trace(artifact, state, late)
                executions.append(observable(run_trace(artifact, state, late)))
        result["complete_semantic_output"] = True
        if "compile_error" in truth or compile_error is not None:
            agrees = truth.get("compile_error") == compile_error
            has_limit = any(text.split()[0] == '3' for text in truth.get("observables", [])) or any(o.status == 3 for o in [*claims, *executions])
            result.update(exact_success=agrees, behavioral_success=agrees,
                          strict_semantic_failure=not agrees and not has_limit,
                          classification="correct_compile_error" if agrees else "limit_related_excluded" if has_limit else "wrong_legal_compile_existence_or_error")
            if not agrees: result["witness"] = {"expected_compile_error": truth.get("compile_error"), "actual_compile_error": compile_error}
            return result
        reference = [observable(text) for text in truth["observables"]]
        outputs_agree = all(same_behavior(a, b) for a, b in zip(reference, claims))
        binding_agrees = all(same_behavior(a, b) for a, b in zip(executions, claims)) if executions else True
        behavior = outputs_agree and binding_agrees
        exact_observables = all(a.tokens == b.tokens for a, b in zip(reference, claims))
        exact_binding = all(a.tokens == b.tokens for a, b in zip(executions, claims)) if executions else True
        has_limit = any(o.status == 3 for o in [*reference, *claims, *executions])
        result.update(exact_success=behavior and exact_observables and exact_binding,
                      behavioral_success=behavior,
                      strict_semantic_failure=not behavior and not has_limit,
                      classification="correct" if behavior and exact_observables and exact_binding else "equivalent_steps_or_identity_labels" if behavior else "limit_related_excluded" if has_limit else "artifact_claim_mismatch" if not binding_agrees else "wrong_complete_semantics")
        if not behavior:
            result["witness"] = {"expected_observables": truth["observables"],
                                 "actual_observables": [' '.join(map(str, c.tokens)) for c in claims],
                                 "artifact_observables": [' '.join(map(str, e.tokens)) for e in executions],
                                 "artifact_binding_agrees": binding_agrees}
        return result
    except (Invalid, ValueError, IndexError, KeyError, TypeError, OverflowError) as failure:
        result.update(exact_success=False, behavioral_success=False,
                      strict_semantic_failure=False, complete_semantic_output=False)
        result["witness"] = {"reason": str(failure)}
        return result
