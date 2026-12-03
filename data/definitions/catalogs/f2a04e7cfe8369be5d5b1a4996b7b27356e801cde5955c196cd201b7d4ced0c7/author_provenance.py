"""Evaluator-only recursive provenance fixtures; generated programs run only in Docker."""
import itertools
import json
import math
import random
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FAMILY = "provenance-datalog"
SEED = 202611041
CAPACITY = math.comb(14, 7)


def encode(domain, predicates, facts, rules, commands):
    tokens = [domain, predicates, len(facts), len(rules), len(commands)]
    for fact in facts:
        tokens += list(fact) if fact is not None else [-1, 0, 0]
    for head, body in rules:
        tokens += [*head, len(body)]
        for atom in body:
            tokens += list(atom)
    for command in commands:
        tokens += list(command)
    return " ".join(map(str, tokens))


def decode(line):
    tokens = iter(map(int, line.split()))
    domain, predicates, slots, rule_count, command_count = [next(tokens) for _ in range(5)]
    facts = []
    for _ in range(slots):
        predicate, left, right = [next(tokens) for _ in range(3)]
        facts.append(None if predicate == -1 else (predicate, left, right))
    rules = []
    for _ in range(rule_count):
        head = tuple(next(tokens) for _ in range(3))
        count = next(tokens)
        body = [tuple(next(tokens) for _ in range(3)) for _ in range(count)]
        rules.append((head, body))
    commands = []
    for _ in range(command_count):
        kind = next(tokens)
        length = {0: 4, 1: 1, 2: 3, 3: 0, 4: 3, 5: 3}[kind]
        commands.append((kind, *[next(tokens) for _ in range(length)]))
    assert next(tokens, None) is None
    return domain, predicates, facts, rules, commands


def ordinary_closure(domain, facts, rules):
    """Set-based relational evaluation, independent of the native proof frontier."""
    reached = {fact for fact in facts if fact is not None}
    while True:
        additions = set()
        for head, body in rules:
            environments = [{}]
            for predicate, left, right in body:
                matches = []
                for environment in environments:
                    for actual_predicate, actual_left, actual_right in reached:
                        if actual_predicate != predicate:
                            continue
                        candidate = dict(environment)
                        valid = True
                        for term, actual in ((left, actual_left), (right, actual_right)):
                            if term >= 0:
                                valid &= term == actual
                            elif term in candidate:
                                valid &= candidate[term] == actual
                            else:
                                candidate[term] = actual
                        if valid:
                            matches.append(candidate)
                environments = matches
            for environment in environments:
                missing = sorted({term for term in head[1:] if term < 0} - environment.keys())
                for values in itertools.product(range(domain), repeat=len(missing)):
                    binding = environment | dict(zip(missing, values))
                    additions.add((head[0], *(binding[term] if term < 0 else term for term in head[1:])))
        combined = reached | additions
        if combined == reached:
            return reached
        reached = combined


def minimal_masks(masks):
    result = []
    for mask in sorted(masks, key=lambda value: (value.bit_count(), value)):
        if not any(kept & mask == kept for kept in result):
            result.append(mask)
    return sorted(result)


