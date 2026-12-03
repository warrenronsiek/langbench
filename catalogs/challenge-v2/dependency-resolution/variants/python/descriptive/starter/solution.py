def solve(line):
    tokens = list(map(int, line.split()))
    answers = []
    package_count = tokens[0]
    root_count = tokens[1]
    rule_count = tokens[2]
    cursor = 3
    masks = [0] * 6
    root_low = [0] * 6
    root_high = [0] * 6
    rule_source = [0] * 30
    rule_version = [0] * 30
    rule_kind = [0] * 30
    rule_target = [0] * 30
    rule_low = [0] * 30
    rule_high = [0] * 30
    assignment = [0] * 6
    reachable = [0] * 6
    edges = [0] * 36
    built = [0] * 6
    ordering = [0] * 6
    for package_index in range(package_count):
        masks[package_index] = tokens[cursor]
        root_high[package_index] = 3
        cursor += 1
    for root_index in range(root_count):
        package = tokens[cursor]
        root_low[package] = max(root_low[package], tokens[cursor + 1])
        root_high[package] = min(root_high[package], tokens[cursor + 2])
        cursor += 3
    for rule_index in range(rule_count):
        rule_source[rule_index] = tokens[cursor]
        rule_version[rule_index] = tokens[cursor + 1]
        rule_kind[rule_index] = tokens[cursor + 2]
        rule_target[rule_index] = tokens[cursor + 3]
        rule_low[rule_index] = tokens[cursor + 4]
        rule_high[rule_index] = tokens[cursor + 5]
        cursor += 6

    valid = 1
    for package_index in range(package_count):
        if root_low[package_index] > 0:
            assignment[package_index] = 1
    for closure_step in range(package_count):
        for rule_index in range(rule_count):
            if assignment[rule_source[rule_index]] == 1 and rule_version[rule_index] == 1 and rule_kind[rule_index] == 0:
                assignment[rule_target[rule_index]] = 1
    for package_index in range(package_count):
        if assignment[package_index] and not (masks[package_index] & 1):
            valid = 0
        if root_low[package_index] > 0 and not (root_low[package_index] <= assignment[package_index] and assignment[package_index] <= root_high[package_index]):
            valid = 0
    for rule_index in range(rule_count):
        if assignment[rule_source[rule_index]] == rule_version[rule_index]:
            inside = 1 if rule_low[rule_index] <= assignment[rule_target[rule_index]] and assignment[rule_target[rule_index]] <= rule_high[rule_index] else 0
            if (rule_kind[rule_index] == 0 and not inside) or (rule_kind[rule_index] == 1 and inside):
                valid = 0

    for package_index in range(package_count):
        reachable[package_index] = 1 if root_low[package_index] > 0 else 0
        built[package_index] = 0
    for edge_index in range(36):
        edges[edge_index] = 0
    for rule_index in range(rule_count):
        source = rule_source[rule_index]
        target = rule_target[rule_index]
        if assignment[source] == rule_version[rule_index] and rule_kind[rule_index] == 0:
            edges[target * 6 + source] = 1
    for closure_step in range(package_count):
        for dependency in range(package_count):
            for owner in range(package_count):
                if reachable[owner] and edges[dependency * 6 + owner]:
                    reachable[dependency] = 1
    selected_count = 0
    for package_index in range(package_count):
        if assignment[package_index] > 0:
            selected_count += 1
            if not reachable[package_index]:
                valid = 0
    order_count = 0
    for build_step in range(selected_count):
        selected = -1
        for candidate in range(package_count):
            if assignment[candidate] > 0 and not built[candidate]:
                available = 1
                for predecessor in range(package_count):
                    if edges[predecessor * 6 + candidate] and not built[predecessor]:
                        available = 0
                if available and selected < 0:
                    selected = candidate
        if selected < 0:
            valid = 0
        else:
            built[selected] = 1
            ordering[order_count] = selected
            order_count += 1

    if valid:

        answers.append(1)
        for package_index in range(package_count):
            answers.append(assignment[package_index])
        answers.append(order_count)
        for order_index in range(order_count):
            answers.append(ordering[order_index])

    else:
        answers.append(0)
    return ' '.join(map(str, answers))
