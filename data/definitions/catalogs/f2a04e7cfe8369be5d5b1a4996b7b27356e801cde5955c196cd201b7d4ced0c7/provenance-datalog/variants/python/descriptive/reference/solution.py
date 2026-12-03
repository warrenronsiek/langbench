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
    proof_counts = [0] * 36
    proof_values = [0] * 123552
    cut_values = [0] * 3432
    next_cut_values = [0] * 3432
    ordered_masks = [0] * 16384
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
                    for atom in range(atom_count):
                        proof_counts[atom] = 0
                    for slot in range(slot_count):
                        if active[slot] != 0:
                            target_atom = fact_atoms[slot]
                            candidate_mask = 1 << slot
                            found_subset = 0
                            for existing_index in range(proof_counts[target_atom]):
                                existing_mask = proof_values[target_atom * 3432 + existing_index]
                                if existing_mask & candidate_mask == existing_mask:
                                    found_subset = 1
                            if found_subset == 0:
                                kept_count = 0
                                for existing_index in range(proof_counts[target_atom]):
                                    existing_mask = proof_values[target_atom * 3432 + existing_index]
                                    if existing_mask & candidate_mask != candidate_mask:
                                        proof_values[target_atom * 3432 + kept_count] = existing_mask
                                        kept_count += 1
                                proof_values[target_atom * 3432 + kept_count] = candidate_mask
                                proof_counts[target_atom] = kept_count + 1
                                changed = 1
                    changed = 1
                    while changed != 0:
                        changed = 0
                        for rule in range(ground_count):
                            target_atom = rule_heads[rule]
                            if rule_lengths[rule] == 0:
                                candidate_mask = 0
                                found_subset = 0
                                for existing_index in range(proof_counts[target_atom]):
                                    existing_mask = proof_values[target_atom * 3432 + existing_index]
                                    if existing_mask & candidate_mask == existing_mask:
                                        found_subset = 1
                                if found_subset == 0:
                                    kept_count = 0
                                    for existing_index in range(proof_counts[target_atom]):
                                        existing_mask = proof_values[target_atom * 3432 + existing_index]
                                        if existing_mask & candidate_mask != candidate_mask:
                                            proof_values[target_atom * 3432 + kept_count] = existing_mask
                                            kept_count += 1
                                    proof_values[target_atom * 3432 + kept_count] = candidate_mask
                                    proof_counts[target_atom] = kept_count + 1
                                    changed = 1
                            elif rule_lengths[rule] == 1:
                                first_atom = rule_first[rule]
                                first_count = proof_counts[first_atom]
                                for first_index in range(first_count):
                                    candidate_mask = proof_values[first_atom * 3432 + first_index]
                                    found_subset = 0
                                    for existing_index in range(proof_counts[target_atom]):
                                        existing_mask = proof_values[target_atom * 3432 + existing_index]
                                        if existing_mask & candidate_mask == existing_mask:
                                            found_subset = 1
                                    if found_subset == 0:
                                        kept_count = 0
                                        for existing_index in range(proof_counts[target_atom]):
                                            existing_mask = proof_values[target_atom * 3432 + existing_index]
                                            if existing_mask & candidate_mask != candidate_mask:
                                                proof_values[target_atom * 3432 + kept_count] = existing_mask
                                                kept_count += 1
                                        proof_values[target_atom * 3432 + kept_count] = candidate_mask
                                        proof_counts[target_atom] = kept_count + 1
                                        changed = 1
                            else:
                                first_atom = rule_first[rule]
                                second_atom = rule_second[rule]
                                first_count = proof_counts[first_atom]
                                second_count = proof_counts[second_atom]
                                for first_index in range(first_count):
                                    for second_index in range(second_count):
                                        candidate_mask = proof_values[first_atom * 3432 + first_index] | proof_values[second_atom * 3432 + second_index]
                                        found_subset = 0
                                        for existing_index in range(proof_counts[target_atom]):
                                            existing_mask = proof_values[target_atom * 3432 + existing_index]
                                            if existing_mask & candidate_mask == existing_mask:
                                                found_subset = 1
                                        if found_subset == 0:
                                            kept_count = 0
                                            for existing_index in range(proof_counts[target_atom]):
                                                existing_mask = proof_values[target_atom * 3432 + existing_index]
                                                if existing_mask & candidate_mask != candidate_mask:
                                                    proof_values[target_atom * 3432 + kept_count] = existing_mask
                                                    kept_count += 1
                                            proof_values[target_atom * 3432 + kept_count] = candidate_mask
                                            proof_counts[target_atom] = kept_count + 1
                                            changed = 1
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
                                if cut_mask & support_mask != 0:
                                    candidate_mask = cut_mask
                                    found_subset = 0
                                    for existing_index in range(next_count):
                                        existing_mask = next_cut_values[0 + existing_index]
                                        if existing_mask & candidate_mask == existing_mask:
                                            found_subset = 1
                                    if found_subset == 0:
                                        kept_count = 0
                                        for existing_index in range(next_count):
                                            existing_mask = next_cut_values[0 + existing_index]
                                            if existing_mask & candidate_mask != candidate_mask:
                                                next_cut_values[0 + kept_count] = existing_mask
                                                kept_count += 1
                                        next_cut_values[0 + kept_count] = candidate_mask
                                        next_count = kept_count + 1
                                else:
                                    for slot in range(slot_count):
                                        if support_mask & 1 << slot != 0:
                                            candidate_mask = cut_mask | 1 << slot
                                            found_subset = 0
                                            for existing_index in range(next_count):
                                                existing_mask = next_cut_values[0 + existing_index]
                                                if existing_mask & candidate_mask == existing_mask:
                                                    found_subset = 1
                                            if found_subset == 0:
                                                kept_count = 0
                                                for existing_index in range(next_count):
                                                    existing_mask = next_cut_values[0 + existing_index]
                                                    if existing_mask & candidate_mask != candidate_mask:
                                                        next_cut_values[0 + kept_count] = existing_mask
                                                        kept_count += 1
                                                next_cut_values[0 + kept_count] = candidate_mask
                                                next_count = kept_count + 1
                            cut_count = next_count
                            for cut_index in range(cut_count):
                                cut_values[cut_index] = next_cut_values[cut_index]
                        result_count = cut_count
                        emit('B')
                    emit(query_atom)
                    emit(result_count)
                    for mask in range(1 << slot_count):
                        ordered_masks[mask] = 0
                    for result_index in range(result_count):
                        ordered_masks[cut_values[result_index]] = 1
                    for mask in range(1 << slot_count):
                        if ordered_masks[mask] != 0:
                            emit(mask)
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
