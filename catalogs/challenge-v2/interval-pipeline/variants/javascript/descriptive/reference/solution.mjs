export function solve(line) {
    const tokens = line.trim().split(/\s+/).map(Number);
    const answers = [];
    let base = 0;
    let count = 0;
    let cursor = 0;
    let high = 0;
    let interval_count = 0;
    let low = 0;
    let merged_count = 0;
    let next_count = 0;
    let old_shift = 0;
    let original_high = 0;
    let original_low = 0;
    let overlap_high = 0;
    let overlap_low = 0;
    let pending_count = 0;
    let query_count = 0;
    let remaining_count = 0;
    let segment_count = 0;
    let shift = 0;
    let slot = 0;
    let stage_count = 0;
    let temporary = 0;
    const segment_start = new Array(2048).fill(0);
    const segment_end = new Array(2048).fill(0);
    const segment_shift = new Array(2048).fill(0);
    const next_start = new Array(2048).fill(0);
    const next_end = new Array(2048).fill(0);
    const next_shift = new Array(2048).fill(0);
    const pending_start = new Array(2048).fill(0);
    const pending_end = new Array(2048).fill(0);
    const remaining_start = new Array(2048).fill(0);
    const remaining_end = new Array(2048).fill(0);
    const rule_count = new Array(4).fill(0);
    const rule_start = new Array(24).fill(0);
    const rule_end = new Array(24).fill(0);
    const rule_shift = new Array(24).fill(0);
    const query_start = new Array(5).fill(0);
    const query_end = new Array(5).fill(0);
    const range_low = new Array(16384).fill(0);
    const range_high = new Array(16384).fill(0);
    const range_counts = new Array(2).fill(0);
    const merged_low = new Array(8192).fill(0);
    const merged_high = new Array(8192).fill(0);
    interval_count = tokens[0];
    stage_count = tokens[1];
    query_count = tokens[2];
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
    for (let interval_index = 0; interval_index < interval_count; interval_index++) {
        low = tokens[cursor];
        high = tokens[(cursor + 1)];
        cursor += 2;
        if ((low < high)) {
            segment_start[segment_count] = low;
            segment_end[segment_count] = high;
            segment_count += 1;
        }
    }
    for (let stage_index = 0; stage_index < stage_count; stage_index++) {
        rule_count[stage_index] = tokens[cursor];
        cursor += 1;
        for (let rule_index = 0; rule_index < rule_count[stage_index]; rule_index++) {
            slot = ((stage_index * 6) + rule_index);
            rule_start[slot] = tokens[cursor];
            rule_end[slot] = tokens[(cursor + 1)];
            rule_shift[slot] = tokens[(cursor + 2)];
            cursor += 3;
        }
    }
    for (let query_index = 0; query_index < query_count; query_index++) {
        query_start[query_index] = tokens[cursor];
        query_end[query_index] = tokens[(cursor + 1)];
        cursor += 2;
    }
    for (let stage_index = 0; stage_index < stage_count; stage_index++) {
        next_count = 0;
        for (let segment_index = 0; segment_index < segment_count; segment_index++) {
            old_shift = segment_shift[segment_index];
            pending_start[0] = segment_start[segment_index];
            pending_end[0] = segment_end[segment_index];
            pending_count = 1;
            for (let rule_index = 0; rule_index < rule_count[stage_index]; rule_index++) {
                slot = ((stage_index * 6) + rule_index);
                remaining_count = 0;
                for (let pending_index = 0; pending_index < pending_count; pending_index++) {
                    low = pending_start[pending_index];
                    high = pending_end[pending_index];
                    overlap_low = Math.max(low, (rule_start[slot] - old_shift));
                    overlap_high = Math.min(high, (rule_end[slot] - old_shift));
                    if ((overlap_low < overlap_high)) {
                        next_start[next_count] = overlap_low;
                        next_end[next_count] = overlap_high;
                        next_shift[next_count] = (old_shift + rule_shift[slot]);
                        next_count += 1;
                        if ((low < overlap_low)) {
                            remaining_start[remaining_count] = low;
                            remaining_end[remaining_count] = overlap_low;
                            remaining_count += 1;
                        }
                        if ((overlap_high < high)) {
                            remaining_start[remaining_count] = overlap_high;
                            remaining_end[remaining_count] = high;
                            remaining_count += 1;
                        }
                    }
                    else {
                        remaining_start[remaining_count] = low;
                        remaining_end[remaining_count] = high;
                        remaining_count += 1;
                    }
                }
                pending_count = remaining_count;
                for (let pending_index = 0; pending_index < pending_count; pending_index++) {
                    pending_start[pending_index] = remaining_start[pending_index];
                    pending_end[pending_index] = remaining_end[pending_index];
                }
            }
            for (let pending_index = 0; pending_index < pending_count; pending_index++) {
                next_start[next_count] = pending_start[pending_index];
                next_end[next_count] = pending_end[pending_index];
                next_shift[next_count] = old_shift;
                next_count += 1;
            }
        }
        segment_count = next_count;
        for (let segment_index = 0; segment_index < segment_count; segment_index++) {
            segment_start[segment_index] = next_start[segment_index];
            segment_end[segment_index] = next_end[segment_index];
            segment_shift[segment_index] = next_shift[segment_index];
        }
    }
    for (let segment_index = 0; segment_index < segment_count; segment_index++) {
        low = segment_start[segment_index];
        high = segment_end[segment_index];
        shift = segment_shift[segment_index];
        slot = range_counts[0];
        range_low[slot] = (low + shift);
        range_high[slot] = (high + shift);
        range_counts[0] += 1;
        for (let query_index = 0; query_index < query_count; query_index++) {
            original_low = Math.max(low, (query_start[query_index] - shift));
            original_high = Math.min(high, (query_end[query_index] - shift));
            if ((original_low < original_high)) {
                slot = (8192 + range_counts[1]);
                range_low[slot] = original_low;
                range_high[slot] = original_high;
                range_counts[1] += 1;
            }
        }
    }
    for (let population = 0; population < 2; population++) {
        base = (population * 8192);
        count = range_counts[population];
        for (let sort_step = 0; sort_step < count; sort_step++) {
            for (let range_index = 0; range_index < (count - 1); range_index++) {
                slot = (base + range_index);
                if (((range_low[slot] > range_low[(slot + 1)]) || ((range_low[slot] == range_low[(slot + 1)]) && (range_high[slot] > range_high[(slot + 1)])))) {
                    temporary = range_low[slot];
                    range_low[slot] = range_low[(slot + 1)];
                    range_low[(slot + 1)] = temporary;
                    temporary = range_high[slot];
                    range_high[slot] = range_high[(slot + 1)];
                    range_high[(slot + 1)] = temporary;
                }
            }
        }
        merged_count = 0;
        if ((count > 0)) {
            low = range_low[base];
            high = range_high[base];
            for (let range_index = 1; range_index < count; range_index++) {
                slot = (base + range_index);
                if ((range_low[slot] <= high)) {
                    high = Math.max(high, range_high[slot]);
                }
                else {
                    merged_low[merged_count] = low;
                    merged_high[merged_count] = high;
                    merged_count += 1;
                    low = range_low[slot];
                    high = range_high[slot];
                }
            }
            merged_low[merged_count] = low;
            merged_high[merged_count] = high;
            merged_count += 1;
        }
        answers.push(merged_count);
        for (let range_index = 0; range_index < merged_count; range_index++) {
            answers.push(merged_low[range_index]);
            answers.push(merged_high[range_index]);
        }
    }
    return answers.join(' ');
}