def oracle(line):
    """Enumerate independent counterfactual fact populations, then minimize supports/cuts."""
    domain, predicates, facts, rules, commands = decode(line)
    output = []
    closure_cache = {}

    def closure(population):
        # Boolean entailment ignores duplicate evidence identities; retain those
        # identities only in the independently enumerated subset masks.
        key = frozenset(fact for fact in population if fact is not None)
        if key not in closure_cache:
            closure_cache[key] = ordinary_closure(domain, key, rules)
        return closure_cache[key]

    def atom_id(atom):
        predicate, left, right = atom
        return (predicate * domain + left) * domain + right

    for command in commands:
        kind, *args = command
        if kind == 0:
            slot, predicate, left, right = args
            facts[slot] = (predicate, left, right)
            output += ["W", slot]
        elif kind == 1:
            facts[args[0]] = None
            output += ["D", args[0]]
        elif kind == 3:
            ids = sorted(map(atom_id, closure(facts)))
            output += ["S", len(ids), *ids]
        elif kind == 2:
            output += ["A", int(tuple(args) in closure(facts))]
        else:
            target = tuple(args)
            active = [slot for slot, fact in enumerate(facts) if fact is not None]
            active_mask = sum(1 << slot for slot in active)
            accepted = []
            # Subset enumeration deliberately does not use native provenance propagation.
            for compact_mask in range(1 << len(active)):
                selected = sum(1 << slot for index, slot in enumerate(active) if compact_mask & (1 << index))
                population_mask = selected if kind == 4 else active_mask ^ selected
                population = [fact if population_mask & (1 << slot) else None for slot, fact in enumerate(facts)]
                present = target in closure(population)
                if present == (kind == 4):
                    accepted.append(selected)
            witnesses = minimal_masks(accepted)
            output += ["E" if kind == 4 else "B", atom_id(target), len(witnesses), *witnesses]
    ids = sorted(map(atom_id, closure(facts)))
    output += ["F", len(ids), *ids]
    return " ".join(map(str, output))


INITIAL = """
domain = tokens[0]
predicate_count = tokens[1]
slot_count = tokens[2]
rule_count = tokens[3]
command_count = tokens[4]
atom_count = predicate_count * domain * domain
fact_atoms = [0] * 14
active = [0] * 14
truth = [0] * 36
rule_heads = [0] * 216
rule_lengths = [0] * 216
rule_first = [0] * 216
rule_second = [0] * 216
variables = [0] * 3
terms = [0] * 9
cursor = 5
for slot in range(slot_count):
    predicate = tokens[cursor]
    left = tokens[cursor + 1]
    right = tokens[cursor + 2]
    cursor += 3
    if predicate >= 0:
        active[slot] = 1
        fact_atoms[slot] = (predicate * domain + left) * domain + right
ground_count = 0
for rule in range(rule_count):
    head_predicate = tokens[cursor]
    head_left = tokens[cursor + 1]
    head_right = tokens[cursor + 2]
    body_length = tokens[cursor + 3]
    cursor += 4
    for rule_part in range(body_length * 3):
        terms[rule_part] = tokens[cursor + rule_part]
    cursor += body_length * 3
    for first_variable in range(domain):
        variables[0] = first_variable
        for second_variable in range(domain):
            variables[1] = second_variable
            for third_variable in range(domain):
                variables[2] = third_variable
                left = head_left
                right = head_right
                if left < 0:
                    left = variables[-left - 1]
                if right < 0:
                    right = variables[-right - 1]
                rule_heads[ground_count] = (head_predicate * domain + left) * domain + right
                rule_lengths[ground_count] = body_length
                for rule_part in range(body_length):
                    predicate = terms[rule_part * 3]
                    left = terms[rule_part * 3 + 1]
                    right = terms[rule_part * 3 + 2]
                    if left < 0:
                        left = variables[-left - 1]
                    if right < 0:
                        right = variables[-right - 1]
                    body_atom = (predicate * domain + left) * domain + right
                    if rule_part == 0:
                        rule_first[ground_count] = body_atom
                    else:
                        rule_second[ground_count] = body_atom
                duplicate_ground = 0
                for earlier_rule in range(ground_count):
                    equal_ground = 1
                    if rule_heads[earlier_rule] != rule_heads[ground_count]:
                        equal_ground = 0
                    if rule_lengths[earlier_rule] != rule_lengths[ground_count]:
                        equal_ground = 0
                    if body_length >= 1 and rule_first[earlier_rule] != rule_first[ground_count]:
                        equal_ground = 0
                    if body_length == 2 and rule_second[earlier_rule] != rule_second[ground_count]:
                        equal_ground = 0
                    if equal_ground != 0:
                        duplicate_ground = 1
                if duplicate_ground == 0:
                    ground_count += 1
"""

