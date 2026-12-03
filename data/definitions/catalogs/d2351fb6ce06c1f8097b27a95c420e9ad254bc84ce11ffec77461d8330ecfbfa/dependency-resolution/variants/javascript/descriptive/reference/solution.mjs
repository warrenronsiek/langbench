export function solve(line) {
    const tokens = line.trim().split(/\s+/).map(Number);
    const answers = [];
    let available = 0;
    let cursor = 0;
    let depth = 0;
    let found = 0;
    let inside = 0;
    let next_version = 0;
    let order_count = 0;
    let package_id = 0;
    let package_count = 0;
    let root_count = 0;
    let rule_count = 0;
    let selected = 0;
    let selected_count = 0;
    let source = 0;
    let target = 0;
    let valid = 0;
    const masks = new Array(6).fill(0);
    const root_low = new Array(6).fill(0);
    const root_high = new Array(6).fill(0);
    const rule_source = new Array(30).fill(0);
    const rule_version = new Array(30).fill(0);
    const rule_kind = new Array(30).fill(0);
    const rule_target = new Array(30).fill(0);
    const rule_low = new Array(30).fill(0);
    const rule_high = new Array(30).fill(0);
    const assignment = new Array(6).fill(0);
    const reachable = new Array(6).fill(0);
    const edges = new Array(36).fill(0);
    const built = new Array(6).fill(0);
    const ordering = new Array(6).fill(0);
    package_count = tokens[0];
    root_count = tokens[1];
    rule_count = tokens[2];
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
    for (let package_index = 0; package_index < package_count; package_index++) {
        masks[package_index] = tokens[cursor];
        root_high[package_index] = 3;
        cursor += 1;
    }
    for (let root_index = 0; root_index < root_count; root_index++) {
        package_id = tokens[cursor];
        root_low[package_id] = Math.max(root_low[package_id], tokens[(cursor + 1)]);
        root_high[package_id] = Math.min(root_high[package_id], tokens[(cursor + 2)]);
        cursor += 3;
    }
    for (let rule_index = 0; rule_index < rule_count; rule_index++) {
        rule_source[rule_index] = tokens[cursor];
        rule_version[rule_index] = tokens[(cursor + 1)];
        rule_kind[rule_index] = tokens[(cursor + 2)];
        rule_target[rule_index] = tokens[(cursor + 3)];
        rule_low[rule_index] = tokens[(cursor + 4)];
        rule_high[rule_index] = tokens[(cursor + 5)];
        cursor += 6;
    }
    for (let package_index = 0; package_index < package_count; package_index++) {
        assignment[package_index] = (-1);
    }
    depth = 0;
    found = 0;
    while ((depth >= 0)) {
        next_version = (assignment[depth] + 1);
        while ((next_version <= 3)) {
            if (((next_version == 0) || ((masks[depth] & (1 << (next_version - 1))) != 0))) {
                break;
            }
            next_version += 1;
        }
        if ((next_version > 3)) {
            assignment[depth] = (-1);
            depth -= 1;
            continue;
        }
        assignment[depth] = next_version;
        valid = 1;
        for (let package_index = 0; package_index < (depth + 1); package_index++) {
            if (((root_low[package_index] > 0) && ((assignment[package_index] < root_low[package_index]) || (assignment[package_index] > root_high[package_index])))) {
                valid = 0;
            }
        }
        for (let rule_index = 0; rule_index < rule_count; rule_index++) {
            source = rule_source[rule_index];
            target = rule_target[rule_index];
            if (((source <= depth) && (target <= depth) && (assignment[source] == rule_version[rule_index]))) {
                inside = (((rule_low[rule_index] <= assignment[target]) && (assignment[target] <= rule_high[rule_index])) ? 1 : 0);
                if ((((rule_kind[rule_index] == 0) && !(inside != 0)) || ((rule_kind[rule_index] == 1) && (inside != 0)))) {
                    valid = 0;
                }
            }
        }
        if (!(valid != 0)) {
            continue;
        }
        if (((depth + 1) < package_count)) {
            depth += 1;
            assignment[depth] = (-1);
            continue;
        }
        for (let package_index = 0; package_index < package_count; package_index++) {
            reachable[package_index] = ((root_low[package_index] > 0) ? 1 : 0);
            built[package_index] = 0;
        }
        for (let edge_index = 0; edge_index < 36; edge_index++) {
            edges[edge_index] = 0;
        }
        for (let rule_index = 0; rule_index < rule_count; rule_index++) {
            source = rule_source[rule_index];
            target = rule_target[rule_index];
            if (((assignment[source] == rule_version[rule_index]) && (rule_kind[rule_index] == 0))) {
                edges[((target * 6) + source)] = 1;
            }
        }
        for (let closure_step = 0; closure_step < package_count; closure_step++) {
            for (let dependency = 0; dependency < package_count; dependency++) {
                for (let owner = 0; owner < package_count; owner++) {
                    if (((reachable[owner] != 0) && (edges[((dependency * 6) + owner)] != 0))) {
                        reachable[dependency] = 1;
                    }
                }
            }
        }
        selected_count = 0;
        for (let package_index = 0; package_index < package_count; package_index++) {
            if ((assignment[package_index] > 0)) {
                selected_count += 1;
                if (!(reachable[package_index] != 0)) {
                    valid = 0;
                }
            }
        }
        order_count = 0;
        for (let build_step = 0; build_step < selected_count; build_step++) {
            selected = (-1);
            for (let candidate = 0; candidate < package_count; candidate++) {
                if (((assignment[candidate] > 0) && !(built[candidate] != 0))) {
                    available = 1;
                    for (let predecessor = 0; predecessor < package_count; predecessor++) {
                        if (((edges[((predecessor * 6) + candidate)] != 0) && !(built[predecessor] != 0))) {
                            available = 0;
                        }
                    }
                    if (((available != 0) && (selected < 0))) {
                        selected = candidate;
                    }
                }
            }
            if ((selected < 0)) {
                valid = 0;
            }
            else {
                built[selected] = 1;
                ordering[order_count] = selected;
                order_count += 1;
            }
        }
        if ((valid != 0)) {
            found = 1;
            answers.push(1);
            for (let package_index = 0; package_index < package_count; package_index++) {
                answers.push(assignment[package_index]);
            }
            answers.push(order_count);
            for (let order_index = 0; order_index < order_count; order_index++) {
                answers.push(ordering[order_index]);
            }
            break;
        }
    }
    if (!(found != 0)) {
        answers.push(0);
    }
    return answers.join(' ');
}
