"""Private V10 linked behavioral observer; candidate text is parsed as data only."""
import functools
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def _load(name, path):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, path); module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module; spec.loader.exec_module(module)
    return sys.modules[name]


_oracle = _load('_langbench_v10_linked_behavior_oracle', HERE / 'oracle.py')
_validation = _load('_langbench_v10_linked_graph_validation', HERE / 'legacy/validation.py')
_eligibility = json.loads((HERE / 'eligibility.json').read_text())
_old = _oracle.old


@functools.lru_cache(maxsize=256)
def _truth(stdin): return _oracle.derive(stdin)


def _parse_linked(text, node_count):
    r = _old.Reader(_old.numeric_tokens(text)); marker = r.take(0, 1)
    if marker:
        error = r.take(0, node_count - 1), r.take(1, 7); r.done()
        return dict(compile_error=error)
    runs = []
    for _ in range(r.take(1, 2)):
        linked = r.block(); obs = linked.block(); observable = _validation.parse_observable(obs); obs.done()
        used, count = linked.take(0, 16392), linked.take(0, 32784); events = []
        for _ in range(count):
            kind, node = linked.take(0, 1), linked.take(0, node_count - 1)
            detail = linked.take(0, 16391 if kind == 0 else 127)
            events.append((kind, node, detail))
        linked.done(); runs.append(dict(observable=observable, late_used=used, events=events))
    r.done()
    return dict(runs=runs)


def observe(stdin, expected, actual):
    digest = hashlib.sha256(stdin.encode()).hexdigest()
    eligibility = _eligibility['cases'].get(digest)
    result = dict(exact_success=False, behavioral_success=False, strict_semantic_failure=False,
                  complete_semantic_output=False, nontrivial_feature_success=False,
                  nontrivial_feature_eligible=bool(eligibility and eligibility['eligible']),
                  raw_whole_line_identity=isinstance(actual, str) and isinstance(expected, str) and actual.rstrip('\n') == expected.rstrip('\n'),
                  classification='malformed_or_incomplete', witness=None)
    try:
        truth = _truth(stdin)
        _oracle.require(_old.numeric_tokens(expected) == _old.numeric_tokens(truth['stdout']), 'expected fixture differs from independent oracle')
        if truth['mode'] != 5:
            rr = _old.Reader(_old.numeric_tokens(actual)); claimed = _validation.parse_observable(rr); rr.done()
            reference = _validation.observable(truth['stdout']); behavior = _validation.same_behavior(reference, claimed)
            exact = behavior and reference.tokens == claimed.tokens
            has_limit = reference.status == 3 or claimed.status == 3
            result.update(exact_success=exact, behavioral_success=behavior, strict_semantic_failure=not behavior and not has_limit,
                          complete_semantic_output=True, nontrivial_feature_success=False,
                          classification='correct' if exact else 'equivalent_steps_or_identity_labels' if behavior else 'limit_related_excluded' if has_limit else 'wrong_complete_semantics')
            return result
        bundle, inputs = _oracle.parse(stdin); actual_value = _parse_linked(actual, len(bundle.nodes))
        reference = [_validation.observable(r['observable']) for r in truth.get('runs', [])]
        claims = actual_value.get('runs', [])
        has_limit = any(o.status == 3 for o in reference) or any(r['observable'].status == 3 for r in claims)
        result['complete_semantic_output'] = True
        if 'compile_error' in truth or 'compile_error' in actual_value:
            agrees = truth.get('compile_error') == actual_value.get('compile_error')
            result.update(exact_success=agrees, behavioral_success=agrees, strict_semantic_failure=not agrees and not has_limit,
                          classification='correct_compile_error' if agrees else 'limit_related_excluded' if has_limit else 'wrong_legal_compile_existence_or_error')
            # Typed compiler/link errors never supply positive feature eligibility.
            if not agrees: result['witness'] = dict(expected_compile_error=truth.get('compile_error'), actual_compile_error=actual_value.get('compile_error'))
            return result
        same_count = len(reference) == len(claims)
        observations_agree = same_count and all(_validation.same_behavior(a, b['observable']) for a, b in zip(reference, claims))
        routing_agrees = same_count and all(a['late_used'] == b['late_used'] and a['events'] == b['events'] for a, b in zip(truth['runs'], claims))
        behavior = observations_agree and routing_agrees
        exact = behavior and all(a.tokens == b['observable'].tokens for a, b in zip(reference, claims))
        result.update(exact_success=exact, behavioral_success=behavior,
                      strict_semantic_failure=not behavior and not has_limit,
                      nontrivial_feature_success=behavior and bool(eligibility and eligibility['eligible']),
                      classification='correct' if exact else 'equivalent_steps_or_identity_labels' if behavior else 'limit_related_excluded' if has_limit else 'wrong_routing_or_late_effects' if observations_agree else 'wrong_complete_semantics')
        if not behavior:
            result['witness'] = dict(expected_stdout=truth['stdout'], actual_stdout=actual,
                                     observations_agree=observations_agree, routing_agrees=routing_agrees)
        return result
    except (_old.Invalid, ValueError, IndexError, KeyError, TypeError, OverflowError) as error:
        result.update(exact_success=False, behavioral_success=False, strict_semantic_failure=False,
                      complete_semantic_output=False, nontrivial_feature_success=False,
                      witness=dict(reason=str(error)))
        return result