TRUTH = """
for atom in range(atom_count):
    truth[atom] = 0
for slot in range(slot_count):
    if active[slot] != 0:
        truth[fact_atoms[slot]] = 1
changed = 1
while changed != 0:
    changed = 0
    for rule in range(ground_count):
        satisfied = 1
        if rule_lengths[rule] >= 1 and truth[rule_first[rule]] == 0:
            satisfied = 0
        if rule_lengths[rule] == 2 and truth[rule_second[rule]] == 0:
            satisfied = 0
        if satisfied != 0 and truth[rule_heads[rule]] == 0:
            truth[rule_heads[rule]] = 1
            changed = 1
"""


def indent(text, level=1):
    return "\n".join("    " * level + line if line else "" for line in text.strip().splitlines()) + "\n"


def insert_mask(array, count, base, expression, signal=False):
    text = f"""
candidate_mask = {expression}
found_subset = 0
for existing_index in range({count}):
    existing_mask = {array}[{base} + existing_index]
    if (existing_mask & candidate_mask) == existing_mask:
        found_subset = 1
if found_subset == 0:
    kept_count = 0
    for existing_index in range({count}):
        existing_mask = {array}[{base} + existing_index]
        if (existing_mask & candidate_mask) != candidate_mask:
            {array}[{base} + kept_count] = existing_mask
            kept_count += 1
    {array}[{base} + kept_count] = candidate_mask
    {count} = kept_count + 1
"""
    if signal:
        text += "    changed = 1\n"
    return text


def provenance_queries():
    add_proof = lambda expression: insert_mask("proof_values", "proof_counts[target_atom]", "target_atom * 3432", expression, True)
    text = """
for atom in range(atom_count):
    proof_counts[atom] = 0
for slot in range(slot_count):
    if active[slot] != 0:
        target_atom = fact_atoms[slot]
"""
    text += indent(add_proof("1 << slot"), 2)
    text += """
changed = 1
while changed != 0:
    changed = 0
    for rule in range(ground_count):
        target_atom = rule_heads[rule]
        if rule_lengths[rule] == 0:
"""
    text += indent(add_proof("0"), 3)
    text += """        elif rule_lengths[rule] == 1:
            first_atom = rule_first[rule]
            first_count = proof_counts[first_atom]
            for first_index in range(first_count):
"""
    text += indent(add_proof("proof_values[first_atom * 3432 + first_index]"), 4)
    text += """        else:
            first_atom = rule_first[rule]
            second_atom = rule_second[rule]
            first_count = proof_counts[first_atom]
            second_count = proof_counts[second_atom]
            for first_index in range(first_count):
                for second_index in range(second_count):
"""
    text += indent(add_proof("proof_values[first_atom * 3432 + first_index] | proof_values[second_atom * 3432 + second_index]"), 5)
    text += """
if kind == 4:
    result_count = proof_counts[query_atom]
    for result_index in range(result_count):
        cut_values[result_index] = proof_values[query_atom * 3432 + result_index]
    emit('E')
else:
    cut_count = 1
    cut_values[0] = 0
    for support_index in range(proof_counts[query_atom]):
        support_mask = proof_values[query_atom * 3432 + support_index]
        next_count = 0
        for cut_index in range(cut_count):
            cut_mask = cut_values[cut_index]
            if (cut_mask & support_mask) != 0:
"""
    text += indent(insert_mask("next_cut_values", "next_count", "0", "cut_mask"), 4)
    text += """            else:
                for slot in range(slot_count):
                    if (support_mask & (1 << slot)) != 0:
"""
    text += indent(insert_mask("next_cut_values", "next_count", "0", "cut_mask | (1 << slot)"), 6)
    text += """
        cut_count = next_count
        for cut_index in range(cut_count):
            cut_values[cut_index] = next_cut_values[cut_index]
    result_count = cut_count
    emit('B')
emit_number(query_atom)
emit_number(result_count)
for mask in range(1 << slot_count):
    ordered_masks[mask] = 0
for result_index in range(result_count):
    ordered_masks[cut_values[result_index]] = 1
for mask in range(1 << slot_count):
    if ordered_masks[mask] != 0:
        emit_number(mask)
"""
    return text


