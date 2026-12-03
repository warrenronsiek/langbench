pub fn solve(line: &str) -> String {
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut answers: Vec<i64> = Vec::new();
    let mut base: i64 = 0;
    let mut count: i64 = 0;
    let mut cursor: i64 = 0;
    let mut high: i64 = 0;
    let mut interval_count: i64 = 0;
    let mut low: i64 = 0;
    let mut merged_count: i64 = 0;
    let mut next_count: i64 = 0;
    let mut old_shift: i64 = 0;
    let mut original_high: i64 = 0;
    let mut original_low: i64 = 0;
    let mut overlap_high: i64 = 0;
    let mut overlap_low: i64 = 0;
    let mut pending_count: i64 = 0;
    let mut query_count: i64 = 0;
    let mut remaining_count: i64 = 0;
    let mut segment_count: i64 = 0;
    let mut shift: i64 = 0;
    let mut slot: i64 = 0;
    let mut stage_count: i64 = 0;
    let mut temporary: i64 = 0;
    let mut segment_start = [0i64; 2048];
    let mut segment_end = [0i64; 2048];
    let mut segment_shift = [0i64; 2048];
    let mut next_start = [0i64; 2048];
    let mut next_end = [0i64; 2048];
    let mut next_shift = [0i64; 2048];
    let mut pending_start = [0i64; 2048];
    let mut pending_end = [0i64; 2048];
    let mut remaining_start = [0i64; 2048];
    let mut remaining_end = [0i64; 2048];
    let mut rule_count = [0i64; 4];
    let mut rule_start = [0i64; 24];
    let mut rule_end = [0i64; 24];
    let mut rule_shift = [0i64; 24];
    let mut query_start = [0i64; 5];
    let mut query_end = [0i64; 5];
    let mut range_low = [0i64; 16384];
    let mut range_high = [0i64; 16384];
    let mut range_counts = [0i64; 2];
    let mut merged_low = [0i64; 8192];
    let mut merged_high = [0i64; 8192];
    interval_count = tokens[(0) as usize];
    stage_count = tokens[(1) as usize];
    query_count = tokens[(2) as usize];
    cursor = 3;
    segment_start.fill(0);
    segment_end.fill(0);
    segment_shift.fill(0);
    next_start.fill(0);
    next_end.fill(0);
    next_shift.fill(0);
    pending_start.fill(0);
    pending_end.fill(0);
    remaining_start.fill(0);
    remaining_end.fill(0);
    rule_count.fill(0);
    rule_start.fill(0);
    rule_end.fill(0);
    rule_shift.fill(0);
    query_start.fill(0);
    query_end.fill(0);
    range_low.fill(0);
    range_high.fill(0);
    range_counts.fill(0);
    merged_low.fill(0);
    merged_high.fill(0);
    segment_count = 0;
    for interval_index in (0)..(interval_count) {
        low = tokens[(cursor) as usize];
        high = tokens[((cursor + 1)) as usize];
        cursor += 2;
        if (low < high) {
            segment_start[(segment_count) as usize] = low;
            segment_end[(segment_count) as usize] = high;
            segment_count += 1;
        }
    }
    for stage_index in (0)..(stage_count) {
        rule_count[(stage_index) as usize] = tokens[(cursor) as usize];
        cursor += 1;
        for rule_index in (0)..(rule_count[(stage_index) as usize]) {
            slot = ((stage_index * 6) + rule_index);
            rule_start[(slot) as usize] = tokens[(cursor) as usize];
            rule_end[(slot) as usize] = tokens[((cursor + 1)) as usize];
            rule_shift[(slot) as usize] = tokens[((cursor + 2)) as usize];
            cursor += 3;
        }
    }
    for query_index in (0)..(query_count) {
        query_start[(query_index) as usize] = tokens[(cursor) as usize];
        query_end[(query_index) as usize] = tokens[((cursor + 1)) as usize];
        cursor += 2;
    }
    for stage_index in (0)..(stage_count) {
        next_count = 0;
        for segment_index in (0)..(segment_count) {
            old_shift = segment_shift[(segment_index) as usize];
            pending_start[(0) as usize] = segment_start[(segment_index) as usize];
            pending_end[(0) as usize] = segment_end[(segment_index) as usize];
            pending_count = 1;
            for rule_index in (0)..(rule_count[(stage_index) as usize]) {
                slot = ((stage_index * 6) + rule_index);
                remaining_count = 0;
                for pending_index in (0)..(pending_count) {
                    low = pending_start[(pending_index) as usize];
                    high = pending_end[(pending_index) as usize];
                    overlap_low = (low).max((rule_start[(slot) as usize] - old_shift));
                    overlap_high = (high).min((rule_end[(slot) as usize] - old_shift));
                    if (overlap_low < overlap_high) {
                        next_start[(next_count) as usize] = overlap_low;
                        next_end[(next_count) as usize] = overlap_high;
                        next_shift[(next_count) as usize] = (old_shift + rule_shift[(slot) as usize]);
                        next_count += 1;
                        if (low < overlap_low) {
                            remaining_start[(remaining_count) as usize] = low;
                            remaining_end[(remaining_count) as usize] = overlap_low;
                            remaining_count += 1;
                        }
                        if (overlap_high < high) {
                            remaining_start[(remaining_count) as usize] = overlap_high;
                            remaining_end[(remaining_count) as usize] = high;
                            remaining_count += 1;
                        }
                    }
                    else {
                        remaining_start[(remaining_count) as usize] = low;
                        remaining_end[(remaining_count) as usize] = high;
                        remaining_count += 1;
                    }
                }
                pending_count = remaining_count;
                for pending_index in (0)..(pending_count) {
                    pending_start[(pending_index) as usize] = remaining_start[(pending_index) as usize];
                    pending_end[(pending_index) as usize] = remaining_end[(pending_index) as usize];
                }
            }
            for pending_index in (0)..(pending_count) {
                next_start[(next_count) as usize] = pending_start[(pending_index) as usize];
                next_end[(next_count) as usize] = pending_end[(pending_index) as usize];
                next_shift[(next_count) as usize] = old_shift;
                next_count += 1;
            }
        }
        segment_count = next_count;
        for segment_index in (0)..(segment_count) {
            segment_start[(segment_index) as usize] = next_start[(segment_index) as usize];
            segment_end[(segment_index) as usize] = next_end[(segment_index) as usize];
            segment_shift[(segment_index) as usize] = next_shift[(segment_index) as usize];
        }
    }
    for segment_index in (0)..(segment_count) {
        low = segment_start[(segment_index) as usize];
        high = segment_end[(segment_index) as usize];
        shift = segment_shift[(segment_index) as usize];
        slot = range_counts[(0) as usize];
        range_low[(slot) as usize] = (low + shift);
        range_high[(slot) as usize] = (high + shift);
        range_counts[(0) as usize] += 1;
        for query_index in (0)..(query_count) {
            original_low = (low).max((query_start[(query_index) as usize] - shift));
            original_high = (high).min((query_end[(query_index) as usize] - shift));
            if (original_low < original_high) {
                slot = (8192 + range_counts[(1) as usize]);
                range_low[(slot) as usize] = original_low;
                range_high[(slot) as usize] = original_high;
                range_counts[(1) as usize] += 1;
            }
        }
    }
    for population in (0)..(2) {
        base = (population * 8192);
        count = range_counts[(population) as usize];
        for sort_step in (0)..(count) {
            for range_index in (0)..((count - 1)) {
                slot = (base + range_index);
                if ((range_low[(slot) as usize] > range_low[((slot + 1)) as usize]) || ((range_low[(slot) as usize] == range_low[((slot + 1)) as usize]) && (range_high[(slot) as usize] > range_high[((slot + 1)) as usize]))) {
                    temporary = range_low[(slot) as usize];
                    range_low[(slot) as usize] = range_low[((slot + 1)) as usize];
                    range_low[((slot + 1)) as usize] = temporary;
                    temporary = range_high[(slot) as usize];
                    range_high[(slot) as usize] = range_high[((slot + 1)) as usize];
                    range_high[((slot + 1)) as usize] = temporary;
                }
            }
        }
        merged_count = 0;
        if (count > 0) {
            low = range_low[(base) as usize];
            high = range_high[(base) as usize];
            for range_index in (1)..(count) {
                slot = (base + range_index);
                if (range_low[(slot) as usize] <= high) {
                    high = (high).max(range_high[(slot) as usize]);
                }
                else {
                    merged_low[(merged_count) as usize] = low;
                    merged_high[(merged_count) as usize] = high;
                    merged_count += 1;
                    low = range_low[(slot) as usize];
                    high = range_high[(slot) as usize];
                }
            }
            merged_low[(merged_count) as usize] = low;
            merged_high[(merged_count) as usize] = high;
            merged_count += 1;
        }
        answers.push(merged_count);
        for range_index in (0)..(merged_count) {
            answers.push(merged_low[(range_index) as usize]);
            answers.push(merged_high[(range_index) as usize]);
        }
    }
    answers.iter().map(|value| value.to_string()).collect::<Vec<_>>().join(" ")
}
