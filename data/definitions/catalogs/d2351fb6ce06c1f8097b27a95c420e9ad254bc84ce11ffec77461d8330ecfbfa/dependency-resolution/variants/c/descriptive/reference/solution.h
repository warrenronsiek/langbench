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
    long long available = 0;
    long long cursor = 0;
    long long depth = 0;
    long long found = 0;
    long long inside = 0;
    long long next_version = 0;
    long long order_count = 0;
    long long package = 0;
    long long package_count = 0;
    long long root_count = 0;
    long long rule_count = 0;
    long long selected = 0;
    long long selected_count = 0;
    long long source = 0;
    long long target = 0;
    long long valid = 0;
    long long masks[6] = {0};
    long long root_low[6] = {0};
    long long root_high[6] = {0};
    long long rule_source[30] = {0};
    long long rule_version[30] = {0};
    long long rule_kind[30] = {0};
    long long rule_target[30] = {0};
    long long rule_low[30] = {0};
    long long rule_high[30] = {0};
    long long assignment[6] = {0};
    long long reachable[6] = {0};
    long long edges[36] = {0};
    long long built[6] = {0};
    long long ordering[6] = {0};
    package_count = tokens[0];
    root_count = tokens[1];
    rule_count = tokens[2];
    cursor = 3;
    memset(masks, 0, sizeof(masks));
    memset(root_low, 0, sizeof(root_low));
    memset(root_high, 0, sizeof(root_high));
    memset(rule_source, 0, sizeof(rule_source));
    memset(rule_version, 0, sizeof(rule_version));
    memset(rule_kind, 0, sizeof(rule_kind));
    memset(rule_target, 0, sizeof(rule_target));
    memset(rule_low, 0, sizeof(rule_low));
    memset(rule_high, 0, sizeof(rule_high));
    memset(assignment, 0, sizeof(assignment));
    memset(reachable, 0, sizeof(reachable));
    memset(edges, 0, sizeof(edges));
    memset(built, 0, sizeof(built));
    memset(ordering, 0, sizeof(ordering));
    for (long long package_index = 0; package_index < package_count; package_index++) {
        masks[package_index] = tokens[cursor];
        root_high[package_index] = 3;
        cursor += 1;
    }
    for (long long root_index = 0; root_index < root_count; root_index++) {
        package = tokens[cursor];
        root_low[package] = (root_low[package] > tokens[(cursor + 1)] ? root_low[package] : tokens[(cursor + 1)]);
        root_high[package] = (root_high[package] < tokens[(cursor + 2)] ? root_high[package] : tokens[(cursor + 2)]);
        cursor += 3;
    }
    for (long long rule_index = 0; rule_index < rule_count; rule_index++) {
        rule_source[rule_index] = tokens[cursor];
        rule_version[rule_index] = tokens[(cursor + 1)];
        rule_kind[rule_index] = tokens[(cursor + 2)];
        rule_target[rule_index] = tokens[(cursor + 3)];
        rule_low[rule_index] = tokens[(cursor + 4)];
        rule_high[rule_index] = tokens[(cursor + 5)];
        cursor += 6;
    }
    for (long long package_index = 0; package_index < package_count; package_index++) {
        assignment[package_index] = (-1);
    }
    depth = 0;
    found = 0;
    while ((depth >= 0)) {
        next_version = (assignment[depth] + 1);
        while ((next_version <= 3)) {
            if (((next_version == 0) || ((masks[depth] & (1 << (next_version - 1))) != 0))) {
                break;
            }
            next_version += 1;
        }
        if ((next_version > 3)) {
            assignment[depth] = (-1);
            depth -= 1;
            continue;
        }
        assignment[depth] = next_version;
        valid = 1;
        for (long long package_index = 0; package_index < (depth + 1); package_index++) {
            if (((root_low[package_index] > 0) && ((assignment[package_index] < root_low[package_index]) || (assignment[package_index] > root_high[package_index])))) {
                valid = 0;
            }
        }
        for (long long rule_index = 0; rule_index < rule_count; rule_index++) {
            source = rule_source[rule_index];
            target = rule_target[rule_index];
            if (((source <= depth) && (target <= depth) && (assignment[source] == rule_version[rule_index]))) {
                inside = (((rule_low[rule_index] <= assignment[target]) && (assignment[target] <= rule_high[rule_index])) ? 1 : 0);
                if ((((rule_kind[rule_index] == 0) && !(inside != 0)) || ((rule_kind[rule_index] == 1) && (inside != 0)))) {
                    valid = 0;
                }
            }
        }
        if (!(valid != 0)) {
            continue;
        }
        if (((depth + 1) < package_count)) {
            depth += 1;
            assignment[depth] = (-1);
            continue;
        }
        for (long long package_index = 0; package_index < package_count; package_index++) {
            reachable[package_index] = ((root_low[package_index] > 0) ? 1 : 0);
            built[package_index] = 0;
        }
        for (long long edge_index = 0; edge_index < 36; edge_index++) {
            edges[edge_index] = 0;
        }
        for (long long rule_index = 0; rule_index < rule_count; rule_index++) {
            source = rule_source[rule_index];
            target = rule_target[rule_index];
            if (((assignment[source] == rule_version[rule_index]) && (rule_kind[rule_index] == 0))) {
                edges[((target * 6) + source)] = 1;
            }
        }
        for (long long closure_step = 0; closure_step < package_count; closure_step++) {
            for (long long dependency = 0; dependency < package_count; dependency++) {
                for (long long owner = 0; owner < package_count; owner++) {
                    if (((reachable[owner] != 0) && (edges[((dependency * 6) + owner)] != 0))) {
                        reachable[dependency] = 1;
                    }
                }
            }
        }
        selected_count = 0;
        for (long long package_index = 0; package_index < package_count; package_index++) {
            if ((assignment[package_index] > 0)) {
                selected_count += 1;
                if (!(reachable[package_index] != 0)) {
                    valid = 0;
                }
            }
        }
        order_count = 0;
        for (long long build_step = 0; build_step < selected_count; build_step++) {
            selected = (-1);
            for (long long candidate = 0; candidate < package_count; candidate++) {
                if (((assignment[candidate] > 0) && !(built[candidate] != 0))) {
                    available = 1;
                    for (long long predecessor = 0; predecessor < package_count; predecessor++) {
                        if (((edges[((predecessor * 6) + candidate)] != 0) && !(built[predecessor] != 0))) {
                            available = 0;
                        }
                    }
                    if (((available != 0) && (selected < 0))) {
                        selected = candidate;
                    }
                }
            }
            if ((selected < 0)) {
                valid = 0;
            }
            else {
                built[selected] = 1;
                ordering[order_count] = selected;
                order_count += 1;
            }
        }
        if ((valid != 0)) {
            found = 1;
            answers[answer_count++] = 1;
            for (long long package_index = 0; package_index < package_count; package_index++) {
                answers[answer_count++] = assignment[package_index];
            }
            answers[answer_count++] = order_count;
            for (long long order_index = 0; order_index < order_count; order_index++) {
                answers[answer_count++] = ordering[order_index];
            }
            break;
        }
    }
    if (!(found != 0)) {
        answers[answer_count++] = 0;
    }
    size_t used = 0;
    for (long long index = 0; index < answer_count; index++) used += snprintf(output + used, sizeof(output) - used, "%s%lld", index ? " " : "", answers[index]);
    return output;
}
