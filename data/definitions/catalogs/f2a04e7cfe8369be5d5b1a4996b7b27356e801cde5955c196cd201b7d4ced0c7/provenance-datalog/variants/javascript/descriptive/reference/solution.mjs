export function solve(line) {
    const output = [];
    const tokens = line.trim().split(/\s+/).map(Number);
    let atom = 0;
    let atom_count = 0;
    let body_atom = 0;
    let body_length = 0;
    let candidate_mask = 0;
    let changed = 0;
    let command = 0;
    let command_count = 0;
    let cursor = 0;
    let cut_count = 0;
    let cut_index = 0;
    let cut_mask = 0;
    let domain = 0;
    let duplicate_ground = 0;
    let earlier_rule = 0;
    let equal_ground = 0;
    let existing_index = 0;
    let existing_mask = 0;
    let first_atom = 0;
    let first_count = 0;
    let first_index = 0;
    let first_variable = 0;
    let found_subset = 0;
    let ground_count = 0;
    let head_left = 0;
    let head_predicate = 0;
    let head_right = 0;
    let kept_count = 0;
    let kind = 0;
    let left = 0;
    let mask = 0;
    let next_count = 0;
    let predicate = 0;
    let predicate_count = 0;
    let query_atom = 0;
    let reached_count = 0;
    let result_count = 0;
    let result_index = 0;
    let right = 0;
    let rule = 0;
    let rule_count = 0;
    let rule_part = 0;
    let satisfied = 0;
    let second_atom = 0;
    let second_count = 0;
    let second_index = 0;
    let second_variable = 0;
    let slot = 0;
    let slot_count = 0;
    let support_index = 0;
    let support_mask = 0;
    let target_atom = 0;
    let third_variable = 0;
    const fact_atoms = Array(14).fill(0);
    const active = Array(14).fill(0);
    const truth = Array(36).fill(0);
    const rule_heads = Array(216).fill(0);
    const rule_lengths = Array(216).fill(0);
    const rule_first = Array(216).fill(0);
    const rule_second = Array(216).fill(0);
    const variables = Array(3).fill(0);
    const terms = Array(9).fill(0);
    const proof_counts = Array(36).fill(0);
    const proof_values = Array(123552).fill(0);
    const cut_values = Array(3432).fill(0);
    const next_cut_values = Array(3432).fill(0);
    const ordered_masks = Array(16384).fill(0);
    domain = tokens[0];
    predicate_count = tokens[1];
    slot_count = tokens[2];
    rule_count = tokens[3];
    command_count = tokens[4];
    atom_count = ((predicate_count * domain) * domain);
    cursor = 5;
    for (slot = 0; slot < slot_count; slot++) {
        predicate = tokens[cursor];
        left = tokens[(cursor + 1)];
        right = tokens[(cursor + 2)];
        cursor += 3;
        if (predicate >= 0) {
            active[slot] = 1;
            fact_atoms[slot] = ((((predicate * domain) + left) * domain) + right);
        }
    }
    ground_count = 0;
    for (rule = 0; rule < rule_count; rule++) {
        head_predicate = tokens[cursor];
        head_left = tokens[(cursor + 1)];
        head_right = tokens[(cursor + 2)];
        body_length = tokens[(cursor + 3)];
        cursor += 4;
        for (rule_part = 0; rule_part < (body_length * 3); rule_part++) {
            terms[rule_part] = tokens[(cursor + rule_part)];
        }
        cursor += (body_length * 3);
        for (first_variable = 0; first_variable < domain; first_variable++) {
            variables[0] = first_variable;
            for (second_variable = 0; second_variable < domain; second_variable++) {
                variables[1] = second_variable;
                for (third_variable = 0; third_variable < domain; third_variable++) {
                    variables[2] = third_variable;
                    left = head_left;
                    right = head_right;
                    if (left < 0) {
                        left = variables[((-left) - 1)];
                    }
                    if (right < 0) {
                        right = variables[((-right) - 1)];
                    }
                    rule_heads[ground_count] = ((((head_predicate * domain) + left) * domain) + right);
                    rule_lengths[ground_count] = body_length;
                    for (rule_part = 0; rule_part < body_length; rule_part++) {
                        predicate = terms[(rule_part * 3)];
                        left = terms[((rule_part * 3) + 1)];
                        right = terms[((rule_part * 3) + 2)];
                        if (left < 0) {
                            left = variables[((-left) - 1)];
                        }
                        if (right < 0) {
                            right = variables[((-right) - 1)];
                        }
                        body_atom = ((((predicate * domain) + left) * domain) + right);
                        if (rule_part == 0) {
                            rule_first[ground_count] = body_atom;
                        }
                        else {
                            rule_second[ground_count] = body_atom;
                        }
                    }
                    duplicate_ground = 0;
                    for (earlier_rule = 0; earlier_rule < ground_count; earlier_rule++) {
                        equal_ground = 1;
                        if (rule_heads[earlier_rule] != rule_heads[ground_count]) {
                            equal_ground = 0;
                        }
                        if (rule_lengths[earlier_rule] != rule_lengths[ground_count]) {
                            equal_ground = 0;
                        }
                        if ((body_length >= 1) && (rule_first[earlier_rule] != rule_first[ground_count])) {
                            equal_ground = 0;
                        }
                        if ((body_length == 2) && (rule_second[earlier_rule] != rule_second[ground_count])) {
                            equal_ground = 0;
                        }
                        if (equal_ground != 0) {
                            duplicate_ground = 1;
                        }
                    }
                    if (duplicate_ground == 0) {
                        ground_count += 1;
                    }
                }
            }
        }
    }
    for (command = 0; command < command_count; command++) {
        kind = tokens[cursor];
        cursor += 1;
        if (kind == 0) {
            slot = tokens[cursor];
            predicate = tokens[(cursor + 1)];
            left = tokens[(cursor + 2)];
            right = tokens[(cursor + 3)];
            cursor += 4;
            active[slot] = 1;
            fact_atoms[slot] = ((((predicate * domain) + left) * domain) + right);
            output.push(String("W"));
            output.push(String(slot));
        }
        else {
            if (kind == 1) {
                slot = tokens[cursor];
                cursor += 1;
                active[slot] = 0;
                output.push(String("D"));
                output.push(String(slot));
            }
            else {
                for (atom = 0; atom < atom_count; atom++) {
                    truth[atom] = 0;
                }
                for (slot = 0; slot < slot_count; slot++) {
                    if (active[slot] != 0) {
                        truth[fact_atoms[slot]] = 1;
                    }
                }
                changed = 1;
                while (changed != 0) {
                    changed = 0;
                    for (rule = 0; rule < ground_count; rule++) {
                        satisfied = 1;
                        if ((rule_lengths[rule] >= 1) && (truth[rule_first[rule]] == 0)) {
                            satisfied = 0;
                        }
                        if ((rule_lengths[rule] == 2) && (truth[rule_second[rule]] == 0)) {
                            satisfied = 0;
                        }
                        if ((satisfied != 0) && (truth[rule_heads[rule]] == 0)) {
                            truth[rule_heads[rule]] = 1;
                            changed = 1;
                        }
                    }
                }
                if (kind == 3) {
                    output.push(String("S"));
                    reached_count = 0;
                    for (atom = 0; atom < atom_count; atom++) {
                        reached_count += truth[atom];
                    }
                    output.push(String(reached_count));
                    for (atom = 0; atom < atom_count; atom++) {
                        if (truth[atom] != 0) {
                            output.push(String(atom));
                        }
                    }
                }
                else {
                    predicate = tokens[cursor];
                    left = tokens[(cursor + 1)];
                    right = tokens[(cursor + 2)];
                    cursor += 3;
                    query_atom = ((((predicate * domain) + left) * domain) + right);
                    if (kind == 2) {
                        output.push(String("A"));
                        output.push(String(truth[query_atom]));
                    }
                    else {
                        for (atom = 0; atom < atom_count; atom++) {
                            proof_counts[atom] = 0;
                        }
                        for (slot = 0; slot < slot_count; slot++) {
                            if (active[slot] != 0) {
                                target_atom = fact_atoms[slot];
                                candidate_mask = (1 << slot);
                                found_subset = 0;
                                for (existing_index = 0; existing_index < proof_counts[target_atom]; existing_index++) {
                                    existing_mask = proof_values[((target_atom * 3432) + existing_index)];
                                    if ((existing_mask & candidate_mask) == existing_mask) {
                                        found_subset = 1;
                                    }
                                }
                                if (found_subset == 0) {
                                    kept_count = 0;
                                    for (existing_index = 0; existing_index < proof_counts[target_atom]; existing_index++) {
                                        existing_mask = proof_values[((target_atom * 3432) + existing_index)];
                                        if ((existing_mask & candidate_mask) != candidate_mask) {
                                            proof_values[((target_atom * 3432) + kept_count)] = existing_mask;
                                            kept_count += 1;
                                        }
                                    }
                                    proof_values[((target_atom * 3432) + kept_count)] = candidate_mask;
                                    proof_counts[target_atom] = (kept_count + 1);
                                    changed = 1;
                                }
                            }
                        }
                        changed = 1;
                        while (changed != 0) {
                            changed = 0;
                            for (rule = 0; rule < ground_count; rule++) {
                                target_atom = rule_heads[rule];
                                if (rule_lengths[rule] == 0) {
                                    candidate_mask = 0;
                                    found_subset = 0;
                                    for (existing_index = 0; existing_index < proof_counts[target_atom]; existing_index++) {
                                        existing_mask = proof_values[((target_atom * 3432) + existing_index)];
                                        if ((existing_mask & candidate_mask) == existing_mask) {
                                            found_subset = 1;
                                        }
                                    }
                                    if (found_subset == 0) {
                                        kept_count = 0;
                                        for (existing_index = 0; existing_index < proof_counts[target_atom]; existing_index++) {
                                            existing_mask = proof_values[((target_atom * 3432) + existing_index)];
                                            if ((existing_mask & candidate_mask) != candidate_mask) {
                                                proof_values[((target_atom * 3432) + kept_count)] = existing_mask;
                                                kept_count += 1;
                                            }
                                        }
                                        proof_values[((target_atom * 3432) + kept_count)] = candidate_mask;
                                        proof_counts[target_atom] = (kept_count + 1);
                                        changed = 1;
                                    }
                                }
                                else {
                                    if (rule_lengths[rule] == 1) {
                                        first_atom = rule_first[rule];
                                        first_count = proof_counts[first_atom];
                                        for (first_index = 0; first_index < first_count; first_index++) {
                                            candidate_mask = proof_values[((first_atom * 3432) + first_index)];
                                            found_subset = 0;
                                            for (existing_index = 0; existing_index < proof_counts[target_atom]; existing_index++) {
                                                existing_mask = proof_values[((target_atom * 3432) + existing_index)];
                                                if ((existing_mask & candidate_mask) == existing_mask) {
                                                    found_subset = 1;
                                                }
                                            }
                                            if (found_subset == 0) {
                                                kept_count = 0;
                                                for (existing_index = 0; existing_index < proof_counts[target_atom]; existing_index++) {
                                                    existing_mask = proof_values[((target_atom * 3432) + existing_index)];
                                                    if ((existing_mask & candidate_mask) != candidate_mask) {
                                                        proof_values[((target_atom * 3432) + kept_count)] = existing_mask;
                                                        kept_count += 1;
                                                    }
                                                }
                                                proof_values[((target_atom * 3432) + kept_count)] = candidate_mask;
                                                proof_counts[target_atom] = (kept_count + 1);
                                                changed = 1;
                                            }
                                        }
                                    }
                                    else {
                                        first_atom = rule_first[rule];
                                        second_atom = rule_second[rule];
                                        first_count = proof_counts[first_atom];
                                        second_count = proof_counts[second_atom];
                                        for (first_index = 0; first_index < first_count; first_index++) {
                                            for (second_index = 0; second_index < second_count; second_index++) {
                                                candidate_mask = (proof_values[((first_atom * 3432) + first_index)] | proof_values[((second_atom * 3432) + second_index)]);
                                                found_subset = 0;
                                                for (existing_index = 0; existing_index < proof_counts[target_atom]; existing_index++) {
                                                    existing_mask = proof_values[((target_atom * 3432) + existing_index)];
                                                    if ((existing_mask & candidate_mask) == existing_mask) {
                                                        found_subset = 1;
                                                    }
                                                }
                                                if (found_subset == 0) {
                                                    kept_count = 0;
                                                    for (existing_index = 0; existing_index < proof_counts[target_atom]; existing_index++) {
                                                        existing_mask = proof_values[((target_atom * 3432) + existing_index)];
                                                        if ((existing_mask & candidate_mask) != candidate_mask) {
                                                            proof_values[((target_atom * 3432) + kept_count)] = existing_mask;
                                                            kept_count += 1;
                                                        }
                                                    }
                                                    proof_values[((target_atom * 3432) + kept_count)] = candidate_mask;
                                                    proof_counts[target_atom] = (kept_count + 1);
                                                    changed = 1;
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                        if (kind == 4) {
                            result_count = proof_counts[query_atom];
                            for (result_index = 0; result_index < result_count; result_index++) {
                                cut_values[result_index] = proof_values[((query_atom * 3432) + result_index)];
                            }
                            output.push(String("E"));
                        }
                        else {
                            cut_count = 1;
                            cut_values[0] = 0;
                            for (support_index = 0; support_index < proof_counts[query_atom]; support_index++) {
                                support_mask = proof_values[((query_atom * 3432) + support_index)];
                                next_count = 0;
                                for (cut_index = 0; cut_index < cut_count; cut_index++) {
                                    cut_mask = cut_values[cut_index];
                                    if ((cut_mask & support_mask) != 0) {
                                        candidate_mask = cut_mask;
                                        found_subset = 0;
                                        for (existing_index = 0; existing_index < next_count; existing_index++) {
                                            existing_mask = next_cut_values[(0 + existing_index)];
                                            if ((existing_mask & candidate_mask) == existing_mask) {
                                                found_subset = 1;
                                            }
                                        }
                                        if (found_subset == 0) {
                                            kept_count = 0;
                                            for (existing_index = 0; existing_index < next_count; existing_index++) {
                                                existing_mask = next_cut_values[(0 + existing_index)];
                                                if ((existing_mask & candidate_mask) != candidate_mask) {
                                                    next_cut_values[(0 + kept_count)] = existing_mask;
                                                    kept_count += 1;
                                                }
                                            }
                                            next_cut_values[(0 + kept_count)] = candidate_mask;
                                            next_count = (kept_count + 1);
                                        }
                                    }
                                    else {
                                        for (slot = 0; slot < slot_count; slot++) {
                                            if ((support_mask & (1 << slot)) != 0) {
                                                candidate_mask = (cut_mask | (1 << slot));
                                                found_subset = 0;
                                                for (existing_index = 0; existing_index < next_count; existing_index++) {
                                                    existing_mask = next_cut_values[(0 + existing_index)];
                                                    if ((existing_mask & candidate_mask) == existing_mask) {
                                                        found_subset = 1;
                                                    }
                                                }
                                                if (found_subset == 0) {
                                                    kept_count = 0;
                                                    for (existing_index = 0; existing_index < next_count; existing_index++) {
                                                        existing_mask = next_cut_values[(0 + existing_index)];
                                                        if ((existing_mask & candidate_mask) != candidate_mask) {
                                                            next_cut_values[(0 + kept_count)] = existing_mask;
                                                            kept_count += 1;
                                                        }
                                                    }
                                                    next_cut_values[(0 + kept_count)] = candidate_mask;
                                                    next_count = (kept_count + 1);
                                                }
                                            }
                                        }
                                    }
                                }
                                cut_count = next_count;
                                for (cut_index = 0; cut_index < cut_count; cut_index++) {
                                    cut_values[cut_index] = next_cut_values[cut_index];
                                }
                            }
                            result_count = cut_count;
                            output.push(String("B"));
                        }
                        output.push(String(query_atom));
                        output.push(String(result_count));
                        for (mask = 0; mask < (1 << slot_count); mask++) {
                            ordered_masks[mask] = 0;
                        }
                        for (result_index = 0; result_index < result_count; result_index++) {
                            ordered_masks[cut_values[result_index]] = 1;
                        }
                        for (mask = 0; mask < (1 << slot_count); mask++) {
                            if (ordered_masks[mask] != 0) {
                                output.push(String(mask));
                            }
                        }
                    }
                }
            }
        }
    }
    for (atom = 0; atom < atom_count; atom++) {
        truth[atom] = 0;
    }
    for (slot = 0; slot < slot_count; slot++) {
        if (active[slot] != 0) {
            truth[fact_atoms[slot]] = 1;
        }
    }
    changed = 1;
    while (changed != 0) {
        changed = 0;
        for (rule = 0; rule < ground_count; rule++) {
            satisfied = 1;
            if ((rule_lengths[rule] >= 1) && (truth[rule_first[rule]] == 0)) {
                satisfied = 0;
            }
            if ((rule_lengths[rule] == 2) && (truth[rule_second[rule]] == 0)) {
                satisfied = 0;
            }
            if ((satisfied != 0) && (truth[rule_heads[rule]] == 0)) {
                truth[rule_heads[rule]] = 1;
                changed = 1;
            }
        }
    }
    output.push(String("F"));
    reached_count = 0;
    for (atom = 0; atom < atom_count; atom++) {
        reached_count += truth[atom];
    }
    output.push(String(reached_count));
    for (atom = 0; atom < atom_count; atom++) {
        if (truth[atom] != 0) {
            output.push(String(atom));
        }
    }
    return output.join(" ");
}
