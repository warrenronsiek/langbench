def solve(line):
    tokens = list(map(int, line.split()))
    answers = []
    interval_count = tokens[0]
    stage_count = tokens[1]
    query_count = tokens[2]
    cursor = 3
    source_low = [0] * 8
    source_high = [0] * 8
    rule_low = [0] * 6
    rule_high = [0] * 6
    rule_shift = [0] * 6
    target_low = [0] * 5
    target_high = [0] * 5
    boundaries = [0] * 14
    range_low = [0] * 2048
    range_high = [0] * 2048
    range_counts = [0] * 2
    merged_low = [0] * 1024
    merged_high = [0] * 1024
    for source_index in range(interval_count):
        source_low[source_index] = tokens[cursor]
        source_high[source_index] = tokens[cursor + 1]
        cursor += 2
    first_rule_count = 0
    for stage_index in range(stage_count):
        count = tokens[cursor]
        cursor += 1
        if stage_index == 0:
            first_rule_count = count
        for rule_index in range(count):
            if stage_index == 0:
                rule_low[rule_index] = tokens[cursor]
                rule_high[rule_index] = tokens[cursor + 1]
                rule_shift[rule_index] = tokens[cursor + 2]
            cursor += 3
    for target_index in range(query_count):
        target_low[target_index] = tokens[cursor]
        target_high[target_index] = tokens[cursor + 1]
        cursor += 2
    for source_index in range(interval_count):
        low = source_low[source_index]
        high = source_high[source_index]
        boundary_count = 2
        boundaries[0] = low
        boundaries[1] = high
        for rule_index in range(first_rule_count):
            if low < rule_low[rule_index] and rule_low[rule_index] < high:
                boundaries[boundary_count] = rule_low[rule_index]
                boundary_count += 1
            if low < rule_high[rule_index] and rule_high[rule_index] < high:
                boundaries[boundary_count] = rule_high[rule_index]
                boundary_count += 1
        for sort_step in range(boundary_count):
            for boundary_index in range(boundary_count - 1):
                if boundaries[boundary_index] > boundaries[boundary_index + 1]:
                    temporary = boundaries[boundary_index]
                    boundaries[boundary_index] = boundaries[boundary_index + 1]
                    boundaries[boundary_index + 1] = temporary
        for boundary_index in range(boundary_count - 1):
            atom_low = boundaries[boundary_index]
            atom_high = boundaries[boundary_index + 1]
            if atom_low < atom_high:
                shift = 0
                matched = 0
                for rule_index in range(first_rule_count):
                    if not matched and rule_low[rule_index] <= atom_low and atom_low < rule_high[rule_index]:
                        shift = rule_shift[rule_index]
                        matched = 1
                slot = range_counts[0]
                range_low[slot] = atom_low + shift
                range_high[slot] = atom_high + shift
                range_counts[0] += 1
                for target_index in range(query_count):
                    original_low = max(atom_low, target_low[target_index] - shift)
                    original_high = min(atom_high, target_high[target_index] - shift)
                    if original_low < original_high:
                        slot = 1024 + range_counts[1]
                        range_low[slot] = original_low
                        range_high[slot] = original_high
                        range_counts[1] += 1
    for population in range(2):
        base = population * 1024
        count = range_counts[population]
        for sort_step in range(count):
            for range_index in range(count - 1):
                slot = base + range_index
                if range_low[slot] > range_low[slot + 1] or (range_low[slot] == range_low[slot + 1] and range_high[slot] > range_high[slot + 1]):
                    temporary = range_low[slot]
                    range_low[slot] = range_low[slot + 1]
                    range_low[slot + 1] = temporary
                    temporary = range_high[slot]
                    range_high[slot] = range_high[slot + 1]
                    range_high[slot + 1] = temporary
        merged_count = 0
        if count > 0:
            low = range_low[base]
            high = range_high[base]
            for range_index in range(1, count):
                slot = base + range_index
                if range_low[slot] <= high:
                    high = max(high, range_high[slot])
                else:
                    merged_low[merged_count] = low
                    merged_high[merged_count] = high
                    merged_count += 1
                    low = range_low[slot]
                    high = range_high[slot]
            merged_low[merged_count] = low
            merged_high[merged_count] = high
            merged_count += 1
        answers.append(merged_count)
        for range_index in range(merged_count):
            answers.append(merged_low[range_index])
            answers.append(merged_high[range_index])
    return ' '.join(map(str, answers))
