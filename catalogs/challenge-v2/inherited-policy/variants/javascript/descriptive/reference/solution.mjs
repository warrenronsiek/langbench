export function solve(line) {
    const tokens = line.trim().split(/\s+/).map(Number);
    const answers = [];
    let allow = 0;
    let cell = 0;
    let cursor = 0;
    let deny = 0;
    let edge_count = 0;
    let kind = 0;
    let left = 0;
    let operation_count = 0;
    let path_index = 0;
    let path_length = 0;
    let pattern_index = 0;
    let query_count = 0;
    let right = 0;
    let role_count = 0;
    let rule_count = 0;
    let symbol = 0;
    let witness_count = 0;
    const parents = new Array(36).fill(0);
    const reachable = new Array(6).fill(0);
    const rule_role = new Array(12).fill(0);
    const rule_effect = new Array(12).fill(0);
    const rule_action = new Array(12).fill(0);
    const pattern_length = new Array(12).fill(0);
    const patterns = new Array(60).fill(0);
    const active = new Array(12).fill(0);
    const path = new Array(6).fill(0);
    const matches = new Array(12).fill(0);
    const dynamic = new Array(49).fill(0);
    answers.push(0);
    role_count = tokens[0];
    edge_count = tokens[1];
    rule_count = tokens[2];
    operation_count = tokens[3];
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
    for (let edge_index = 0; edge_index < edge_count; edge_index++) {
        parents[((tokens[cursor] * 6) + tokens[(cursor + 1)])] = 1;
        cursor += 2;
    }
    for (let rule_index = 0; rule_index < rule_count; rule_index++) {
        rule_role[rule_index] = tokens[cursor];
        rule_effect[rule_index] = tokens[(cursor + 1)];
        rule_action[rule_index] = tokens[(cursor + 2)];
        pattern_length[rule_index] = tokens[(cursor + 3)];
        active[rule_index] = 1;
        cursor += 4;
        for (let pattern_index = 0; pattern_index < pattern_length[rule_index]; pattern_index++) {
            patterns[((rule_index * 5) + pattern_index)] = tokens[cursor];
            cursor += 1;
        }
    }
    query_count = 0;
    for (let operation_index = 0; operation_index < operation_count; operation_index++) {
        kind = tokens[cursor];
        left = tokens[(cursor + 1)];
        right = tokens[(cursor + 2)];
        path_length = tokens[(cursor + 3)];
        cursor += 4;
        for (let path_index = 0; path_index < path_length; path_index++) {
            path[path_index] = tokens[cursor];
            cursor += 1;
        }
        if ((kind == 0)) {
            parents[((left * 6) + right)] = 1;
        }
        if ((kind == 1)) {
            parents[((left * 6) + right)] = 0;
        }
        if ((kind == 2)) {
            active[left] = 1;
        }
        if ((kind == 3)) {
            active[left] = 0;
        }
        if ((kind == 4)) {
            query_count += 1;
            for (let role_index = 0; role_index < role_count; role_index++) {
                reachable[role_index] = ((role_index == left) ? 1 : 0);
            }
            for (let closure_step = 0; closure_step < role_count; closure_step++) {
                for (let role_index = 0; role_index < role_count; role_index++) {
                    for (let parent_index = 0; parent_index < role_count; parent_index++) {
                        if (((reachable[role_index] != 0) && (parents[((role_index * 6) + parent_index)] != 0))) {
                            reachable[parent_index] = 1;
                        }
                    }
                }
            }
            allow = 0;
            deny = 0;
            witness_count = 0;
            for (let rule_index = 0; rule_index < rule_count; rule_index++) {
                matches[rule_index] = 0;
                if (((active[rule_index] != 0) && (reachable[rule_role[rule_index]] != 0) && ((rule_action[rule_index] == right) || (rule_action[rule_index] == 3)))) {
                    for (let cell_index = 0; cell_index < 49; cell_index++) {
                        dynamic[cell_index] = 0;
                    }
                    pattern_index = pattern_length[rule_index];
                    while ((pattern_index >= 0)) {
                        path_index = path_length;
                        while ((path_index >= 0)) {
                            cell = ((pattern_index * 7) + path_index);
                            if ((pattern_index == pattern_length[rule_index])) {
                                dynamic[cell] = ((path_index == path_length) ? 1 : 0);
                            }
                            else {
                                symbol = patterns[((rule_index * 5) + pattern_index)];
                                if ((symbol == 5)) {
                                    dynamic[cell] = (((dynamic[(((pattern_index + 1) * 7) + path_index)] != 0) || ((path_index < path_length) && (dynamic[(cell + 1)] != 0))) ? 1 : 0);
                                }
                                else {
                                    dynamic[cell] = (((path_index < path_length) && ((symbol == 4) || (symbol == path[path_index])) && (dynamic[((((pattern_index + 1) * 7) + path_index) + 1)] != 0)) ? 1 : 0);
                                }
                            }
                            path_index -= 1;
                        }
                        pattern_index -= 1;
                    }
                    if ((dynamic[0] != 0)) {
                        matches[rule_index] = 1;
                        witness_count += 1;
                        if ((rule_effect[rule_index] == 1)) {
                            allow = 1;
                        }
                        else {
                            deny = 1;
                        }
                    }
                }
            }
            answers.push((((allow != 0) && !(deny != 0)) ? 1 : 0));
            answers.push(witness_count);
            for (let rule_index = 0; rule_index < rule_count; rule_index++) {
                if ((matches[rule_index] != 0)) {
                    answers.push(rule_index);
                }
            }
        }
    }
    answers[0] = query_count;
    return answers.join(' ');
}
