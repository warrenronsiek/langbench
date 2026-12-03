"""Evaluator-only spreadsheet maintenance authoring. Native programs run only in Docker."""
import ast
import json
import random
import runpy
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SUPPORT = runpy.run_path(str(ROOT / "native.py"))
Emitter, shorten = SUPPORT["NativeEmitter"], SUPPORT["shorten"]
FAMILY = "incremental-sheet"
SEED = 20261103

DEPENDENCIES = """
for cell in range(cell_count):
    dependency_masks[cell] = 1 << cell
    if cell_types[cell] == 1:
        for term_index in range(formula_lengths[cell]):
            term = formulas[cell * 16 + term_index]
            if term >= 100 and term < 100 + cell_count:
                dependency_masks[cell] |= 1 << (term - 100)
for pivot in range(cell_count):
    for cell in range(cell_count):
        if (dependency_masks[cell] & (1 << pivot)) != 0:
            dependency_masks[cell] |= dependency_masks[pivot]
"""

EVALUATE = """
for cell in range(cell_count):
    evaluated_status[cell] = 0
    evaluated_values[cell] = 0
    if cell_types[cell] == 0:
        evaluated_status[cell] = 1
        evaluated_values[cell] = literal_values[cell]
for evaluation_pass in range(cell_count):
    for cell in range(cell_count):
        if evaluated_status[cell] != 0:
            continue
        ready = 1
        for term_index in range(formula_lengths[cell]):
            term = formulas[cell * 16 + term_index]
            if term >= 100 and term < 100 + cell_count:
                if evaluated_status[term - 100] == 0:
                    ready = 0
        if ready == 0:
            continue
        stack_count = 0
        malformed = 0
        for term_index in range(formula_lengths[cell]):
            term = formulas[cell * 16 + term_index]
            if malformed != 0:
                continue
            if term < 100:
                stack_values[stack_count] = term
                stack_status[stack_count] = 1
                stack_count += 1
            elif term < 200:
                stack_values[stack_count] = evaluated_values[term - 100]
                stack_status[stack_count] = evaluated_status[term - 100]
                stack_count += 1
            else:
                arity = 2
                if term == 206 or term == 210:
                    arity = 3
                if term == 209:
                    arity = 1
                if stack_count < arity:
                    malformed = 1
                    continue
                left_slot = stack_count - arity
                left = stack_values[left_slot]
                right = stack_values[left_slot + arity - 1]
                answer_status = 1
                for operand in range(arity):
                    if answer_status == 1 and stack_status[left_slot + operand] != 1:
                        answer_status = stack_status[left_slot + operand]
                answer_value = 0
                if answer_status == 1:
                    if term == 200:
                        answer_value = left + right
                    elif term == 201:
                        answer_value = left - right
                    elif term == 202:
                        answer_value = left * right
                    elif term == 203:
                        if right == 0:
                            answer_status = 2
                        else:
                            answer_value = quotient(left, right)
                    elif term == 204:
                        answer_value = min(left, right)
                    elif term == 205:
                        answer_value = max(left, right)
                    elif term == 206:
                        if left != 0:
                            answer_value = stack_values[left_slot + 1]
                        else:
                            answer_value = right
                    elif term == 207:
                        if left == right:
                            answer_value = 1
                    elif term == 208:
                        if left < right:
                            answer_value = 1
                    elif term == 209:
                        answer_value = left
                        if left < 0:
                            answer_value = -left
                    elif term == 210:
                        lower = min(stack_values[left_slot + 1], right)
                        upper = max(stack_values[left_slot + 1], right)
                        answer_value = max(lower, min(upper, left))
                    answer_value = max(-1000, min(1000, answer_value))
                stack_count = left_slot + 1
                stack_values[left_slot] = answer_value
                stack_status[left_slot] = answer_status
        if malformed != 0 or stack_count != 1:
            evaluated_status[cell] = 3
        else:
            evaluated_status[cell] = stack_status[0]
            evaluated_values[cell] = stack_values[0]
for cell in range(cell_count):
    if evaluated_status[cell] == 0:
        evaluated_status[cell] = 4
"""

