pub fn solve(line: &str) -> String {
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut answers: Vec<i64> = Vec::new();
    let mut available: i64 = 0;
    let mut cursor: i64 = 0;
    let mut depth: i64 = 0;
    let mut found: i64 = 0;
    let mut inside: i64 = 0;
    let mut next_version: i64 = 0;
    let mut order_count: i64 = 0;
    let mut package: i64 = 0;
    let mut package_count: i64 = 0;
    let mut root_count: i64 = 0;
    let mut rule_count: i64 = 0;
    let mut selected: i64 = 0;
    let mut selected_count: i64 = 0;
    let mut source: i64 = 0;
    let mut target: i64 = 0;
    let mut valid: i64 = 0;
    let mut masks = [0i64; 6];
    let mut root_low = [0i64; 6];
    let mut root_high = [0i64; 6];
    let mut rule_source = [0i64; 30];
    let mut rule_version = [0i64; 30];
    let mut rule_kind = [0i64; 30];
    let mut rule_target = [0i64; 30];
    let mut rule_low = [0i64; 30];
    let mut rule_high = [0i64; 30];
    let mut assignment = [0i64; 6];
    let mut reachable = [0i64; 6];
    let mut edges = [0i64; 36];
    let mut built = [0i64; 6];
    let mut ordering = [0i64; 6];
    package_count = tokens[(0) as usize];
    root_count = tokens[(1) as usize];
    rule_count = tokens[(2) as usize];
    cursor = 3;
    masks.fill(0);
    root_low.fill(0);
    root_high.fill(0);
    rule_source.fill(0);
    rule_version.fill(0);
    rule_kind.fill(0);
    rule_target.fill(0);
    rule_low.fill(0);
    rule_high.fill(0);
    assignment.fill(0);
    reachable.fill(0);
    edges.fill(0);
    built.fill(0);
    ordering.fill(0);
    for package_index in (0)..(package_count) {
        masks[(package_index) as usize] = tokens[(cursor) as usize];
        root_high[(package_index) as usize] = 3;
        cursor += 1;
    }
    for root_index in (0)..(root_count) {
        package = tokens[(cursor) as usize];
        root_low[(package) as usize] = (root_low[(package) as usize]).max(tokens[((cursor + 1)) as usize]);
        root_high[(package) as usize] = (root_high[(package) as usize]).min(tokens[((cursor + 2)) as usize]);
        cursor += 3;
    }
    for rule_index in (0)..(rule_count) {
        rule_source[(rule_index) as usize] = tokens[(cursor) as usize];
        rule_version[(rule_index) as usize] = tokens[((cursor + 1)) as usize];
        rule_kind[(rule_index) as usize] = tokens[((cursor + 2)) as usize];
        rule_target[(rule_index) as usize] = tokens[((cursor + 3)) as usize];
        rule_low[(rule_index) as usize] = tokens[((cursor + 4)) as usize];
        rule_high[(rule_index) as usize] = tokens[((cursor + 5)) as usize];
        cursor += 6;
    }
    for package_index in (0)..(package_count) {
        assignment[(package_index) as usize] = (-1);
    }
    depth = 0;
    found = 0;
    while (depth >= 0) {
        next_version = (assignment[(depth) as usize] + 1);
        while (next_version <= 3) {
            if ((next_version == 0) || ((masks[(depth) as usize] & (1 << (next_version - 1))) != 0)) {
                break;
            }
            next_version += 1;
        }
        if (next_version > 3) {
            assignment[(depth) as usize] = (-1);
            depth -= 1;
            continue;
        }
        assignment[(depth) as usize] = next_version;
        valid = 1;
        for package_index in (0)..((depth + 1)) {
            if ((root_low[(package_index) as usize] > 0) && ((assignment[(package_index) as usize] < root_low[(package_index) as usize]) || (assignment[(package_index) as usize] > root_high[(package_index) as usize]))) {
                valid = 0;
            }
        }
        for rule_index in (0)..(rule_count) {
            source = rule_source[(rule_index) as usize];
            target = rule_target[(rule_index) as usize];
            if ((source <= depth) && (target <= depth) && (assignment[(source) as usize] == rule_version[(rule_index) as usize])) {
                inside = (if ((rule_low[(rule_index) as usize] <= assignment[(target) as usize]) && (assignment[(target) as usize] <= rule_high[(rule_index) as usize])) { 1 } else { 0 });
                if (((rule_kind[(rule_index) as usize] == 0) && !(inside != 0)) || ((rule_kind[(rule_index) as usize] == 1) && (inside != 0))) {
                    valid = 0;
                }
            }
        }
        if !(valid != 0) {
            continue;
        }
        if ((depth + 1) < package_count) {
            depth += 1;
            assignment[(depth) as usize] = (-1);
            continue;
        }
        for package_index in (0)..(package_count) {
            reachable[(package_index) as usize] = (if (root_low[(package_index) as usize] > 0) { 1 } else { 0 });
            built[(package_index) as usize] = 0;
        }
        for edge_index in (0)..(36) {
            edges[(edge_index) as usize] = 0;
        }
        for rule_index in (0)..(rule_count) {
            source = rule_source[(rule_index) as usize];
            target = rule_target[(rule_index) as usize];
            if ((assignment[(source) as usize] == rule_version[(rule_index) as usize]) && (rule_kind[(rule_index) as usize] == 0)) {
                edges[(((target * 6) + source)) as usize] = 1;
            }
        }
        for closure_step in (0)..(package_count) {
            for dependency in (0)..(package_count) {
                for owner in (0)..(package_count) {
                    if ((reachable[(owner) as usize] != 0) && (edges[(((dependency * 6) + owner)) as usize] != 0)) {
                        reachable[(dependency) as usize] = 1;
                    }
                }
            }
        }
        selected_count = 0;
        for package_index in (0)..(package_count) {
            if (assignment[(package_index) as usize] > 0) {
                selected_count += 1;
                if !(reachable[(package_index) as usize] != 0) {
                    valid = 0;
                }
            }
        }
        order_count = 0;
        for build_step in (0)..(selected_count) {
            selected = (-1);
            for candidate in (0)..(package_count) {
                if ((assignment[(candidate) as usize] > 0) && !(built[(candidate) as usize] != 0)) {
                    available = 1;
                    for predecessor in (0)..(package_count) {
                        if ((edges[(((predecessor * 6) + candidate)) as usize] != 0) && !(built[(predecessor) as usize] != 0)) {
                            available = 0;
                        }
                    }
                    if ((available != 0) && (selected < 0)) {
                        selected = candidate;
                    }
                }
            }
            if (selected < 0) {
                valid = 0;
            }
            else {
                built[(selected) as usize] = 1;
                ordering[(order_count) as usize] = selected;
                order_count += 1;
            }
        }
        if (valid != 0) {
            found = 1;
            answers.push(1);
            for package_index in (0)..(package_count) {
                answers.push(assignment[(package_index) as usize]);
            }
            answers.push(order_count);
            for order_index in (0)..(order_count) {
                answers.push(ordering[(order_index) as usize]);
            }
            break;
        }
    }
    if !(found != 0) {
        answers.push(0);
    }
    answers.iter().map(|value| value.to_string()).collect::<Vec<_>>().join(" ")
}
