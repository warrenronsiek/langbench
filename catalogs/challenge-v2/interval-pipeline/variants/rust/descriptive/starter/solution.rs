pub fn solve(line: &str) -> String {
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut answers: Vec<i64> = Vec::new();
    let mut atom_high: i64 = 0;
    let mut atom_low: i64 = 0;
    let mut base: i64 = 0;
    let mut boundary_count: i64 = 0;
    let mut count: i64 = 0;
    let mut cursor: i64 = 0;
    let mut first_rule_count: i64 = 0;
    let mut high: i64 = 0;
    let mut interval_count: i64 = 0;
    let mut low: i64 = 0;
    let mut matched: i64 = 0;
    let mut merged_count: i64 = 0;
    let mut original_high: i64 = 0;
    let mut original_low: i64 = 0;
    let mut query_count: i64 = 0;
    let mut shift: i64 = 0;
    let mut slot: i64 = 0;
    let mut stage_count: i64 = 0;
    let mut temporary: i64 = 0;
    let mut source_low = [0i64; 8];
    let mut source_high = [0i64; 8];
    let mut rule_low = [0i64; 6];
    let mut rule_high = [0i64; 6];
    let mut rule_shift = [0i64; 6];
    let mut target_low = [0i64; 5];
    let mut target_high = [0i64; 5];
    let mut boundaries = [0i64; 14];
    let mut range_low = [0i64; 2048];
    let mut range_high = [0i64; 2048];
    let mut range_counts = [0i64; 2];
    let mut merged_low = [0i64; 1024];
    let mut merged_high = [0i64; 1024];
    interval_count = tokens[(0) as usize];
    stage_count = tokens[(1) as usize];
    query_count = tokens[(2) as usize];
    cursor = 3;
    source_low.fill(0);
    source_high.fill(0);
    rule_low.fill(0);
    rule_high.fill(0);
    rule_shift.fill(0);
    target_low.fill(0);
    target_high.fill(0);
    boundaries.fill(0);
    range_low.fill(0);
    range_high.fill(0);
    range_counts.fill(0);
    merged_low.fill(0);
    merged_high.fill(0);
    for source_index in (0)..(interval_count) {
        source_low[(source_index) as usize] = tokens[(cursor) as usize];
        source_high[(source_index) as usize] = tokens[((cursor + 1)) as usize];
        cursor += 2;
    }
    first_rule_count = 0;
    for stage_index in (0)..(stage_count) {
        count = tokens[(cursor) as usize];
        cursor += 1;
        if (stage_index == 0) {
            first_rule_count = count;
        }
        for rule_index in (0)..(count) {
            if (stage_index == 0) {
                rule_low[(rule_index) as usize] = tokens[(cursor) as usize];
                rule_high[(rule_index) as usize] = tokens[((cursor + 1)) as usize];
                rule_shift[(rule_index) as usize] = tokens[((cursor + 2)) as usize];
            }
            cursor += 3;
        }
    }
    for target_index in (0)..(query_count) {
        target_low[(target_index) as usize] = tokens[(cursor) as usize];
        target_high[(target_index) as usize] = tokens[((cursor + 1)) as usize];
        cursor += 2;
    }
    for source_index in (0)..(interval_count) {
        low = source_low[(source_index) as usize];
        high = source_high[(source_index) as usize];
        boundary_count = 2;
        boundaries[(0) as usize] = low;
        boundaries[(1) as usize] = high;
        for rule_index in (0)..(first_rule_count) {
            if ((low < rule_low[(rule_index) as usize]) && (rule_low[(rule_index) as usize] < high)) {
                boundaries[(boundary_count) as usize] = rule_low[(rule_index) as usize];
                boundary_count += 1;
            }
            if ((low < rule_high[(rule_index) as usize]) && (rule_high[(rule_index) as usize] < high)) {
                boundaries[(boundary_count) as usize] = rule_high[(rule_index) as usize];
                boundary_count += 1;
            }
        }
        for sort_step in (0)..(boundary_count) {
            for boundary_index in (0)..((boundary_count - 1)) {
                if (boundaries[(boundary_index) as usize] > boundaries[((boundary_index + 1)) as usize]) {
                    temporary = boundaries[(boundary_index) as usize];
                    boundaries[(boundary_index) as usize] = boundaries[((boundary_index + 1)) as usize];
                    boundaries[((boundary_index + 1)) as usize] = temporary;
                }
            }
        }
        for boundary_index in (0)..((boundary_count - 1)) {
            atom_low = boundaries[(boundary_index) as usize];
            atom_high = boundaries[((boundary_index + 1)) as usize];
            if (atom_low < atom_high) {
                shift = 0;
                matched = 0;
                for rule_index in (0)..(first_rule_count) {
                    if (!(matched != 0) && (rule_low[(rule_index) as usize] <= atom_low) && (atom_low < rule_high[(rule_index) as usize])) {
                        shift = rule_shift[(rule_index) as usize];
                        matched = 1;
                    }
                }
                slot = range_counts[(0) as usize];
                range_low[(slot) as usize] = (atom_low + shift);
                range_high[(slot) as usize] = (atom_high + shift);
                range_counts[(0) as usize] += 1;
                for target_index in (0)..(query_count) {
                    original_low = (atom_low).max((target_low[(target_index) as usize] - shift));
                    original_high = (atom_high).min((target_high[(target_index) as usize] - shift));
                    if (original_low < original_high) {
                        slot = (1024 + range_counts[(1) as usize]);
                        range_low[(slot) as usize] = original_low;
                        range_high[(slot) as usize] = original_high;
                        range_counts[(1) as usize] += 1;
                    }
                }
            }
        }
    }
    for population in (0)..(2) {
        base = (population * 1024);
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