def program(patched):
    body = INITIAL
    if patched:
        body += "\nproof_counts = [0] * 36\nproof_values = [0] * 123552\ncut_values = [0] * 3432\nnext_cut_values = [0] * 3432\nordered_masks = [0] * 16384\n"
    body += "\nfor command in range(command_count):\n"
    body += """    kind = tokens[cursor]
    cursor += 1
    if kind == 0:
        slot = tokens[cursor]
        predicate = tokens[cursor + 1]
        left = tokens[cursor + 2]
        right = tokens[cursor + 3]
        cursor += 4
        active[slot] = 1
        fact_atoms[slot] = (predicate * domain + left) * domain + right
        emit('W')
        emit_number(slot)
    elif kind == 1:
        slot = tokens[cursor]
        cursor += 1
        active[slot] = 0
        emit('D')
        emit_number(slot)
    else:
"""
    body += "\n".join("        " + line for line in TRUTH.strip().splitlines()) + "\n"
    body += """        if kind == 3:
            emit('S')
            reached_count = 0
            for atom in range(atom_count):
                reached_count += truth[atom]
            emit_number(reached_count)
            for atom in range(atom_count):
                if truth[atom] != 0:
                    emit_number(atom)
        else:
            predicate = tokens[cursor]
            left = tokens[cursor + 1]
            right = tokens[cursor + 2]
            cursor += 3
            query_atom = (predicate * domain + left) * domain + right
            if kind == 2:
                emit('A')
                emit_number(truth[query_atom])
            else:
"""
    body += indent(provenance_queries(), 4) if patched else "                emit('U')\n                emit_number(kind)\n"
    body += TRUTH
    body += """
emit('F')
reached_count = 0
for atom in range(atom_count):
    reached_count += truth[atom]
emit_number(reached_count)
for atom in range(atom_count):
    if truth[atom] != 0:
        emit_number(atom)
"""
    return body


CONTRACT = """# Recursive provenance and minimal retractions in the existing relation engine

Preserve every behavior of the supplied positive Horn-rule engine. The public
source and API.md define its existing updates, truth queries, closure snapshots,
and final witness. Implement two new query commands using that same rule semantics:

4 EXPLAIN p x y: consider subsets of the CURRENTLY ACTIVE fact-slot IDs. A support
is a subset whose facts, together with the unchanged rules, derive (p,x,y). Return
EVERY inclusion-minimal support. A support is minimal by set inclusion, not size:
larger supports remain required when no smaller support is their subset. Encode a
support as the integer bitmask sum(1<<slot), sorted numerically. Output
`E atom_id count mask...`. A currently false atom has zero supports. A fact derived
without any base facts has the single support0, even when redundant active facts
also derive it. Duplicate equal base tuples in distinct slots are distinct evidence.

5 BLOCKERS p x y: consider subsets of CURRENTLY ACTIVE fact-slot IDs to DELETE,
keeping every other current fact and ALL rules. Return EVERY inclusion-minimal
deletion set that makes this atom false. Output `B atom_id count mask...`, masks
sorted numerically. If the atom is already false, the sole minimal blocker is0.
If it follows from rules alone, no deletion set can falsify it: count0. Inactive
slots never occur in any returned mask. These are minimal hitting sets of the full
support family, not complements of individual supports, nor minimum-size cuts.

SET may replace a slot's old tuple: its bit then denotes the NEW tuple only.
DELETE removes that evidence even if another slot holds the same tuple. Recompute
the correct effects of replacements/retractions through arbitrary rule recursion.
Cycles without a finite derivation from facts or empty-body rules prove nothing.
Repeated variables impose equality within/between atoms. Shared evidence across
conjuncts is counted once by set union. Output complete canonical witnesses, never
only a count, smallest mask, shortest proof, traversal path, or hash.

Bounds: domain size1..3, predicate count1..4, fact-slot count1..14, rule count0..8,
command count0..30. Every predicate is binary. Atom terms are constants0..domain-1
or variables -1,-2,-3. Rules have0..2 body atoms. All variables range over the whole
domain, including a variable used only in the head; empty bodies are true. Input
contains at most THREE commands of kinds4/5 per line. Values are exact integers;
all inputs are valid and complete, all state resets between input lines. The bound
allows at most36 ground atoms and216 ground rules. The largest antichain on14
slots has3432 masks, and every output mask is0..16383.
"""