INITIAL = """
cell_count = tokens[0]
operation_count = tokens[1]
cell_types = [0] * 6
literal_values = [0] * 6
formula_lengths = [0] * 6
formulas = [0] * 96
generations = [0] * 6
cache_valid = [0] * 6
cache_values = [0] * 6
cache_status = [0] * 6
dependency_masks = [0] * 6
evaluated_values = [0] * 6
evaluated_status = [0] * 6
stack_values = [0] * 32
stack_status = [0] * 32
for cell in range(cell_count):
    literal_values[cell] = tokens[2 + cell]
cursor = 2 + cell_count
"""

COMMANDS = """
record_kind = tokens[cursor]
payload_length = tokens[cursor + 1]
payload_start = cursor + 2
cursor = payload_start + payload_length
changed_mask = 0
if record_kind == 0:
    cell = tokens[payload_start]
    cell_types[cell] = 0
    literal_values[cell] = tokens[payload_start + 1]
    formula_lengths[cell] = 0
    generations[cell] += 1
    changed_mask = 1 << cell
    emit('W')
    emit_number(cell)
    emit_number(generations[cell])
elif record_kind == 1:
    cell = tokens[payload_start]
    cell_types[cell] = 1
    formula_lengths[cell] = tokens[payload_start + 1]
    for term_index in range(formula_lengths[cell]):
        formulas[cell * 16 + term_index] = tokens[payload_start + 2 + term_index]
    generations[cell] += 1
    changed_mask = 1 << cell
    emit('W')
    emit_number(cell)
    emit_number(generations[cell])
elif record_kind == 2:
    query_cell = tokens[payload_start]
elif record_kind == 3 or record_kind == 5:
    changed_mask = 0
elif record_kind == 4:
    cell = tokens[payload_start]
    emit('C')
    if generations[cell] == tokens[payload_start + 1]:
        cell_types[cell] = 0
        literal_values[cell] = tokens[payload_start + 2]
        formula_lengths[cell] = 0
        generations[cell] += 1
        changed_mask = 1 << cell
        emit_number(1)
    else:
        emit_number(0)
    emit_number(generations[cell])
"""

PATCH_PARSE = """
elif record_kind == 8:
    patch_rejected = 0
    guard_failure = -1
    for cell in range(cell_count):
        saved_types[cell] = cell_types[cell]
        saved_values[cell] = literal_values[cell]
        saved_lengths[cell] = formula_lengths[cell]
    for slot in range(96):
        saved_formulas[slot] = formulas[slot]
    patch_count = tokens[payload_start]
    patch_cursor = payload_start + 1
    for update_index in range(patch_count):
        update_kind = tokens[patch_cursor]
        cell = tokens[patch_cursor + 1]
        expected_generation = tokens[patch_cursor + 2]
        update_length = tokens[patch_cursor + 3]
        if expected_generation != -1 and expected_generation != generations[cell]:
            if guard_failure == -1:
                guard_failure = update_index
        cell_types[cell] = update_kind
        if update_kind == 0:
            literal_values[cell] = tokens[patch_cursor + 4]
            formula_lengths[cell] = 0
        else:
            formula_lengths[cell] = update_length
            for term_index in range(update_length):
                formulas[cell * 16 + term_index] = tokens[patch_cursor + 4 + term_index]
        changed_mask |= 1 << cell
        patch_cursor += 4 + update_length
"""

PATCH_FINISH = """
if record_kind == 8:
    bad_cell = -1
    for cell in range(cell_count):
        if (changed_mask & (1 << cell)) != 0 and evaluated_status[cell] != 1:
            if bad_cell == -1:
                bad_cell = cell
    emit('P')
    if guard_failure != -1:
        patch_rejected = 1
        emit_number(0)
        emit_number(1)
        emit_number(guard_failure)
        emit_number(0)
    elif bad_cell != -1:
        patch_rejected = 1
        emit_number(0)
        emit_number(2)
        emit_number(bad_cell)
        emit_number(evaluated_status[bad_cell])
    else:
        emit_number(1)
        emit_number(0)
        emit_number(changed_mask)
        emit_number(0)
        for cell in range(cell_count):
            if (changed_mask & (1 << cell)) != 0:
                generations[cell] += 1
    if patch_rejected == 1:
        for cell in range(cell_count):
            cell_types[cell] = saved_types[cell]
            literal_values[cell] = saved_values[cell]
            formula_lengths[cell] = saved_lengths[cell]
        for slot in range(96):
            formulas[slot] = saved_formulas[slot]
        changed_mask = 0
"""

