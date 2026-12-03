export function solve(line) {
    const tokens = line.trim().split(/\s+/).map(Number);
    const answers = [];
    let atom_high = 0;
    let atom_low = 0;
    let base = 0;
    let boundary_count = 0;
    let count = 0;
    let cursor = 0;
    let first_rule_count = 0;
    let high = 0;
    let interval_count = 0;
    let low = 0;
    let matched = 0;
    let merged_count = 0;
    let original_high = 0;
    let original_low = 0;
    let query_count = 0;
    let shift = 0;
    let slot = 0;
    let stage_count = 0;
    let temporary = 0;
    const source_low = new Array(8).fill(0);
    const source_high = new Array(8).fill(0);
    const rule_low = new Array(6).fill(0);
    const rule_high = new Array(6).fill(0);
    const rule_shift = new Array(6).fill(0);
    const target_low = new Array(5).fill(0);
    const target_high = new Array(5).fill(0);
    const boundaries = new Array(14).fill(0);
    const range_low = new Array(2048).fill(0);
    const range_high = new Array(2048).fill(0);
    const range_counts = new Array(2).fill(0);
    const merged_low = new Array(1024).fill(0);
    const merged_high = new Array(1024).fill(0);
    interval_count = tokens[0];
    stage_count = tokens[1];
    query_count = tokens[2];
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
    for (let source_index = 0; source_index < interval_count; source_index++) {
        source_low[source_index] = tokens[cursor];
        source_high[source_index] = tokens[(cursor + 1)];
        cursor += 2;
    }
    first_rule_count = 0;
    for (let stage_index = 0; stage_index < stage_count; stage_index++) {
        count = tokens[cursor];
        cursor += 1;
        if ((stage_index == 0)) {
            first_rule_count = count;
        }
        for (let rule_index = 0; rule_index < count; rule_index++) {
            if ((stage_index == 0)) {
                rule_low[rule_index] = tokens[cursor];
                rule_high[rule_index] = tokens[(cursor + 1)];
                rule_shift[rule_index] = tokens[(cursor + 2)];
            }
            cursor += 3;
        }
    }
    for (let target_index = 0; target_index < query_count; target_index++) {
        target_low[target_index] = tokens[cursor];
        target_high[target_index] = tokens[(cursor + 1)];
        cursor += 2;
    }
    for (let source_index = 0; source_index < interval_count; source_index++) {
        low = source_low[source_index];
        high = source_high[source_index];
        boundary_count = 2;
        boundaries[0] = low;
        boundaries[1] = high;
        for (let rule_index = 0; rule_index < first_rule_count; rule_index++) {
            if (((low < rule_low[rule_index]) && (rule_low[rule_index] < high))) {
                boundaries[boundary_count] = rule_low[rule_index];
                boundary_count += 1;
            }
            if (((low < rule_high[rule_index]) && (rule_high[rule_index] < high))) {
                boundaries[boundary_count] = rule_high[rule_index];
                boundary_count += 1;
            }
        }
        for (let sort_step = 0; sort_step < boundary_count; sort_step++) {
            for (let boundary_index = 0; boundary_index < (boundary_count - 1); boundary_index++) {
                if ((boundaries[boundary_index] > boundaries[(boundary_index + 1)])) {
                    temporary = boundaries[boundary_index];
                    boundaries[boundary_index] = boundaries[(boundary_index + 1)];
                    boundaries[(boundary_index + 1)] = temporary;
                }
            }
        }
        for (let boundary_index = 0; boundary_index < (boundary_count - 1); boundary_index++) {
            atom_low = boundaries[boundary_index];
            atom_high = boundaries[(boundary_index + 1)];
            if ((atom_low < atom_high)) {
                shift = 0;
                matched = 0;
                for (let rule_index = 0; rule_index < first_rule_count; rule_index++) {
                    if ((!(matched != 0) && (rule_low[rule_index] <= atom_low) && (atom_low < rule_high[rule_index]))) {
                        shift = rule_shift[rule_index];
                        matched = 1;
                    }
                }
                slot = range_counts[0];
                range_low[slot] = (atom_low + shift);
                range_high[slot] = (atom_high + shift);
                range_counts[0] += 1;
                for (let target_index = 0; target_index < query_count; target_index++) {
                    original_low = Math.max(atom_low, (target_low[target_index] - shift));
                    original_high = Math.min(atom_high, (target_high[target_index] - shift));
                    if ((original_low < original_high)) {
                        slot = (1024 + range_counts[1]);
                        range_low[slot] = original_low;
                        range_high[slot] = original_high;
                        range_counts[1] += 1;
                    }
                }
            }
        }
    }
    for (let population = 0; population < 2; population++) {
        base = (population * 1024);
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
