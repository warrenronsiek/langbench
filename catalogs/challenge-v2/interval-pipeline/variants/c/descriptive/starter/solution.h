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
    long long atom_high = 0;
    long long atom_low = 0;
    long long base = 0;
    long long boundary_count = 0;
    long long count = 0;
    long long cursor = 0;
    long long first_rule_count = 0;
    long long high = 0;
    long long interval_count = 0;
    long long low = 0;
    long long matched = 0;
    long long merged_count = 0;
    long long original_high = 0;
    long long original_low = 0;
    long long query_count = 0;
    long long shift = 0;
    long long slot = 0;
    long long stage_count = 0;
    long long temporary = 0;
    long long source_low[8] = {0};
    long long source_high[8] = {0};
    long long rule_low[6] = {0};
    long long rule_high[6] = {0};
    long long rule_shift[6] = {0};
    long long target_low[5] = {0};
    long long target_high[5] = {0};
    long long boundaries[14] = {0};
    long long range_low[2048] = {0};
    long long range_high[2048] = {0};
    long long range_counts[2] = {0};
    long long merged_low[1024] = {0};
    long long merged_high[1024] = {0};
    interval_count = tokens[0];
    stage_count = tokens[1];
    query_count = tokens[2];
    cursor = 3;
    memset(source_low, 0, sizeof(source_low));
    memset(source_high, 0, sizeof(source_high));
    memset(rule_low, 0, sizeof(rule_low));
    memset(rule_high, 0, sizeof(rule_high));
    memset(rule_shift, 0, sizeof(rule_shift));
    memset(target_low, 0, sizeof(target_low));
    memset(target_high, 0, sizeof(target_high));
    memset(boundaries, 0, sizeof(boundaries));
    memset(range_low, 0, sizeof(range_low));
    memset(range_high, 0, sizeof(range_high));
    memset(range_counts, 0, sizeof(range_counts));
    memset(merged_low, 0, sizeof(merged_low));
    memset(merged_high, 0, sizeof(merged_high));
    for (long long source_index = 0; source_index < interval_count; source_index++) {
        source_low[source_index] = tokens[cursor];
        source_high[source_index] = tokens[(cursor + 1)];
        cursor += 2;
    }
    first_rule_count = 0;
    for (long long stage_index = 0; stage_index < stage_count; stage_index++) {
        count = tokens[cursor];
        cursor += 1;
        if ((stage_index == 0)) {
            first_rule_count = count;
        }
        for (long long rule_index = 0; rule_index < count; rule_index++) {
            if ((stage_index == 0)) {
                rule_low[rule_index] = tokens[cursor];
                rule_high[rule_index] = tokens[(cursor + 1)];
                rule_shift[rule_index] = tokens[(cursor + 2)];
            }
            cursor += 3;
        }
    }
    for (long long target_index = 0; target_index < query_count; target_index++) {
        target_low[target_index] = tokens[cursor];
        target_high[target_index] = tokens[(cursor + 1)];
        cursor += 2;
    }
    for (long long source_index = 0; source_index < interval_count; source_index++) {
        low = source_low[source_index];
        high = source_high[source_index];
        boundary_count = 2;
        boundaries[0] = low;
        boundaries[1] = high;
        for (long long rule_index = 0; rule_index < first_rule_count; rule_index++) {
            if (((low < rule_low[rule_index]) && (rule_low[rule_index] < high))) {
                boundaries[boundary_count] = rule_low[rule_index];
                boundary_count += 1;
            }
            if (((low < rule_high[rule_index]) && (rule_high[rule_index] < high))) {
                boundaries[boundary_count] = rule_high[rule_index];
                boundary_count += 1;
            }
        }
        for (long long sort_step = 0; sort_step < boundary_count; sort_step++) {
            for (long long boundary_index = 0; boundary_index < (boundary_count - 1); boundary_index++) {
                if ((boundaries[boundary_index] > boundaries[(boundary_index + 1)])) {
                    temporary = boundaries[boundary_index];
                    boundaries[boundary_index] = boundaries[(boundary_index + 1)];
                    boundaries[(boundary_index + 1)] = temporary;
                }
            }
        }
        for (long long boundary_index = 0; boundary_index < (boundary_count - 1); boundary_index++) {
            atom_low = boundaries[boundary_index];
            atom_high = boundaries[(boundary_index + 1)];
            if ((atom_low < atom_high)) {
                shift = 0;
                matched = 0;
                for (long long rule_index = 0; rule_index < first_rule_count; rule_index++) {
                    if ((!(matched != 0) && (rule_low[rule_index] <= atom_low) && (atom_low < rule_high[rule_index]))) {
                        shift = rule_shift[rule_index];
                        matched = 1;
                    }
                }
                slot = range_counts[0];
                range_low[slot] = (atom_low + shift);
                range_high[slot] = (atom_high + shift);
                range_counts[0] += 1;
                for (long long target_index = 0; target_index < query_count; target_index++) {
                    original_low = (atom_low > (target_low[target_index] - shift) ? atom_low : (target_low[target_index] - shift));
                    original_high = (atom_high < (target_high[target_index] - shift) ? atom_high : (target_high[target_index] - shift));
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
    for (long long population = 0; population < 2; population++) {
        base = (population * 1024);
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