OBSERVE = """
for cell in range(cell_count):
    if (dependency_masks[cell] & changed_mask) != 0:
        cache_valid[cell] = 0
if record_kind == 2:
    was_hit = cache_valid[query_cell]
    newly_evaluated = 0
    if was_hit == 0:
        for cell in range(cell_count):
            if (dependency_masks[query_cell] & (1 << cell)) != 0:
                if cache_valid[cell] == 0:
                    newly_evaluated += 1
                    cache_valid[cell] = 1
                    cache_status[cell] = evaluated_status[cell]
                    cache_values[cell] = evaluated_values[cell]
    emit('E')
    emit_number(query_cell)
    emit_number(cache_status[query_cell])
    emit_number(cache_values[query_cell])
    emit_number(was_hit)
    emit_number(newly_evaluated)
elif record_kind == 3:
    emit('S')
    emit_number(cell_count)
    for cell in range(cell_count):
        emit_number(generations[cell])
        emit_number(cache_valid[cell])
        if cache_valid[cell] != 0:
            emit_number(cache_status[cell])
            emit_number(cache_values[cell])
        else:
            emit_number(0)
            emit_number(0)
elif record_kind == 5:
    emit('A')
    emit_number(cell_count)
    for cell in range(cell_count):
        emit_number(dependency_masks[cell])
"""

FINAL = """
emit('F')
emit_number(cell_count)
for cell in range(cell_count):
    emit_number(cell_types[cell])
    emit_number(formula_lengths[cell])
    emit_number(generations[cell])
    emit_number(cache_valid[cell])
    if cache_valid[cell] != 0:
        emit_number(cache_status[cell])
        emit_number(cache_values[cell])
    else:
        emit_number(0)
        emit_number(0)
    if cell_types[cell] == 0:
        emit_number(literal_values[cell])
    else:
        for term_index in range(formula_lengths[cell]):
            emit_number(formulas[cell * 16 + term_index])
"""


def program(patched):
    initial = INITIAL
    commands = COMMANDS
    evaluator_test = "record_kind == 2"
    finish = ""
    if patched:
        initial += "saved_types = [0] * 6\nsaved_values = [0] * 6\nsaved_lengths = [0] * 6\nsaved_formulas = [0] * 96\n"
        commands += PATCH_PARSE
        evaluator_test += " or record_kind == 8"
        finish = PATCH_FINISH + DEPENDENCIES
    commands += "else:\n    emit('U')\n    emit_number(record_kind)\n"
    body = commands + DEPENDENCIES
    body += "if " + evaluator_test + ":\n" + textwrap.indent(EVALUATE, "    ")
    body += finish + OBSERVE
    return initial + "for operation_index in range(operation_count):\n" + textwrap.indent(body, "    ") + FINAL


def encode(initial, commands):
    return " ".join(map(str, [len(initial), len(commands), *initial,
        *[part for kind, payload in commands for part in [kind, len(payload), *payload]]]))


def patch(updates):
    return (8, [len(updates), *[x for kind, cell, generation, terms in updates
                              for x in [kind, cell, generation, len(terms), *terms]]])


