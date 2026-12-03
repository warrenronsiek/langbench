def solve(line):
    tokens = list(map(int, line.split()))
    answers = []
    interval_count = tokens[0]
    stage_count = tokens[1]
    query_count = tokens[2]
    cursor = 3
    segment_start = [0] * 2048
    segment_end = [0] * 2048
    segment_shift = [0] * 2048
    next_start = [0] * 2048
    next_end = [0] * 2048
    next_shift = [0] * 2048
    pending_start = [0] * 2048
    pending_end = [0] * 2048
    remaining_start = [0] * 2048
    remaining_end = [0] * 2048
    rule_count = [0] * 4
    rule_start = [0] * 24
    rule_end = [0] * 24
    rule_shift = [0] * 24
    query_start = [0] * 5
    query_end = [0] * 5
    range_low = [0] * 16384
    range_high = [0] * 16384
    range_counts = [0] * 2
    merged_low = [0] * 8192
    merged_high = [0] * 8192
    segment_count = 0
    for interval_index in range(interval_count):
        low = tokens[cursor]
        high = tokens[cursor + 1]
        cursor += 2
        if low < high:
            segment_start[segment_count] = low
            segment_end[segment_count] = high
            segment_count += 1
    for stage_index in range(stage_count):
        rule_count[stage_index] = tokens[cursor]
        cursor += 1
        for rule_index in range(rule_count[stage_index]):
            slot = stage_index * 6 + rule_index
            rule_start[slot] = tokens[cursor]
            rule_end[slot] = tokens[cursor + 1]
            rule_shift[slot] = tokens[cursor + 2]
            cursor += 3
    for query_index in range(query_count):
        query_start[query_index] = tokens[cursor]
        query_end[query_index] = tokens[cursor + 1]
        cursor += 2
    for stage_index in range(stage_count):
        next_count = 0
        for segment_index in range(segment_count):
            old_shift = segment_shift[segment_index]
            pending_start[0] = segment_start[segment_index]
            pending_end[0] = segment_end[segment_index]
            pending_count = 1
            for rule_index in range(rule_count[stage_index]):
                slot = stage_index * 6 + rule_index
                remaining_count = 0
                for pending_index in range(pending_count):
                    low = pending_start[pending_index]
                    high = pending_end[pending_index]
                    overlap_low = max(low, rule_start[slot] - old_shift)
                    overlap_high = min(high, rule_end[slot] - old_shift)
                    if overlap_low < overlap_high:
                        next_start[next_count] = overlap_low
                        next_end[next_count] = overlap_high
                        next_shift[next_count] = old_shift + rule_shift[slot]
                        next_count += 1
                        if low < overlap_low:
                            remaining_start[remaining_count] = low
                            remaining_end[remaining_count] = overlap_low
                            remaining_count += 1
                        if overlap_high < high:
                            remaining_start[remaining_count] = overlap_high
                            remaining_end[remaining_count] = high
                            remaining_count += 1
                    else:
                        remaining_start[remaining_count] = low
                        remaining_end[remaining_count] = high
                        remaining_count += 1
                pending_count = remaining_count
                for pending_index in range(pending_count):
                    pending_start[pending_index] = remaining_start[pending_index]
                    pending_end[pending_index] = remaining_end[pending_index]
            for pending_index in range(pending_count):
                next_start[next_count] = pending_start[pending_index]
                next_end[next_count] = pending_end[pending_index]
                next_shift[next_count] = old_shift
                next_count += 1
        segment_count = next_count
        for segment_index in range(segment_count):
            segment_start[segment_index] = next_start[segment_index]
            segment_end[segment_index] = next_end[segment_index]
            segment_shift[segment_index] = next_shift[segment_index]
    for segment_index in range(segment_count):
        low = segment_start[segment_index]
        high = segment_end[segment_index]
        shift = segment_shift[segment_index]
        slot = range_counts[0]
        range_low[slot] = low + shift
        range_high[slot] = high + shift
        range_counts[0] += 1
        for query_index in range(query_count):
            original_low = max(low, query_start[query_index] - shift)
            original_high = min(high, query_end[query_index] - shift)
            if original_low < original_high:
                slot = 8192 + range_counts[1]
                range_low[slot] = original_low
                range_high[slot] = original_high
                range_counts[1] += 1
    for population in range(2):
        base = population * 8192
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
