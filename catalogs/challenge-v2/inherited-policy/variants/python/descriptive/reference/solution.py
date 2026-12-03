def solve(line):
    tokens = list(map(int, line.split()))
    answers = []
    answers.append(0)
    role_count = tokens[0]
    edge_count = tokens[1]
    rule_count = tokens[2]
    operation_count = tokens[3]
    cursor = 4
    parents = [0] * 36
    reachable = [0] * 6
    rule_role = [0] * 12
    rule_effect = [0] * 12
    rule_action = [0] * 12
    pattern_length = [0] * 12
    patterns = [0] * 60
    active = [0] * 12
    path = [0] * 6
    matches = [0] * 12
    dynamic = [0] * 49
    for edge_index in range(edge_count):
        parents[tokens[cursor] * 6 + tokens[cursor + 1]] = 1
        cursor += 2
    for rule_index in range(rule_count):
        rule_role[rule_index] = tokens[cursor]
        rule_effect[rule_index] = tokens[cursor + 1]
        rule_action[rule_index] = tokens[cursor + 2]
        pattern_length[rule_index] = tokens[cursor + 3]
        active[rule_index] = 1
        cursor += 4
        for pattern_index in range(pattern_length[rule_index]):
            patterns[rule_index * 5 + pattern_index] = tokens[cursor]
            cursor += 1
    query_count = 0
    for operation_index in range(operation_count):
        kind = tokens[cursor]
        left = tokens[cursor + 1]
        right = tokens[cursor + 2]
        path_length = tokens[cursor + 3]
        cursor += 4
        for path_index in range(path_length):
            path[path_index] = tokens[cursor]
            cursor += 1
        if kind == 0:
            parents[left * 6 + right] = 1
        if kind == 1:
            parents[left * 6 + right] = 0
        if kind == 2:
            active[left] = 1
        if kind == 3:
            active[left] = 0
        if kind == 4:
            query_count += 1
            for role_index in range(role_count):
                reachable[role_index] = 1 if role_index == left else 0
            for closure_step in range(role_count):
                for role_index in range(role_count):
                    for parent_index in range(role_count):
                        if reachable[role_index] and parents[role_index * 6 + parent_index]:
                            reachable[parent_index] = 1
            allow = 0
            deny = 0
            witness_count = 0
            for rule_index in range(rule_count):
                matches[rule_index] = 0
                if active[rule_index] and reachable[rule_role[rule_index]] and (rule_action[rule_index] == right or rule_action[rule_index] == 3):
                    for cell_index in range(49):
                        dynamic[cell_index] = 0
                    pattern_index = pattern_length[rule_index]
                    while pattern_index >= 0:
                        path_index = path_length
                        while path_index >= 0:
                            cell = pattern_index * 7 + path_index
                            if pattern_index == pattern_length[rule_index]:
                                dynamic[cell] = 1 if path_index == path_length else 0
                            else:
                                symbol = patterns[rule_index * 5 + pattern_index]
                                if symbol == 5:
                                    dynamic[cell] = 1 if dynamic[(pattern_index + 1) * 7 + path_index] or (path_index < path_length and dynamic[cell + 1]) else 0
                                else:
                                    dynamic[cell] = 1 if path_index < path_length and (symbol == 4 or symbol == path[path_index]) and dynamic[(pattern_index + 1) * 7 + path_index + 1] else 0
                            path_index -= 1
                        pattern_index -= 1
                    if dynamic[0]:
                        matches[rule_index] = 1
                        witness_count += 1
                        if rule_effect[rule_index] == 1:
                            allow = 1
                        else:
                            deny = 1
            answers.append(1 if allow and not deny else 0)
            answers.append(witness_count)
            for rule_index in range(rule_count):
                if matches[rule_index]:
                    answers.append(rule_index)
    answers[0] = query_count
    return ' '.join(map(str, answers))
