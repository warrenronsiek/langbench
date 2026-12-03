pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut atom: i64 = 0;
    let mut atom_count: i64 = 0;
    let mut body_atom: i64 = 0;
    let mut body_length: i64 = 0;
    let mut changed: i64 = 0;
    let mut command: i64 = 0;
    let mut command_count: i64 = 0;
    let mut cursor: i64 = 0;
    let mut domain: i64 = 0;
    let mut duplicate_ground: i64 = 0;
    let mut earlier_rule: i64 = 0;
    let mut equal_ground: i64 = 0;
    let mut first_variable: i64 = 0;
    let mut ground_count: i64 = 0;
    let mut head_left: i64 = 0;
    let mut head_predicate: i64 = 0;
    let mut head_right: i64 = 0;
    let mut kind: i64 = 0;
    let mut left: i64 = 0;
    let mut predicate: i64 = 0;
    let mut predicate_count: i64 = 0;
    let mut query_atom: i64 = 0;
    let mut reached_count: i64 = 0;
    let mut right: i64 = 0;
    let mut rule: i64 = 0;
    let mut rule_count: i64 = 0;
    let mut rule_part: i64 = 0;
    let mut satisfied: i64 = 0;
    let mut second_variable: i64 = 0;
    let mut slot: i64 = 0;
    let mut slot_count: i64 = 0;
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
                        output.push(("U").to_string());
                        output.push((kind).to_string());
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
