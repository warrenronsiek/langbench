#include <stdio.h>
#include <stdlib.h>
#include <string.h>
char *solve(char *line) {
    long long tokens[20000], answers[10000];
    long long token_count = 0, answer_count = 0;
    char *part = strtok(line, " \t\r\n");
    while (part) { tokens[token_count++] = atoll(part); part = strtok(NULL, " \t\r\n"); }
    static char output[65536];
    output[0] = 0;
    long long base = 0;
    long long count = 0;
    long long cursor = 0;
    long long high = 0;
    long long interval_count = 0;
    long long low = 0;
    long long merged_count = 0;
    long long next_count = 0;
    long long old_shift = 0;
    long long original_high = 0;
    long long original_low = 0;
    long long overlap_high = 0;
    long long overlap_low = 0;
    long long pending_count = 0;
    long long query_count = 0;
    long long remaining_count = 0;
    long long segment_count = 0;
    long long shift = 0;
    long long slot = 0;
    long long stage_count = 0;
    long long temporary = 0;
    long long segment_start[2048] = {0};
    long long segment_end[2048] = {0};
    long long segment_shift[2048] = {0};
    long long next_start[2048] = {0};
    long long next_end[2048] = {0};
    long long next_shift[2048] = {0};
    long long pending_start[2048] = {0};
    long long pending_end[2048] = {0};
    long long remaining_start[2048] = {0};
    long long remaining_end[2048] = {0};
    long long rule_count[4] = {0};
    long long rule_start[24] = {0};
    long long rule_end[24] = {0};
    long long rule_shift[24] = {0};
    long long query_start[5] = {0};
    long long query_end[5] = {0};
    long long range_low[16384] = {0};
    long long range_high[16384] = {0};
    long long range_counts[2] = {0};
    long long merged_low[8192] = {0};
    long long merged_high[8192] = {0};
    interval_count = tokens[0];
    stage_count = tokens[1];
    query_count = tokens[2];
    cursor = 3;
    memset(segment_start, 0, sizeof(segment_start));
    memset(segment_end, 0, sizeof(segment_end));
    memset(segment_shift, 0, sizeof(segment_shift));
    memset(next_start, 0, sizeof(next_start));
    memset(next_end, 0, sizeof(next_end));
    memset(next_shift, 0, sizeof(next_shift));
    memset(pending_start, 0, sizeof(pending_start));
    memset(pending_end, 0, sizeof(pending_end));
    memset(remaining_start, 0, sizeof(remaining_start));
    memset(remaining_end, 0, sizeof(remaining_end));
    memset(rule_count, 0, sizeof(rule_count));
    memset(rule_start, 0, sizeof(rule_start));
    memset(rule_end, 0, sizeof(rule_end));
    memset(rule_shift, 0, sizeof(rule_shift));
    memset(query_start, 0, sizeof(query_start));
    memset(query_end, 0, sizeof(query_end));
    memset(range_low, 0, sizeof(range_low));
    memset(range_high, 0, sizeof(range_high));
    memset(range_counts, 0, sizeof(range_counts));
    memset(merged_low, 0, sizeof(merged_low));
    memset(merged_high, 0, sizeof(merged_high));
    segment_count = 0;
    for (long long interval_index = 0; interval_index < interval_count; interval_index++) {
        low = tokens[cursor];
        high = tokens[(cursor + 1)];
        cursor += 2;
        if ((low < high)) {
            segment_start[segment_count] = low;
            segment_end[segment_count] = high;
            segment_count += 1;
        }
    }
    for (long long stage_index = 0; stage_index < stage_count; stage_index++) {
        rule_count[stage_index] = tokens[cursor];
        cursor += 1;
        for (long long rule_index = 0; rule_index < rule_count[stage_index]; rule_index++) {
            slot = ((stage_index * 6) + rule_index);
            rule_start[slot] = tokens[cursor];
            rule_end[slot] = tokens[(cursor + 1)];
            rule_shift[slot] = tokens[(cursor + 2)];
            cursor += 3;
        }
    }
    for (long long query_index = 0; query_index < query_count; query_index++) {
        query_start[query_index] = tokens[cursor];
        query_end[query_index] = tokens[(cursor + 1)];
        cursor += 2;
    }
    for (long long stage_index = 0; stage_index < stage_count; stage_index++) {
        next_count = 0;
        for (long long segment_index = 0; segment_index < segment_count; segment_index++) {
            old_shift = segment_shift[segment_index];
            pending_start[0] = segment_start[segment_index];
            pending_end[0] = segment_end[segment_index];
            pending_count = 1;
            for (long long rule_index = 0; rule_index < rule_count[stage_index]; rule_index++) {
                slot = ((stage_index * 6) + rule_index);
                remaining_count = 0;
                for (long long pending_index = 0; pending_index < pending_count; pending_index++) {
                    low = pending_start[pending_index];
                    high = pending_end[pending_index];
                    overlap_low = (low > (rule_start[slot] - old_shift) ? low : (rule_start[slot] - old_shift));
                    overlap_high = (high < (rule_end[slot] - old_shift) ? high : (rule_end[slot] - old_shift));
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
                for (long long pending_index = 0; pending_index < pending_count; pending_index++) {
                    pending_start[pending_index] = remaining_start[pending_index];
                    pending_end[pending_index] = remaining_end[pending_index];
                }
            }
            for (long long pending_index = 0; pending_index < pending_count; pending_index++) {
                next_start[next_count] = pending_start[pending_index];
                next_end[next_count] = pending_end[pending_index];
                next_shift[next_count] = old_shift;
                next_count += 1;
            }
        }
        segment_count = next_count;
        for (long long segment_index = 0; segment_index < segment_count; segment_index++) {
            segment_start[segment_index] = next_start[segment_index];
            segment_end[segment_index] = next_end[segment_index];
            segment_shift[segment_index] = next_shift[segment_index];
        }
    }
    for (long long segment_index = 0; segment_index < segment_count; segment_index++) {
        low = segment_start[segment_index];
        high = segment_end[segment_index];
        shift = segment_shift[segment_index];
        slot = range_counts[0];
        range_low[slot] = (low + shift);
        range_high[slot] = (high + shift);
        range_counts[0] += 1;
        for (long long query_index = 0; query_index < query_count; query_index++) {
            original_low = (low > (query_start[query_index] - shift) ? low : (query_start[query_index] - shift));
            original_high = (high < (query_end[query_index] - shift) ? high : (query_end[query_index] - shift));
            if ((original_low < original_high)) {
                slot = (8192 + range_counts[1]);
                range_low[slot] = original_low;
                range_high[slot] = original_high;
                range_counts[1] += 1;
            }
        }
    }
    for (long long population = 0; population < 2; population++) {
        base = (population * 8192);
        count = range_counts[population];
        for (long long sort_step = 0; sort_step < count; sort_step++) {
            for (long long range_index = 0; range_index < (count - 1); range_index++) {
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
            for (long long range_index = 1; range_index < count; range_index++) {
                slot = (base + range_index);
                if ((range_low[slot] <= high)) {
                    high = (high > range_high[slot] ? high : range_high[slot]);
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
        answers[answer_count++] = merged_count;
        for (long long range_index = 0; range_index < merged_count; range_index++) {
            answers[answer_count++] = merged_low[range_index];
            answers[answer_count++] = merged_high[range_index];
        }
    }
    size_t used = 0;
    for (long long index = 0; index < answer_count; index++) used += snprintf(output + used, sizeof(output) - used, "%s%lld", index ? " " : "", answers[index]);
    return output;
}
