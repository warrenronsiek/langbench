pub fn solve(line: &str) -> String {
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut answers: Vec<i64> = Vec::new();
    let mut allow: i64 = 0;
    let mut cell: i64 = 0;
    let mut cursor: i64 = 0;
    let mut deny: i64 = 0;
    let mut edge_count: i64 = 0;
    let mut kind: i64 = 0;
    let mut left: i64 = 0;
    let mut operation_count: i64 = 0;
    let mut path_index: i64 = 0;
    let mut path_length: i64 = 0;
    let mut pattern_index: i64 = 0;
    let mut query_count: i64 = 0;
    let mut right: i64 = 0;
    let mut role_count: i64 = 0;
    let mut rule_count: i64 = 0;
    let mut symbol: i64 = 0;
    let mut witness_count: i64 = 0;
    let mut parents = [0i64; 36];
    let mut reachable = [0i64; 6];
    let mut rule_role = [0i64; 12];
    let mut rule_effect = [0i64; 12];
    let mut rule_action = [0i64; 12];
    let mut pattern_length = [0i64; 12];
    let mut patterns = [0i64; 60];
    let mut active = [0i64; 12];
    let mut path = [0i64; 6];
    let mut matches = [0i64; 12];
    let mut dynamic = [0i64; 49];
    answers.push(0);
    role_count = tokens[(0) as usize];
    edge_count = tokens[(1) as usize];
    rule_count = tokens[(2) as usize];
    operation_count = tokens[(3) as usize];
    cursor = 4;
    parents.fill(0);
    reachable.fill(0);
    rule_role.fill(0);
    rule_effect.fill(0);
    rule_action.fill(0);
    pattern_length.fill(0);
    patterns.fill(0);
    active.fill(0);
    path.fill(0);
    matches.fill(0);
    dynamic.fill(0);
    for edge_index in (0)..(edge_count) {
        parents[(((tokens[(cursor) as usize] * 6) + tokens[((cursor + 1)) as usize])) as usize] = 1;
        cursor += 2;
    }
    for rule_index in (0)..(rule_count) {
        rule_role[(rule_index) as usize] = tokens[(cursor) as usize];
        rule_effect[(rule_index) as usize] = tokens[((cursor + 1)) as usize];
        rule_action[(rule_index) as usize] = tokens[((cursor + 2)) as usize];
        pattern_length[(rule_index) as usize] = tokens[((cursor + 3)) as usize];
        active[(rule_index) as usize] = 1;
        cursor += 4;
        for pattern_index in (0)..(pattern_length[(rule_index) as usize]) {
            patterns[(((rule_index * 5) + pattern_index)) as usize] = tokens[(cursor) as usize];
            cursor += 1;
        }
    }
    query_count = 0;
    for operation_index in (0)..(operation_count) {
        kind = tokens[(cursor) as usize];
        left = tokens[((cursor + 1)) as usize];
        right = tokens[((cursor + 2)) as usize];
        path_length = tokens[((cursor + 3)) as usize];
        cursor += 4;
        for path_index in (0)..(path_length) {
            path[(path_index) as usize] = tokens[(cursor) as usize];
            cursor += 1;
        }
        if (kind == 0) {
            parents[(((left * 6) + right)) as usize] = 1;
        }
        if (kind == 1) {
            parents[(((left * 6) + right)) as usize] = 0;
        }
        if (kind == 2) {
            active[(left) as usize] = 1;
        }
        if (kind == 3) {
            active[(left) as usize] = 0;
        }
        if (kind == 4) {
            query_count += 1;
            for role_index in (0)..(role_count) {
                reachable[(role_index) as usize] = (if (role_index == left) { 1 } else { 0 });
            }
            for closure_step in (0)..(role_count) {
                for role_index in (0)..(role_count) {
                    for parent_index in (0)..(role_count) {
                        if ((reachable[(role_index) as usize] != 0) && (parents[(((role_index * 6) + parent_index)) as usize] != 0)) {
                            reachable[(parent_index) as usize] = 1;
                        }
                    }
                }
            }
            allow = 0;
            deny = 0;
            witness_count = 0;
            for rule_index in (0)..(rule_count) {
                matches[(rule_index) as usize] = 0;
                if ((active[(rule_index) as usize] != 0) && (reachable[(rule_role[(rule_index) as usize]) as usize] != 0) && ((rule_action[(rule_index) as usize] == right) || (rule_action[(rule_index) as usize] == 3))) {
                    for cell_index in (0)..(49) {
                        dynamic[(cell_index) as usize] = 0;
                    }
                    pattern_index = pattern_length[(rule_index) as usize];
                    while (pattern_index >= 0) {
                        path_index = path_length;
                        while (path_index >= 0) {
                            cell = ((pattern_index * 7) + path_index);
                            if (pattern_index == pattern_length[(rule_index) as usize]) {
                                dynamic[(cell) as usize] = (if (path_index == path_length) { 1 } else { 0 });
                            }
                            else {
                                symbol = patterns[(((rule_index * 5) + pattern_index)) as usize];
                                if (symbol == 5) {
                                    dynamic[(cell) as usize] = (if ((dynamic[((((pattern_index + 1) * 7) + path_index)) as usize] != 0) || ((path_index < path_length) && (dynamic[((cell + 1)) as usize] != 0))) { 1 } else { 0 });
                                }
                                else {
                                    dynamic[(cell) as usize] = (if ((path_index < path_length) && ((symbol == 4) || (symbol == path[(path_index) as usize])) && (dynamic[(((((pattern_index + 1) * 7) + path_index) + 1)) as usize] != 0)) { 1 } else { 0 });
                                }
                            }
                            path_index -= 1;
                        }
                        pattern_index -= 1;
                    }
                    if (dynamic[(0) as usize] != 0) {
                        matches[(rule_index) as usize] = 1;
                        witness_count += 1;
                        if (rule_effect[(rule_index) as usize] == 1) {
                            allow = 1;
                        }
                        else {
                            deny = 1;
                        }
                    }
                }
            }
            answers.push((if ((allow != 0) && !(deny != 0)) { 1 } else { 0 }));
            answers.push(witness_count);
            for rule_index in (0)..(rule_count) {
                if (matches[(rule_index) as usize] != 0) {
                    answers.push(rule_index);
                }
            }
        }
    }
    answers[(0) as usize] = query_count;
    answers.iter().map(|value| value.to_string()).collect::<Vec<_>>().join(" ")
}
