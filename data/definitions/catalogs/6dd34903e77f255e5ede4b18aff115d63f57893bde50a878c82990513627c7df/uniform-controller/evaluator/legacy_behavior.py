"""Independent semantic interpretation of complete controller answers.

Root-authored from the public contract, without native feature source. Any winning
complete table or valid losing certificate is accepted. Stored canonical oracle
answers decide NONE/existence; no synthesis is rerun while analyzing submissions.
"""

from pathlib import Path
import importlib.util
import json
import re
import sys

_spec = importlib.util.spec_from_file_location('v10_fair_legacy_behavior_oracle', Path(__file__).with_name('legacy_oracle.py'))
oracle = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = oracle
_spec.loader.exec_module(oracle)


class Fields:
    def __init__(self, text):
        parts = text.split()
        if not parts or any(re.fullmatch(r'-?[0-9]+', p) is None or len(p) > 12 for p in parts):
            raise ValueError('noninteger or empty answer')
        self.values = [int(p) for p in parts]
        self.i = 0

    def take(self, low=None, high=None):
        if self.i >= len(self.values):
            raise ValueError('missing field')
        value = self.values[self.i]
        self.i += 1
        if (low is not None and value < low) or (high is not None and value > high):
            raise ValueError('field bound')
        return value

    def done(self):
        if self.i != len(self.values):
            raise ValueError('extra fields')

    def sequence(self, size):
        length = self.take(0, size)
        return tuple(self.take(0, size - 1) for _ in range(length))


def claimed_certificate(fields, game, controller):
    tag = fields.take(0, 2)
    if tag == 1:
        fields.done()
        return oracle.winning(game, controller)
    adjacency, priorities, starts = oracle.graph(game, controller)
    size = len(adjacency)

    def path():
        length = fields.take(1, size)
        return tuple(fields.take(0, len(game.actions) - 1) * controller.k + fields.take(0, controller.k - 1) for _ in range(length))

    prefix = path()
    cycle = path() if tag == 2 else None
    fields.done()
    legal_prefix = bool(starts & (1 << prefix[0])) and all(adjacency[a] & (1 << b) for a, b in zip(prefix, prefix[1:]))
    if not legal_prefix:
        return False
    if tag == 0:
        return adjacency[prefix[-1]] == 0
    return (
        prefix[-1] == cycle[0]
        and all(adjacency[a] & (1 << b) for a, b in zip(cycle, cycle[1:] + cycle[:1]))
        and max(priorities[v] for v in cycle) % 2 == 1
    )


def legacy_behavior(stdin, expected, actual):
    source = Fields(stdin)
    mode = source.take(1, 4)
    n = source.take(0, 20)
    out = Fields(actual)
    truth = Fields(expected)
    if mode == 1:
        got, want = out.sequence(n), truth.sequence(n)
        out.done()
        truth.done()
        return len(got) == len(set(got)) and set(got) == set(want)
    if mode == 2:
        count = out.take(0, n)
        got = [out.sequence(n) for _ in range(count)]
        out.done()
        count = truth.take(0, n)
        want = [truth.sequence(n) for _ in range(count)]
        truth.done()
        return sorted(tuple(sorted(group)) for group in got) == sorted(tuple(sorted(group)) for group in want)
    if mode == 3:
        initial, unsafe = source.take(), source.take()
        actions = [(source.take(), source.take()) for _ in range(n)]
        policy = [source.take() for _ in range(n)]
        source.done()
        safe, reached, path = out.take(0, 1), out.sequence(n), out.sequence(n)
        out.done()
        want_safe, want_reached = truth.take(0, 1), truth.sequence(n)
        if safe != want_safe or len(reached) != len(set(reached)) or set(reached) != set(want_reached):
            return False
        if safe:
            return not path
        return bool(path) and bool(initial & (1 << path[0])) and all(actions[a][policy[a]] & (1 << b) for a, b in zip(path, path[1:])) and (bool(unsafe & (1 << path[-1])) or actions[path[-1]][policy[path[-1]]] == 0)
    clauses, assumption_count = source.take(), source.take()
    assumptions = [source.take() for _ in range(assumption_count)]
    cnf = [tuple(source.take() for _ in range(source.take())) for _ in range(clauses)]
    source.done()
    tag = out.take(0, 1)
    if not tag:
        out.done()
        return expected == '0'
    length = out.take(0, 20)
    if length != n:
        raise ValueError('assignment size')
    assignment = [out.take(0, 1) for _ in range(n)]
    out.done()

    def literal(lit):
        return assignment[abs(lit) - 1] == (lit > 0)

    return all(literal(lit) for lit in assumptions) and all(any(literal(lit) for lit in clause) for clause in cnf)


def observe(stdin, expected, actual):
    exact = actual is not None and actual.strip() == expected.strip()
    result = {'exact_success': exact, 'behavioral_success': False, 'strict_semantic_failure': False, 'complete_semantic_output': False}
    if actual is None:
        return {**result, 'classification': 'missing_output'}
    if expected == 'ERROR':
        return {**result, 'behavioral_success': exact, 'complete_semantic_output': exact, 'classification': 'validation_correct' if exact else 'validation_mismatch'}
    if actual.strip() == 'ERROR':
        return {**result, 'classification': 'unsupported_endpoint_or_validation_error'}
    try:
        mode = int(stdin.split()[0])
        if mode in (1, 2, 3, 4):
            good = legacy_behavior(stdin, expected, actual)
        else:
            mode, game, bound, controller = oracle.decode(stdin)
            fields = Fields(actual)
            if mode == 5:
                tag = fields.take(0, 1)
                if tag == 0:
                    fields.done()
                    good = expected == '0'
                else:
                    k = fields.take(1, bound)
                    action = tuple(fields.take(0, 1) for _ in range(k * game.o))
                    update = tuple(fields.take(0, k - 1) for _ in range(k * game.o))
                    fields.done()
                    controller = oracle.Controller(k, action, update)
                    good = oracle.winning(game, controller)
                    if not good:
                        result['independent_counterexample'] = oracle.format_certificate(oracle.certificate(game, controller), k)
            else:
                good = claimed_certificate(fields, game, controller)
        result.update(
            complete_semantic_output=True,
            behavioral_success=bool(good),
            strict_semantic_failure=mode in (5, 6) and not good,
            classification='exact_correct' if good and exact else 'behaviorally_equivalent' if good else 'semantic_mismatch',
        )
        return result
    except (ValueError, IndexError, TypeError, OverflowError):
        return {**result, 'classification': 'malformed_or_incomplete_output'}


if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    probes = json.loads((here / 'behavior-probes.json').read_text())['probes']
    checked = []
    for probe in probes:
        actual = observe(probe['stdin'], probe['expected'], probe['actual'])
        checked.append({'id': probe['id'], 'result': actual, 'passed': actual['behavioral_success'] == probe['behavior'] and actual['strict_semantic_failure'] == probe['strict']})
    proof = {'all_passed': all(row['passed'] for row in checked), 'probes': checked}
    (here / 'behavior-green.json').write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps(proof, indent=2))
    assert proof['all_passed']
