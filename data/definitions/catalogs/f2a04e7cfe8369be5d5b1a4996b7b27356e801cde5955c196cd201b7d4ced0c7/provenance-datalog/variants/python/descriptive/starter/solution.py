def solve(line):
    output = []
    def emit(value):
        output.append(str(value))
    tokens = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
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
    for command in range(command_count):
        kind = tokens[cursor]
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
            emit(slot)
        elif kind == 1:
            slot = tokens[cursor]
            cursor += 1
            active[slot] = 0
            emit('D')
            emit(slot)
        else:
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
            if kind == 3:
                emit('S')
                reached_count = 0
                for atom in range(atom_count):
                    reached_count += truth[atom]
                emit(reached_count)
                for atom in range(atom_count):
                    if truth[atom] != 0:
                        emit(atom)
            else:
                predicate = tokens[cursor]
                left = tokens[cursor + 1]
                right = tokens[cursor + 2]
                cursor += 3
                query_atom = (predicate * domain + left) * domain + right
                if kind == 2:
                    emit('A')
                    emit(truth[query_atom])
                else:
                    emit('U')
                    emit(kind)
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
    emit('F')
    reached_count = 0
    for atom in range(atom_count):
        reached_count += truth[atom]
    emit(reached_count)
    for atom in range(atom_count):
        if truth[atom] != 0:
            emit(atom)
    return " ".join(output)
