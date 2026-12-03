pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut atom: i64 = 0;
    let mut atom_count: i64 = 0;
    let mut body_atom: i64 = 0;
    let mut body_length: i64 = 0;
    let mut candidate_mask: i64 = 0;
    let mut changed: i64 = 0;
    let mut command: i64 = 0;
    let mut command_count: i64 = 0;
    let mut cursor: i64 = 0;
    let mut cut_count: i64 = 0;
    let mut cut_index: i64 = 0;
    let mut cut_mask: i64 = 0;
    let mut domain: i64 = 0;
    let mut duplicate_ground: i64 = 0;
    let mut earlier_rule: i64 = 0;
    let mut equal_ground: i64 = 0;
    let mut existing_index: i64 = 0;
    let mut existing_mask: i64 = 0;
    let mut first_atom: i64 = 0;
    let mut first_count: i64 = 0;
    let mut first_index: i64 = 0;
    let mut first_variable: i64 = 0;
    let mut found_subset: i64 = 0;
    let mut ground_count: i64 = 0;
    let mut head_left: i64 = 0;
    let mut head_predicate: i64 = 0;
    let mut head_right: i64 = 0;
    let mut kept_count: i64 = 0;
    let mut kind: i64 = 0;
    let mut left: i64 = 0;
    let mut mask: i64 = 0;
    let mut next_count: i64 = 0;
    let mut predicate: i64 = 0;
    let mut predicate_count: i64 = 0;
    let mut query_atom: i64 = 0;
    let mut reached_count: i64 = 0;
    let mut result_count: i64 = 0;
    let mut result_index: i64 = 0;
    let mut right: i64 = 0;
    let mut rule: i64 = 0;
    let mut rule_count: i64 = 0;
    let mut rule_part: i64 = 0;
    let mut satisfied: i64 = 0;
    let mut second_atom: i64 = 0;
    let mut second_count: i64 = 0;
    let mut second_index: i64 = 0;
    let mut second_variable: i64 = 0;
    let mut slot: i64 = 0;
    let mut slot_count: i64 = 0;
    let mut support_index: i64 = 0;
    let mut support_mask: i64 = 0;
    let mut target_atom: i64 = 0;
    let mut third_variable: i64 = 0;
    let mut fact_atoms: Vec<i64> = vec![0; 14];
    let mut active: Vec<i64> = vec![0; 14];
    let mut truth: Vec<i64> = vec![0; 36];
    let mut rule_heads: Vec<i64> = vec![0; 216];
    let mut rule_lengths: Vec<i64> = vec![0; 216];
    let mut rule_first: Vec<i64> = vec![0; 216];
    let mut rule_second: Vec<i64> = vec![0; 216];
    let mut variables: Vec<i64> = vec![0; 3];
    let mut terms: Vec<i64> = vec![0; 9];
    let mut proof_counts: Vec<i64> = vec![0; 36];
    let mut proof_values: Vec<i64> = vec![0; 123552];
    let mut cut_values: Vec<i64> = vec![0; 3432];
    let mut next_cut_values: Vec<i64> = vec![0; 3432];
    let mut ordered_masks: Vec<i64> = vec![0; 16384];
    domain = tokens[(0) as usize];
    predicate_count = tokens[(1) as usize];
    slot_count = tokens[(2) as usize];
    rule_count = tokens[(3) as usize];
    command_count = tokens[(4) as usize];
    atom_count = ((predicate_count * domain) * domain);
    cursor = 5;
    for slot in 0..slot_count {
        predicate = tokens[(cursor) as usize];
        left = tokens[((cursor + 1)) as usize];
        right = tokens[((cursor + 2)) as usize];
        cursor += 3;
        if (predicate >= 0) {
            active[(slot) as usize] = 1;
            fact_atoms[(slot) as usize] = ((((predicate * domain) + left) * domain) + right);
        }
    }
    ground_count = 0;
    for rule in 0..rule_count {
        head_predicate = tokens[(cursor) as usize];
        head_left = tokens[((cursor + 1)) as usize];
        head_right = tokens[((cursor + 2)) as usize];
        body_length = tokens[((cursor + 3)) as usize];
        cursor += 4;
        for rule_part in 0..(body_length * 3) {
            terms[(rule_part) as usize] = tokens[((cursor + rule_part)) as usize];
        }
        cursor += (body_length * 3);
        for first_variable in 0..domain {
            variables[(0) as usize] = first_variable;
            for second_variable in 0..domain {
                variables[(1) as usize] = second_variable;
                for third_variable in 0..domain {
                    variables[(2) as usize] = third_variable;
                    left = head_left;
                    right = head_right;
                    if (left < 0) {
                        left = variables[(((-left) - 1)) as usize];
                    }
                    if (right < 0) {
                        right = variables[(((-right) - 1)) as usize];
                    }
                    rule_heads[(ground_count) as usize] = ((((head_predicate * domain) + left) * domain) + right);
                    rule_lengths[(ground_count) as usize] = body_length;
                    for rule_part in 0..body_length {
                        predicate = terms[((rule_part * 3)) as usize];
                        left = terms[(((rule_part * 3) + 1)) as usize];
                        right = terms[(((rule_part * 3) + 2)) as usize];
                        if (left < 0) {
                            left = variables[(((-left) - 1)) as usize];
                        }
                        if (right < 0) {
                            right = variables[(((-right) - 1)) as usize];
                        }
                        body_atom = ((((predicate * domain) + left) * domain) + right);
                        if (rule_part == 0) {
                            rule_first[(ground_count) as usize] = body_atom;
                        }
                        else {
                            rule_second[(ground_count) as usize] = body_atom;
                        }
                    }
                    duplicate_ground = 0;
                    for earlier_rule in 0..ground_count {
                        equal_ground = 1;
                        if (rule_heads[(earlier_rule) as usize] != rule_heads[(ground_count) as usize]) {
                            equal_ground = 0;
                        }
                        if (rule_lengths[(earlier_rule) as usize] != rule_lengths[(ground_count) as usize]) {
                            equal_ground = 0;
                        }
                        if ((body_length >= 1) && (rule_first[(earlier_rule) as usize] != rule_first[(ground_count) as usize])) {
                            equal_ground = 0;
                        }
                        if ((body_length == 2) && (rule_second[(earlier_rule) as usize] != rule_second[(ground_count) as usize])) {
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
    for command in 0..command_count {
        kind = tokens[(cursor) as usize];
        cursor += 1;
        if (kind == 0) {
            slot = tokens[(cursor) as usize];
            predicate = tokens[((cursor + 1)) as usize];
            left = tokens[((cursor + 2)) as usize];
            right = tokens[((cursor + 3)) as usize];
            cursor += 4;
            active[(slot) as usize] = 1;
            fact_atoms[(slot) as usize] = ((((predicate * domain) + left) * domain) + right);
            output.push(("W").to_string());
            output.push((slot).to_string());
        }
        else {
            if (kind == 1) {
                slot = tokens[(cursor) as usize];
                cursor += 1;
                active[(slot) as usize] = 0;
                output.push(("D").to_string());
                output.push((slot).to_string());
            }
            else {
                for atom in 0..atom_count {
                    truth[(atom) as usize] = 0;
                }
                for slot in 0..slot_count {
                    if (active[(slot) as usize] != 0) {
                        truth[(fact_atoms[(slot) as usize]) as usize] = 1;
                    }
                }
                changed = 1;
                while (changed != 0) {
                    changed = 0;
                    for rule in 0..ground_count {
                        satisfied = 1;
                        if ((rule_lengths[(rule) as usize] >= 1) && (truth[(rule_first[(rule) as usize]) as usize] == 0)) {
                            satisfied = 0;
                        }
                        if ((rule_lengths[(rule) as usize] == 2) && (truth[(rule_second[(rule) as usize]) as usize] == 0)) {
                            satisfied = 0;
                        }
                        if ((satisfied != 0) && (truth[(rule_heads[(rule) as usize]) as usize] == 0)) {
                            truth[(rule_heads[(rule) as usize]) as usize] = 1;
                            changed = 1;
                        }
                    }
                }
                if (kind == 3) {
                    output.push(("S").to_string());
                    reached_count = 0;
                    for atom in 0..atom_count {
                        reached_count += truth[(atom) as usize];
                    }
                    output.push((reached_count).to_string());
                    for atom in 0..atom_count {
                        if (truth[(atom) as usize] != 0) {
                            output.push((atom).to_string());
                        }
                    }
                }
                else {
                    predicate = tokens[(cursor) as usize];
                    left = tokens[((cursor + 1)) as usize];
                    right = tokens[((cursor + 2)) as usize];
                    cursor += 3;
                    query_atom = ((((predicate * domain) + left) * domain) + right);
                    if (kind == 2) {
                        output.push(("A").to_string());
                        output.push((truth[(query_atom) as usize]).to_string());
                    }
                    else {
                        for atom in 0..atom_count {
                            proof_counts[(atom) as usize] = 0;
                        }
                        for slot in 0..slot_count {
                            if (active[(slot) as usize] != 0) {
                                target_atom = fact_atoms[(slot) as usize];
                                candidate_mask = (1 << slot);
                                found_subset = 0;
                                for existing_index in 0..proof_counts[(target_atom) as usize] {
                                    existing_mask = proof_values[(((target_atom * 3432) + existing_index)) as usize];
                                    if ((existing_mask & candidate_mask) == existing_mask) {
                                        found_subset = 1;
                                    }
                                }
                                if (found_subset == 0) {
                                    kept_count = 0;
                                    for existing_index in 0..proof_counts[(target_atom) as usize] {
                                        existing_mask = proof_values[(((target_atom * 3432) + existing_index)) as usize];
                                        if ((existing_mask & candidate_mask) != candidate_mask) {
                                            proof_values[(((target_atom * 3432) + kept_count)) as usize] = existing_mask;
                                            kept_count += 1;
                                        }
                                    }
                                    proof_values[(((target_atom * 3432) + kept_count)) as usize] = candidate_mask;
                                    proof_counts[(target_atom) as usize] = (kept_count + 1);
                                    changed = 1;
                                }
                            }
                        }
                        changed = 1;
                        while (changed != 0) {
                            changed = 0;
                            for rule in 0..ground_count {
                                target_atom = rule_heads[(rule) as usize];
                                if (rule_lengths[(rule) as usize] == 0) {
                                    candidate_mask = 0;
                                    found_subset = 0;
                                    for existing_index in 0..proof_counts[(target_atom) as usize] {
                                        existing_mask = proof_values[(((target_atom * 3432) + existing_index)) as usize];
                                        if ((existing_mask & candidate_mask) == existing_mask) {
                                            found_subset = 1;
                                        }
                                    }
                                    if (found_subset == 0) {
                                        kept_count = 0;
                                        for existing_index in 0..proof_counts[(target_atom) as usize] {
                                            existing_mask = proof_values[(((target_atom * 3432) + existing_index)) as usize];
                                            if ((existing_mask & candidate_mask) != candidate_mask) {
                                                proof_values[(((target_atom * 3432) + kept_count)) as usize] = existing_mask;
                                                kept_count += 1;
                                            }
                                        }
                                        proof_values[(((target_atom * 3432) + kept_count)) as usize] = candidate_mask;
                                        proof_counts[(target_atom) as usize] = (kept_count + 1);
                                        changed = 1;
                                    }
                                }
                                else {
                                    if (rule_lengths[(rule) as usize] == 1) {
                                        first_atom = rule_first[(rule) as usize];
                                        first_count = proof_counts[(first_atom) as usize];
                                        for first_index in 0..first_count {
                                            candidate_mask = proof_values[(((first_atom * 3432) + first_index)) as usize];
                                            found_subset = 0;
                                            for existing_index in 0..proof_counts[(target_atom) as usize] {
                                                existing_mask = proof_values[(((target_atom * 3432) + existing_index)) as usize];
                                                if ((existing_mask & candidate_mask) == existing_mask) {
                                                    found_subset = 1;
                                                }
                                            }
                                            if (found_subset == 0) {
                                                kept_count = 0;
                                                for existing_index in 0..proof_counts[(target_atom) as usize] {
                                                    existing_mask = proof_values[(((target_atom * 3432) + existing_index)) as usize];
                                                    if ((existing_mask & candidate_mask) != candidate_mask) {
                                                        proof_values[(((target_atom * 3432) + kept_count)) as usize] = existing_mask;
                                                        kept_count += 1;
                                                    }
                                                }
                                                proof_values[(((target_atom * 3432) + kept_count)) as usize] = candidate_mask;
                                                proof_counts[(target_atom) as usize] = (kept_count + 1);
                                                changed = 1;
                                            }
                                        }
                                    }
                                    else {
                                        first_atom = rule_first[(rule) as usize];
                                        second_atom = rule_second[(rule) as usize];
                                        first_count = proof_counts[(first_atom) as usize];
                                        second_count = proof_counts[(second_atom) as usize];
                                        for first_index in 0..first_count {
                                            for second_index in 0..second_count {
                                                candidate_mask = (proof_values[(((first_atom * 3432) + first_index)) as usize] | proof_values[(((second_atom * 3432) + second_index)) as usize]);
                                                found_subset = 0;
                                                for existing_index in 0..proof_counts[(target_atom) as usize] {
                                                    existing_mask = proof_values[(((target_atom * 3432) + existing_index)) as usize];
                                                    if ((existing_mask & candidate_mask) == existing_mask) {
                                                        found_subset = 1;
                                                    }
                                                }
                                                if (found_subset == 0) {
                                                    kept_count = 0;
                                                    for existing_index in 0..proof_counts[(target_atom) as usize] {
                                                        existing_mask = proof_values[(((target_atom * 3432) + existing_index)) as usize];
                                                        if ((existing_mask & candidate_mask) != candidate_mask) {
                                                            proof_values[(((target_atom * 3432) + kept_count)) as usize] = existing_mask;
                                                            kept_count += 1;
                                                        }
                                                    }
                                                    proof_values[(((target_atom * 3432) + kept_count)) as usize] = candidate_mask;
                                                    proof_counts[(target_atom) as usize] = (kept_count + 1);
                                                    changed = 1;
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                        if (kind == 4) {
                            result_count = proof_counts[(query_atom) as usize];
                            for result_index in 0..result_count {
                                cut_values[(result_index) as usize] = proof_values[(((query_atom * 3432) + result_index)) as usize];
                            }
                            output.push(("E").to_string());
                        }
                        else {
                            cut_count = 1;
                            cut_values[(0) as usize] = 0;
                            for support_index in 0..proof_counts[(query_atom) as usize] {
                                support_mask = proof_values[(((query_atom * 3432) + support_index)) as usize];
                                next_count = 0;
                                for cut_index in 0..cut_count {
                                    cut_mask = cut_values[(cut_index) as usize];
                                    if ((cut_mask & support_mask) != 0) {
                                        candidate_mask = cut_mask;
                                        found_subset = 0;
                                        for existing_index in 0..next_count {
                                            existing_mask = next_cut_values[((0 + existing_index)) as usize];
                                            if ((existing_mask & candidate_mask) == existing_mask) {
                                                found_subset = 1;
                                            }
                                        }
                                        if (found_subset == 0) {
                                            kept_count = 0;
                                            for existing_index in 0..next_count {
                                                existing_mask = next_cut_values[((0 + existing_index)) as usize];
                                                if ((existing_mask & candidate_mask) != candidate_mask) {
                                                    next_cut_values[((0 + kept_count)) as usize] = existing_mask;
                                                    kept_count += 1;
                                                }
                                            }
                                            next_cut_values[((0 + kept_count)) as usize] = candidate_mask;
                                            next_count = (kept_count + 1);
                                        }
                                    }
                                    else {
                                        for slot in 0..slot_count {
                                            if ((support_mask & (1 << slot)) != 0) {
                                                candidate_mask = (cut_mask | (1 << slot));
                                                found_subset = 0;
                                                for existing_index in 0..next_count {
                                                    existing_mask = next_cut_values[((0 + existing_index)) as usize];
                                                    if ((existing_mask & candidate_mask) == existing_mask) {
                                                        found_subset = 1;
                                                    }
                                                }
                                                if (found_subset == 0) {
                                                    kept_count = 0;
                                                    for existing_index in 0..next_count {
                                                        existing_mask = next_cut_values[((0 + existing_index)) as usize];
                                                        if ((existing_mask & candidate_mask) != candidate_mask) {
                                                            next_cut_values[((0 + kept_count)) as usize] = existing_mask;
                                                            kept_count += 1;
                                                        }
                                                    }
                                                    next_cut_values[((0 + kept_count)) as usize] = candidate_mask;
                                                    next_count = (kept_count + 1);
                                                }
                                            }
                                        }
                                    }
                                }
                                cut_count = next_count;
                                for cut_index in 0..cut_count {
                                    cut_values[(cut_index) as usize] = next_cut_values[(cut_index) as usize];
                                }
                            }
                            result_count = cut_count;
                            output.push(("B").to_string());
                        }
                        output.push((query_atom).to_string());
                        output.push((result_count).to_string());
                        for mask in 0..(1 << slot_count) {
                            ordered_masks[(mask) as usize] = 0;
                        }
                        for result_index in 0..result_count {
                            ordered_masks[(cut_values[(result_index) as usize]) as usize] = 1;
                        }
                        for mask in 0..(1 << slot_count) {
                            if (ordered_masks[(mask) as usize] != 0) {
                                output.push((mask).to_string());
                            }
                        }
                    }
                }
            }
        }
    }
    for atom in 0..atom_count {
        truth[(atom) as usize] = 0;
    }
    for slot in 0..slot_count {
        if (active[(slot) as usize] != 0) {
            truth[(fact_atoms[(slot) as usize]) as usize] = 1;
        }
    }
    changed = 1;
    while (changed != 0) {
        changed = 0;
        for rule in 0..ground_count {
            satisfied = 1;
            if ((rule_lengths[(rule) as usize] >= 1) && (truth[(rule_first[(rule) as usize]) as usize] == 0)) {
                satisfied = 0;
            }
            if ((rule_lengths[(rule) as usize] == 2) && (truth[(rule_second[(rule) as usize]) as usize] == 0)) {
                satisfied = 0;
            }
            if ((satisfied != 0) && (truth[(rule_heads[(rule) as usize]) as usize] == 0)) {
                truth[(rule_heads[(rule) as usize]) as usize] = 1;
                changed = 1;
            }
        }
    }
    output.push(("F").to_string());
    reached_count = 0;
    for atom in 0..atom_count {
        reached_count += truth[(atom) as usize];
    }
    output.push((reached_count).to_string());
    for atom in 0..atom_count {
        if (truth[(atom) as usize] != 0) {
            output.push((atom).to_string());
        }
    }
    output.join(" ")
}
