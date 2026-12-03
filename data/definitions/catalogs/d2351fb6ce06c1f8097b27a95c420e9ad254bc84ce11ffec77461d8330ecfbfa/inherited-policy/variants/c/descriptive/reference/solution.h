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
    long long allow = 0;
    long long cell = 0;
    long long cursor = 0;
    long long deny = 0;
    long long edge_count = 0;
    long long kind = 0;
    long long left = 0;
    long long operation_count = 0;
    long long path_index = 0;
    long long path_length = 0;
    long long pattern_index = 0;
    long long query_count = 0;
    long long right = 0;
    long long role_count = 0;
    long long rule_count = 0;
    long long symbol = 0;
    long long witness_count = 0;
    long long parents[36] = {0};
    long long reachable[6] = {0};
    long long rule_role[12] = {0};
    long long rule_effect[12] = {0};
    long long rule_action[12] = {0};
    long long pattern_length[12] = {0};
    long long patterns[60] = {0};
    long long active[12] = {0};
    long long path[6] = {0};
    long long matches[12] = {0};
    long long dynamic[49] = {0};
    answers[answer_count++] = 0;
    role_count = tokens[0];
    edge_count = tokens[1];
    rule_count = tokens[2];
    operation_count = tokens[3];
    cursor = 4;
    memset(parents, 0, sizeof(parents));
    memset(reachable, 0, sizeof(reachable));
    memset(rule_role, 0, sizeof(rule_role));
    memset(rule_effect, 0, sizeof(rule_effect));
    memset(rule_action, 0, sizeof(rule_action));
    memset(pattern_length, 0, sizeof(pattern_length));
    memset(patterns, 0, sizeof(patterns));
    memset(active, 0, sizeof(active));
    memset(path, 0, sizeof(path));
    memset(matches, 0, sizeof(matches));
    memset(dynamic, 0, sizeof(dynamic));
    for (long long edge_index = 0; edge_index < edge_count; edge_index++) {
        parents[((tokens[cursor] * 6) + tokens[(cursor + 1)])] = 1;
        cursor += 2;
    }
    for (long long rule_index = 0; rule_index < rule_count; rule_index++) {
        rule_role[rule_index] = tokens[cursor];
        rule_effect[rule_index] = tokens[(cursor + 1)];
        rule_action[rule_index] = tokens[(cursor + 2)];
        pattern_length[rule_index] = tokens[(cursor + 3)];
        active[rule_index] = 1;
        cursor += 4;
        for (long long pattern_index = 0; pattern_index < pattern_length[rule_index]; pattern_index++) {
            patterns[((rule_index * 5) + pattern_index)] = tokens[cursor];
            cursor += 1;
        }
    }
    query_count = 0;
    for (long long operation_index = 0; operation_index < operation_count; operation_index++) {
        kind = tokens[cursor];
        left = tokens[(cursor + 1)];
        right = tokens[(cursor + 2)];
        path_length = tokens[(cursor + 3)];
        cursor += 4;
        for (long long path_index = 0; path_index < path_length; path_index++) {
            path[path_index] = tokens[cursor];
            cursor += 1;
        }
        if ((kind == 0)) {
            parents[((left * 6) + right)] = 1;
        }
        if ((kind == 1)) {
            parents[((left * 6) + right)] = 0;
        }
        if ((kind == 2)) {
            active[left] = 1;
        }
        if ((kind == 3)) {
            active[left] = 0;
        }
        if ((kind == 4)) {
            query_count += 1;
            for (long long role_index = 0; role_index < role_count; role_index++) {
                reachable[role_index] = ((role_index == left) ? 1 : 0);
            }
            for (long long closure_step = 0; closure_step < role_count; closure_step++) {
                for (long long role_index = 0; role_index < role_count; role_index++) {
                    for (long long parent_index = 0; parent_index < role_count; parent_index++) {
                        if (((reachable[role_index] != 0) && (parents[((role_index * 6) + parent_index)] != 0))) {
                            reachable[parent_index] = 1;
                        }
                    }
                }
            }
            allow = 0;
            deny = 0;
            witness_count = 0;
            for (long long rule_index = 0; rule_index < rule_count; rule_index++) {
                matches[rule_index] = 0;
                if (((active[rule_index] != 0) && (reachable[rule_role[rule_index]] != 0) && ((rule_action[rule_index] == right) || (rule_action[rule_index] == 3)))) {
                    for (long long cell_index = 0; cell_index < 49; cell_index++) {
                        dynamic[cell_index] = 0;
                    }
                    pattern_index = pattern_length[rule_index];
                    while ((pattern_index >= 0)) {
                        path_index = path_length;
                        while ((path_index >= 0)) {
                            cell = ((pattern_index * 7) + path_index);
                            if ((pattern_index == pattern_length[rule_index])) {
                                dynamic[cell] = ((path_index == path_length) ? 1 : 0);
                            }
                            else {
                                symbol = patterns[((rule_index * 5) + pattern_index)];
                                if ((symbol == 5)) {
                                    dynamic[cell] = (((dynamic[(((pattern_index + 1) * 7) + path_index)] != 0) || ((path_index < path_length) && (dynamic[(cell + 1)] != 0))) ? 1 : 0);
                                }
                                else {
                                    dynamic[cell] = (((path_index < path_length) && ((symbol == 4) || (symbol == path[path_index])) && (dynamic[((((pattern_index + 1) * 7) + path_index) + 1)] != 0)) ? 1 : 0);
                                }
                            }
                            path_index -= 1;
                        }
                        pattern_index -= 1;
                    }
                    if ((dynamic[0] != 0)) {
                        matches[rule_index] = 1;
                        witness_count += 1;
                        if ((rule_effect[rule_index] == 1)) {
                            allow = 1;
                        }
                        else {
                            deny = 1;
                        }
                    }
                }
            }
            answers[answer_count++] = (((allow != 0) && !(deny != 0)) ? 1 : 0);
            answers[answer_count++] = witness_count;
            for (long long rule_index = 0; rule_index < rule_count; rule_index++) {
                if ((matches[rule_index] != 0)) {
                    answers[answer_count++] = rule_index;
                }
            }
        }
    }
    answers[0] = query_count;
    size_t used = 0;
    for (long long index = 0; index < answer_count; index++) used += snprintf(output + used, sizeof(output) - used, "%s%lld", index ? " " : "", answers[index]);
    return output;
}