def oracle(line):
    """Immutable definitions + graph path search + recursive expression evaluation.

    Native code uses flat arrays, fixed-point ready scheduling and stack buffers.
    Cache invalidation here filters a cache dictionary using recomputed closure sets.
    """
    tokens = list(map(int, line.split()))
    count, operations = tokens[:2]
    definitions = [(0, (value,)) for value in tokens[2:2 + count]]
    generations = [0] * count
    cache = {}
    cursor, output = 2 + count, []

    def closure(cell, state):
        reached, pending = set(), [cell]
        while pending:
            current = pending.pop()
            if current in reached:
                continue
            reached.add(current)
            kind, terms = state[current]
            if kind:
                pending += [term - 100 for term in terms if 100 <= term < 100 + count]
        return reached

    def cyclic(cell, state, trail=()):
        if cell in trail:
            return True
        kind, terms = state[cell]
        return bool(kind and any(cyclic(term - 100, state, (*trail, cell))
                                 for term in terms if 100 <= term < 100 + count))

    def value(cell, state):
        if cyclic(cell, state):
            return (4, 0)
        kind, terms = state[cell]
        if kind == 0:
            return (1, terms[0])
        stack = []
        for term in terms:
            if term < 100:
                stack.append((1, term))
            elif term < 200:
                stack.append(value(term - 100, state))
            else:
                arity = 3 if term in (206, 210) else 1 if term == 209 else 2
                if len(stack) < arity:
                    return (3, 0)
                operands, stack = stack[-arity:], stack[:-arity]
                error = next((status for status, _ in operands if status != 1), None)
                if error is not None:
                    stack.append((error, 0)); continue
                args = [v for _, v in operands]
                left, right = args[0], args[-1]
                if term == 203 and right == 0:
                    stack.append((2, 0)); continue
                if term == 200: answer = left + right
                elif term == 201: answer = left - right
                elif term == 202: answer = left * right
                elif term == 203: answer = (abs(left) // abs(right)) * (-1 if (left < 0) != (right < 0) else 1)
                elif term == 204: answer = min(args)
                elif term == 205: answer = max(args)
                elif term == 206: answer = args[1] if left else args[2]
                elif term == 207: answer = int(left == right)
                elif term == 208: answer = int(left < right)
                elif term == 209: answer = abs(left)
                else: answer = sorted([args[0], min(args[1:]), max(args[1:])])[1]
                stack.append((1, max(-1000, min(1000, answer))))
        return stack[0] if len(stack) == 1 else (3, 0)

    for _ in range(operations):
        kind, length = tokens[cursor:cursor + 2]
        payload = tokens[cursor + 2:cursor + 2 + length]
        cursor += length + 2
        changed = set()
        if kind in (0, 1, 4):
            cell = payload[0]
            accepted = kind != 4 or generations[cell] == payload[1]
            if accepted:
                definitions[cell] = (1, tuple(payload[2:])) if kind == 1 else (0, (payload[-1],))
                generations[cell] += 1
                changed.add(cell)
            output += ["C", int(accepted), generations[cell]] if kind == 4 else ["W", cell, generations[cell]]
        elif kind == 8:
            candidate = list(definitions)
            first_bad_guard = None
            pos = 1
            for index in range(payload[0]):
                update_kind, cell, expected, term_count = payload[pos:pos + 4]
                terms = tuple(payload[pos + 4:pos + 4 + term_count])
                pos += 4 + term_count
                if expected != -1 and expected != generations[cell] and first_bad_guard is None:
                    first_bad_guard = index
                candidate[cell] = (update_kind, terms)
                changed.add(cell)
            bad = next(((cell, value(cell, candidate)[0]) for cell in sorted(changed)
                        if value(cell, candidate)[0] != 1), None)
            if first_bad_guard is not None:
                output += ["P", 0, 1, first_bad_guard, 0]; changed.clear()
            elif bad is not None:
                output += ["P", 0, 2, *bad]; changed.clear()
            else:
                definitions = candidate
                for cell in changed: generations[cell] += 1
                output += ["P", 1, 0, sum(1 << cell for cell in changed), 0]
        elif kind == 2:
            cell = payload[0]
            hit = int(cell in cache)
            missing = sorted(closure(cell, definitions) - cache.keys()) if not hit else []
            for current in missing: cache[current] = value(current, definitions)
            output += ["E", cell, *cache[cell], hit, len(missing)]
        elif kind == 3:
            output += ["S", count]
            for cell in range(count): output += [generations[cell], int(cell in cache), *cache.get(cell, (0, 0))]
        elif kind == 5:
            output += ["A", count, *[sum(1 << ref for ref in closure(cell, definitions)) for cell in range(count)]]
        else:
            output += ["U", kind]
        if changed:
            cache = {cell: cached for cell, cached in cache.items()
                     if not closure(cell, definitions) & changed}
    output += ["F", count]
    for cell, (kind, terms) in enumerate(definitions):
        output += [kind, len(terms) if kind else 0, generations[cell], int(cell in cache),
                   *cache.get(cell, (0, 0)), *terms]
    return " ".join(map(str, output))


CONTRACT = """# Atomic guarded patches for the existing spreadsheet service

The supplied public source and API.md define the legacy service. Preserve ALL of
its existing observable behavior, including formulas, error precedence, caches,
generation increments, receipts, and final snapshots. The change below extends
that service; it does not replace its source-defined legacy semantics.

Implement record kind8, PATCH. Its payload is `K`, then K updates. Each update is
`kind cell expected_generation L` followed by L terms. Update kind0 writes a
literal (L=1); kind1 installs an existing RPN formula (L=0..15). K is0..6. Cell IDs,
terms and values use the existing bounds. expected_generation is -1 (unguarded)
or0..120. Every record envelope is complete and its payload_length is exact.

The whole patch is atomic. Check EVERY guard against generations at entry to the
patch, even when a later update overwrites the same cell. Last update wins for
the final definition of a repeated cell. Do not increment generations while
staging. Evaluate the final simultaneous definitions using legacy evaluation
semantics, without warming or changing any cache. Reject if ANY touched cell's
status is not1; pre-existing errors in untouched/unreferenced cells alone do not
reject a patch. Intermediate staged errors/cycles do not reject a valid final state.

On rejection restore all definitions, generations, caches and dependency state.
Guard mismatch has priority: return `P 0 1 i 0` for the first failing update index.
Otherwise return `P 0 2 c status` for the smallest failing touched cell ID. On
success increment each distinct touched cell's generation exactly once, invalidate
its transitive dependents as the existing service does, and emit `P 1 0 mask 0`,
where mask is the touched-cell bitset. A successful empty patch has mask0 and no
side effects. All legacy records and final snapshot formatting remain unchanged.

Each line is independent. Bounds:1..6cells,0..60record envelopes,initial and literal
values -50..50, formula length0..15. Formula terms are literals -50..50, references
100+cellID, or existing operators200..210. Existing inputs may contain malformed
RPN or cycles; their meaning remains defined by the visible legacy source.
For EVERY envelope, payload_length is 0..115, record kind is 0..255, and every
payload integer is in -1000..1000 (including ignored/unknown fields). Recognized
record payloads follow the exact layouts above or in API.md; no extra fields.
Only valid complete record encodings are supplied. Arithmetic intermediates are
bounded by the existing per-operator saturation; do not invent new overflow rules.
"""

API = """# Visible legacy API map

`solve(line)` consumes `cell_count record_count initial_values...`, then envelopes
`kind payload_length payload...`. It returns the legacy single-space token stream.
Each line resets state. Read the supplied implementation for all behavior.

0 LITERAL: cell value. 1 FORMULA: cell L terms... . 2 EVALUATE: cell.
3 CACHE_SNAPSHOT: empty payload. 4 COMPARE_AND_SET: cell generation literal.
5 DEPENDENCY_AUDIT: empty payload. Unrecognized envelopes are skipped with U kind.
RPN literals are -50..50, cell references100+ID; operators200ADD,201SUB,202MUL,
203DIV,204MIN,205MAX,206CHOOSE,207EQ,208LT,209ABS,210CLAMP.
Status codes and precedence, eager behavior, saturation, cache miss counting,
generation changes, and all output formats are defined by the public source.
The runner is fixed and calls solve once for each input line.
Universal envelope bounds: record kind0..255, payload_length0..115, every payload
integer -1000..1000. Stricter field bounds apply; known payload layouts are exact.
"""


def inputs():
    rng = random.Random(SEED)
    visible = [
        encode([1, 2], [(1, [0, 1, 101]), (2, [0]), patch([(1, 1, 0, [100]), (0, 0, 1, [7])]), (2, [1]), (3, [])]),
        encode([3, 4], [(2, [0]), patch([(0, 0, 0, [8]), (0, 0, 0, [9])]), (2, [0]), (3, [])]),
        encode([2, 4], [(2, [0]), patch([(1, 0, -1, [1, 0, 203])]), (3, []), (2, [0])]),
    ]
    regression = [encode([0], []), encode([1], [(1, [0, 1, 100]), (2, [0]), (3, []), (5, [])]),
                  encode([2], [(255, [-1000, 1000]), (2, [0]), (3, [])])]
    feature = [
        encode([1, 2, 3], [(1, [0, 1, 101]), (1, [1, 1, 102]), (2, [0]), patch([(0, 2, -1, [8])]), (2, [0]), (3, []), (5, [])]),
        encode([3, 4], [(2, [0]), patch([(0, 0, 1, [8]), (0, 1, 0, [9])]), (3, [])]),
        encode([3, 4], [(1, [1, 1, 101]), patch([(0, 0, 0, [5])]), (3, []), (2, [0])]),
        encode([1, 2], [patch([(1, 0, -1, [101]), (1, 1, -1, [100])]), (5, []), (2, [1])]),
        encode([1, 2], [patch([]), (3, []), patch([(1, 1, 0, []), (0, 1, 0, [5])]), (2, [1])]),
    ]

    def expression(count):
        if rng.random() < .2: return rng.choice([[], [200], [1, 2], [100 + rng.randrange(count), 203]])
        terms = [rng.choice([rng.randint(-9, 9), 100 + rng.randrange(count)])]
        for _ in range(rng.randrange(4)):
            operator = rng.randrange(200, 211)
            if operator != 209: terms += [rng.choice([rng.randint(-9, 9), 100 + rng.randrange(count)])]
            if operator in (206, 210): terms += [rng.randint(-5, 5)]
            terms.append(operator)
        return terms

    for population, allow_patch, wanted in ((regression, False, 40), (feature, True, 80)):
        while len(population) < wanted:
            count = rng.randint(1, 6)
            initial = [rng.randint(-50, 50) for _ in range(count)]
            commands = []
            for _ in range(rng.randint(15, 55)):
                kind = rng.choice([0, 1, 2, 2, 3, 4, 5, 8, 8] if allow_patch else [0, 1, 2, 2, 3, 4, 5])
                cell = rng.randrange(count)
                if kind == 0: command = (0, [cell, rng.randint(-50, 50)])
                elif kind == 1:
                    terms = expression(count); command = (1, [cell, len(terms), *terms])
                elif kind == 2: command = (2, [cell])
                elif kind in (3, 5): command = (kind, [])
                elif kind == 4: command = (4, [cell, rng.randrange(5), rng.randint(-50, 50)])
                else:
                    updates = []
                    for _ in range(rng.randrange(7)):
                        update_kind = rng.randrange(2)
                        updates.append((update_kind, rng.randrange(count), rng.choice([-1, -1, 0, 1, 2]),
                                        expression(count) if update_kind else [rng.randint(-50, 50)]))
                    command = patch(updates)
                commands.append(command)
            if allow_patch and not any(kind == 8 for kind, _ in commands): commands.append(patch([(0, 0, -1, [6])]))
            line = encode(initial, commands)
            if line not in visible and line not in regression and line not in feature:
                population.append(line)
    return visible, regression, feature


def authored_files():
    visible, regression, feature = inputs()
    cases = [{"id": f"{kind}-{i:03}", "kind": kind,
              "requirement": "legacy-source-obligations" if kind == "regression" else "atomic-patch-legacy-interactions",
              "stdin": line, "stdout": oracle(line)}
             for kind, lines in (("regression", regression), ("feature", feature))
             for i, line in enumerate(lines)]
    examples = [{"id": f"public-{i}", "kind": "feature", "requirement": "visible-patch-example",
                 "stdin": line, "stdout": oracle(line)} for i, line in enumerate(visible)]
    request = CONTRACT + "\nVisible examples:\n" + "".join(f'- `{c["stdin"]}` => `{c["stdout"]}`\n' for c in examples)
    mutations = [
        {"id": "guard-off-by-one", "old": "expected_generation != generations[cell]:",
         "new": "expected_generation != generations[cell] + 1:"},
        {"id": "count-updates-not-distinct-cells",
         "old": "if changed_mask & 1 << cell != 0:\n                        generations[cell] += 1",
         "new": "if changed_mask & 1 << cell != 0:\n                        generations[cell] += patch_count"},
        {"id": "rejected-patch-dirties-cache",
         "old": "formulas[slot] = saved_formulas[slot]\n                changed_mask = 0",
         "new": "formulas[slot] = saved_formulas[slot]\n                changed_mask = changed_mask"},
    ]
    provenance = {
        "origin": "fresh synthetic source-defined maintenance excerpt before v3 calls",
        "seed": SEED,
        "authoring": "author_sheet.py and self-contained native.py; generated programs run only in Docker",
        "legacy_obligations": "Supplied source and API.md; regression cases use only unchanged legacy operations.",
        "new_obligations": "contract.md atomic guarded patch; coupled legacy-error/cache/version interactions",
        "oracle_independence": "Immutable definition tuples, recursive graph path cycle search and recursive RPN evaluation with dictionary cache, versus flat-array iterative readiness scheduling and bitset cache invalidation.",
        "input_bound": "Every envelope publicly bounded to payload<=115, kind0..255, every payload integer -1000..1000; recognized layouts exact with stricter field bounds. At most60 envelopes plus header: <7500 integer tokens, <50000 bytes; C parser32768 tokens/131072 bytes.",
        "storage_bound": "6cells*16terms=96; formula stack<=15 operands; native stack32; <=6 dependency bits.",
        "output_bound": "At most60 legacy cache snapshots*26 tokens plus full final definitions<140 tokens and other receipts; <10000 numeric output tokens, <131072 bytes per line. Retained whole hidden/public stream is separately checked under131072 sandbox capture.",
        "limitations": "Finite authored cases and known faults, common authoring/native emission; no exhaustive equivalence or universal language claim.",
    }
    files = {ROOT / FAMILY / "task.json": json.dumps({"id": FAMILY, "title": "Atomic patches in the existing incremental spreadsheet", "cases": cases, "examples": examples}, indent=2) + "\n",
             ROOT / FAMILY / "contract.md": request,
             ROOT / FAMILY / "mutations.json": json.dumps(mutations, indent=2) + "\n",
             ROOT / FAMILY / "provenance.json": json.dumps(provenance, indent=2) + "\n"}
    for language, extension in {"python": "py", "javascript": "mjs", "rust": "rs", "c": "h"}.items():
        manifest = SUPPORT["MANIFESTS"][language]
        runner = SUPPORT["RUNNERS"][language]
        for naming in ("descriptive", "short"):
            directory = ROOT / FAMILY / "variants" / language / naming
            files[directory / "variant.json"] = json.dumps({**manifest, "task": FAMILY, "naming": naming}, indent=2) + "\n"
            files[directory / "starter" / runner["name"]] = runner["source"]
            files[directory / "starter/API.md"] = API
            for role, patched in (("starter", False), ("reference", True)):
                body = program(patched)
                source = Emitter(body, language).emit()
                files[directory / role / manifest["source"]] = shorten(source, body) if naming == "short" else source
    return files


def main():
    files = authored_files()
    if "--check" in sys.argv:
        changed = [str(p) for p, text in files.items() if not p.is_file() or p.read_text() != text]
        if changed: raise SystemExit("Sheet fixture drift: " + ", ".join(changed))
        print(f"Verified {len(files)} sheet artifacts.")
    else:
        for path, text in files.items():
            path.parent.mkdir(parents=True, exist_ok=True); path.write_text(text)
        print(f"Wrote {len(files)} sheet artifacts.")


if __name__ == "__main__":
    main()