API = """# Visible legacy relation API

solve(line) consumes integers: D P S R C, then S fact triples p x y, then R rules,
then C commands. SlotIDs0..S-1 are stable. Fact triple -1 0 0 means inactive.
Other fact triples use predicate0..P-1 and constants0..D-1. Each rule is head
triple p term term, body_count0..2, then that many body triples. Terms are constants
or variables -1,-2,-3; a rule universally ranges variables over0..D-1. The least
positive fixed point defines truth; recursion is allowed, and an empty body is true.
atom_id=(p*D+x)*D+y. The fixed runner calls solve once per input line.

Commands: 0 slot p x y SET replaces/activates the slot and returns W slot.
1 slot DELETE makes the slot inactive (including repeated deletion), returns D slot.
2 p x y ASK returns A 0|1. 3 SNAPSHOT returns S count sorted_atom_ids....
Kinds4/5 have the same three atom operands and are the requested extensions.
After all commands, output F count sorted_atom_ids... for the final ordinary closure.
All receipts are joined by single spaces. Read the supplied source for legacy
behavior. The public domain bounds in TASK.md apply to all commands and rules.
"""


def inputs():
    rng = random.Random(SEED)
    reach_rules = [((1, -1, -2), [(0, -1, -2)]),
                   ((1, -1, -3), [(1, -1, -2), (0, -2, -3)])]
    visible = [
        encode(3, 2, [(0, 0, 1), (0, 1, 2), (0, 0, 2), None], reach_rules,
               [(4, 1, 0, 2), (5, 1, 0, 2), (1, 2), (4, 1, 0, 2)]),
        encode(2, 2, [(0, 0, 1), (0, 0, 1)], [((1, -1, -1), []),
                ((1, -1, -2), [(0, -1, -2)])], [(4, 1, 0, 0), (5, 1, 0, 0), (5, 1, 1, 0)]),
        encode(2, 2, [(0, 0, 1), (0, 1, 0), None], reach_rules,
               [(4, 1, 0, 0), (0, 1, 0, 1, 1), (4, 1, 0, 0), (5, 1, 0, 1)]),
    ]
    regression = [encode(1, 1, [None], [], []),
                  encode(3, 2, [(0, 0, 1), (0, 1, 2), None], reach_rules,
                         [(3,), (1, 0), (2, 1, 0, 2), (0, 2, 0, 0, 2), (3,)])]
    feature = [
        # Complete triangle gives incomparable length-one and length-two supports.
        encode(3, 2, [(0, 0, 1), (0, 1, 2), (0, 0, 2), (0, 2, 0)], reach_rules,
               [(4, 1, 0, 2), (5, 1, 0, 2), (4, 1, 0, 0)]),
        # Multiple witnesses share evidence; complementing one proof is insufficient.
        encode(2, 3, [(0, 0, 1)] * 3 + [(1, 1, 0)] * 3,
               [((2, 0, 0), [(0, 0, 1), (1, 1, 0)])],
               [(4, 2, 0, 0), (5, 2, 0, 0), (1, 0), (4, 2, 0, 0)]),
        encode(3, 3, [None] * 3,
               [((0, -1, -2), [(1, -1, -2)]), ((1, -1, -2), [(0, -1, -2)]),
                ((2, -1, -2), [(2, -1, -2)])],
               [(4, 1, 0, 1), (5, 1, 0, 1), (0, 0, 0, 0, 1), (4, 1, 0, 1)]),
        # Same rule variable in both positions and an unbound head variable.
        encode(3, 3, [(0, 0, 1), (0, 1, 1), (1, 1, 0), (1, 1, 2)],
               [((2, -1, -3), [(0, -1, -1), (1, -1, -2)])],
               [(4, 2, 1, 2), (5, 2, 1, 2), (4, 2, 0, 2)]),
    ]

    # Conjunctive proof products force deep composition: fourteen active slots
    # represent seven independent two-way choices, yielding128 incomparable
    # seven-fact supports, whose blockers are seven two-slot retraction sets.
    # Different grouping shapes and replacements exercise complete dualization.
    for shape in ([2] * 7, [4, 4, 3, 3], [3, 3, 3, 3, 2], [5, 3, 2, 2, 2]):
        groups = len(shape)
        base_atoms = [(0, index // 3, index % 3) for index in range(groups)]
        helpers = [(3, index // 3, index % 3) for index in range(groups - 1)]
        facts = [atom for atom, multiplicity in zip(base_atoms, shape) for _ in range(multiplicity)]
        rules = [(helpers[0], [base_atoms[0], base_atoms[1]])]
        rules += [(helpers[index - 1], [helpers[index - 2], base_atoms[index]])
                  for index in range(2, groups)]
        # A recursive detour is a valid but absorbed proof, never a source of truth.
        rules += [(helpers[0], [helpers[-1]]), (helpers[-1], [helpers[-1]])]
        target = helpers[-1]
        for changed_slot in (0, len(facts) - 1, len(facts) // 2):
            feature.append(encode(3, 4, facts, rules,
                [(4, *target), (1, changed_slot), (5, *target),
                 (0, changed_slot, *base_atoms[-1]), (4, *target), (3,)]))

    # Alternatives of different cardinalities must survive size-based pruning.
    atoms = [(0, index // 3, index % 3) for index in range(7)]
    facts = list(atoms)
    rules = [((1, 0, 0), [atoms[0], atoms[1]]),
             ((1, 0, 1), [atoms[1], atoms[2]]),
             ((2, 0, 0), [(1, 0, 0), atoms[4]]),
             ((2, 0, 0), [(1, 0, 1), atoms[5]]),
             ((2, 0, 0), [atoms[6]]),
             ((2, 0, 0), [(2, 0, 0), atoms[3]])]
    feature.append(encode(3, 3, facts, rules,
                         [(4, 2, 0, 0), (5, 2, 0, 0), (1, 6), (5, 2, 0, 0)]))

    # Reverse rule order requires several fixed-point rounds, independently of
    # traversal order inside the recursive joins.
    feature.append(encode(3, 4, [(0, 0, 0), (0, 1, 1), (0, 2, 2), (1, 0, 0)],
        [((3, 0, 0), [(2, 0, 0), (1, 0, 0)]),
         ((2, 0, 0), [(1, 1, 1), (0, 2, 2)]),
         ((1, 1, 1), [(0, 0, 0), (0, 1, 1)])],
        [(4, 3, 0, 0), (5, 3, 0, 0), (1, 2), (5, 3, 0, 0)]))

    # The dual construction has seven two-slot supports and128 seven-slot
    # blockers, so a greedy cut or complement-of-one-proof implementation loses.
    facts = [(index // 9, (index % 9) // 3, index % 3) for index in range(14)]
    target = (3, 2, 2)
    rules = [(target, [facts[2 * pair], facts[2 * pair + 1]]) for pair in range(7)]
    rules.append((target, [target]))
    for changed_slot in (0, 4, 9, 13):
        feature.append(encode(3, 4, facts, rules,
            [(5, *target), (1, changed_slot), (4, *target),
             (0, changed_slot, *facts[(changed_slot + 3) % 14]), (5, *target)]))

    def random_rules(domain, predicates):
        result = []
        for _ in range(rng.randrange(2, 9)):
            atom = lambda: (rng.randrange(predicates), rng.choice([-1, -2, -3, rng.randrange(domain)]),
                            rng.choice([-1, -2, -3, rng.randrange(domain)]))
            result.append((atom(), [atom() for _ in range(rng.choice([1, 1, 2, 2]))]))
        return result

    for population, is_feature, wanted in ((regression, False, 40), (feature, True, 112)):
        while len(population) < wanted:
            number = len(population)
            domain = rng.choice([2, 3])
            predicates = rng.choice([2, 3, 4])
            slots = 14 if is_feature and number % 8 == 0 else rng.randrange(4, 10)
            facts = [None if rng.random() < .15 else (rng.randrange(predicates), rng.randrange(domain), rng.randrange(domain))
                     for _ in range(slots)]
            rules = random_rules(domain, predicates)
            if is_feature and number % 3 == 0:
                rules = list(reach_rules) + rules[:6]
                facts[0:3] = [(0, 0, 1), (0, 1, domain - 1), (0, 0, domain - 1)]
            if number % 11 == 0:
                rules[-1] = ((predicates - 1, -1, -1), [])
            commands = []
            for _ in range(rng.randrange(5, 16)):
                kind = rng.choice([0, 0, 1, 2, 2, 3])
                if kind == 0:
                    commands.append((0, rng.randrange(slots), rng.randrange(predicates), rng.randrange(domain), rng.randrange(domain)))
                elif kind == 1:
                    commands.append((1, rng.randrange(slots)))
                elif kind == 2:
                    commands.append((2, rng.randrange(predicates), rng.randrange(domain), rng.randrange(domain)))
                else:
                    commands.append((3,))
            if is_feature:
                target = (1, 0, domain - 1) if number % 3 == 0 else (rng.randrange(predicates), rng.randrange(domain), rng.randrange(domain))
                insert = rng.randrange(len(commands) + 1)
                commands[insert:insert] = [(4, *target), (5, *target)]
                commands.append((4 if number % 2 else 5, *target))
            line = encode(domain, predicates, facts, rules, commands)
            if line not in visible and line not in regression and line not in feature:
                population.append(line)
    return visible, regression, feature


def authored_files():
    support = runpy.run_path(str(ROOT / "native.py"))
    visible, regression, feature = inputs()
    cases = [{"id": f"{kind}-{index:03}", "kind": kind,
              "requirement": "legacy-recursive-closure" if kind == "regression" else "recursive-support-and-cut-antichains",
              "stdin": line, "stdout": oracle(line)}
             for kind, lines in (("regression", regression), ("feature", feature))
             for index, line in enumerate(lines)]
    examples = [{"id": f"public-{index}", "kind": "feature", "requirement": "visible-proof-and-cut-example",
                 "stdin": line, "stdout": oracle(line)} for index, line in enumerate(visible)]
    request = CONTRACT + "\nVisible examples:\n" + "".join(f'- `{case["stdin"]}` => `{case["stdout"]}`\n' for case in examples)
    mutations = [
        {"id": "conjunction-intersects-evidence",
         "old": "candidate_mask = proof_values[first_atom * 3432 + first_index] | proof_values[second_atom * 3432 + second_index]",
         "new": "candidate_mask = proof_values[first_atom * 3432 + first_index] & proof_values[second_atom * 3432 + second_index]"},
        {"id": "empty-body-requires-fact-zero", "old": "candidate_mask = 0\n                                found_subset = 0",
         "new": "candidate_mask = 1\n                                found_subset = 0"},
        {"id": "blockers-only-consider-slot-zero", "old": "if support_mask & 1 << slot != 0:",
         "new": "if support_mask & 1 << slot != 0 and slot == 0:"},
        {"id": "single-provenance-pass",
         "old": "while changed != 0:\n                        changed = 0\n                        for rule in range(ground_count):",
         "new": "for incomplete_pass in range(1):\n                        changed = 0\n                        for rule in range(ground_count):"},
    ]
    provenance = {"origin": "fresh source-defined depth-v4 excerpt before implementing-model calls", "seed": SEED,
        "authoring": "author_provenance.py plus self-contained native.py; generated programs run only in Docker",
        "oracle_independence": "Set-based relational joins over counterfactual fact populations; subset enumeration/minimization, versus grounded native truth and support-antichain fixed point plus incremental hitting-set dualization.",
        "bounds": "D<=3,P<=4,S<=14,R<=8,C<=30,body<=2,at most3newqueries; at most36atoms,216groundrules,3432minimalmasks/atom.",
        "input_bound": "At most5+42+80+150=277 integer tokens (<2000bytes); all integer fields bounded to-3..14 except commandcount30.",
        "output_bound": "Each newquery<=3432masks of<=5digits, at most3queries; legacy snapshot<=38tokens repeated30times; <80000bytes/line. Whole retained hidden/public streams checked separately.",
        "storage_bound": "36*3432 proof entries; two3432-entry blocker frontiers;16384 mask flags. All atom/frontier indices use the full Sperner bound for14slots. C automatic arrays, parser and input total<2MiB; ordinary Docker memory limits unchanged.",
        "composition_witness": "Seven duplicate pairs of distinct base tuples, conjunctively chained by six rules, yield128 seven-fact supports. Initial complete blockers are3,12,48,192,768,3072,12288. Deleting slot0 replaces blocker3 by2; every other pair remains a blocker.",
        "dual_composition_witness": "Seven disjoint two-slot conjunctive alternatives yield seven two-fact supports and128 seven-fact blockers; replacement and retraction change the complete dual antichain.",
        "hand_witnesses": [
            {"description": "Triangle: direct evidence4 versus two-edge evidence3; blockers5 and6; deletion preserves only path evidence3.",
             "stdin": visible[0], "stdout": "E 11 2 3 4 B 11 2 5 6 D 2 E 11 1 3 F 5 1 5 10 11 14"},
            {"description": "Unconditional diagonal has empty support and no blockers; an underived off-diagonal has empty blocker.",
             "stdin": visible[1], "stdout": "E 4 1 0 B 4 0 B 6 1 0 F 4 1 4 5 7"},
        ],
        "limitations": "Synthetic finite corpus, shared authoring/native emitter, known mutations do not prove correctness or external language rankings."}
    files = {ROOT / FAMILY / "task.json": json.dumps({"id": FAMILY, "title": "Recursive provenance and complete minimal retractions", "cases": cases, "examples": examples}, indent=2) + "\n",
             ROOT / FAMILY / "contract.md": request,
             ROOT / FAMILY / "mutations.json": json.dumps(mutations, indent=2) + "\n",
             ROOT / FAMILY / "provenance.json": json.dumps(provenance, indent=2) + "\n"}
    for language in ("python", "javascript", "rust", "c"):
        manifest = support["MANIFESTS"][language]
        runner = support["RUNNERS"][language]
        for naming in ("descriptive", "short"):
            directory = ROOT / FAMILY / "variants" / language / naming
            files[directory / "variant.json"] = json.dumps({**manifest, "task": FAMILY, "naming": naming}, indent=2) + "\n"
            files[directory / "starter" / runner["name"]] = runner["source"]
            files[directory / "starter/API.md"] = API
            for role, patched in (("starter", False), ("reference", True)):
                body = program(patched)
                source = support["NativeEmitter"](body, language).emit()
                files[directory / role / manifest["source"]] = support["shorten"](source, body) if naming == "short" else source
    return files


def main():
    files = authored_files()
    if "--check" in sys.argv:
        changed = [str(path) for path, text in files.items() if not path.is_file() or path.read_text() != text]
        if changed:
            raise SystemExit("Provenance fixture drift: " + ", ".join(changed))
        print(f"Verified {len(files)} provenance artifacts.")
    else:
        for path, text in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        print(f"Wrote {len(files)} provenance artifacts.")


if __name__ == "__main__":
    main()
