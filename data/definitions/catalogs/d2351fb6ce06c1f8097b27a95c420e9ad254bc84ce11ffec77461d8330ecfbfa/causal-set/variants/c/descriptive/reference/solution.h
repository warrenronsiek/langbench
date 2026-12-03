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
    long long actor = 0;
    long long counter = 0;
    long long cursor = 0;
    long long dot = 0;
    long long item = 0;
    long long kind = 0;
    long long known_count = 0;
    long long operation_count = 0;
    long long query_count = 0;
    long long removal_count = 0;
    long long removed_count = 0;
    long long replica = 0;
    long long replica_count = 0;
    long long source_replica = 0;
    long long visible_count = 0;
    long long additions[72] = {0};
    long long tombstones[72] = {0};
    long long visible[6] = {0};
    answers[answer_count++] = 0;
    replica_count = tokens[0];
    operation_count = tokens[1];
    cursor = 2;
    memset(additions, 0, sizeof(additions));
    memset(tombstones, 0, sizeof(tombstones));
    memset(visible, 0, sizeof(visible));
    query_count = 0;
    for (long long operation_index = 0; operation_index < operation_count; operation_index++) {
        kind = tokens[cursor];
        replica = tokens[(cursor + 1)];
        cursor += 2;
        if ((kind == 0)) {
            actor = tokens[cursor];
            counter = tokens[(cursor + 1)];
            item = tokens[(cursor + 2)];
            cursor += 3;
            dot = (((actor * 8) + counter) - 1);
            additions[((replica * 24) + dot)] = (item + 1);
        }
        if ((kind == 1)) {
            removal_count = tokens[cursor];
            cursor += 1;
            for (long long removal_index = 0; removal_index < removal_count; removal_index++) {
                dot = (((tokens[cursor] * 8) + tokens[(cursor + 1)]) - 1);
                cursor += 2;
                tombstones[((replica * 24) + dot)] = 1;
            }
        }
        if ((kind == 2)) {
            item = tokens[cursor];
            cursor += 1;
            for (long long dot_index = 0; dot_index < 24; dot_index++) {
                if ((additions[((replica * 24) + dot_index)] == (item + 1))) {
                    tombstones[((replica * 24) + dot_index)] = 1;
                }
            }
        }
        if ((kind == 3)) {
            source_replica = tokens[cursor];
            cursor += 1;
            for (long long dot_index = 0; dot_index < 24; dot_index++) {
                if ((additions[((source_replica * 24) + dot_index)] != 0)) {
                    additions[((replica * 24) + dot_index)] = additions[((source_replica * 24) + dot_index)];
                }
                if ((tombstones[((source_replica * 24) + dot_index)] != 0)) {
                    tombstones[((replica * 24) + dot_index)] = 1;
                }
            }
        }
        if ((kind == 4)) {
            query_count += 1;
            answers[answer_count++] = replica;
            known_count = 0;
            removed_count = 0;
            for (long long dot_index = 0; dot_index < 24; dot_index++) {
                if ((additions[((replica * 24) + dot_index)] != 0)) {
                    known_count += 1;
                }
                if ((tombstones[((replica * 24) + dot_index)] != 0)) {
                    removed_count += 1;
                }
            }
            answers[answer_count++] = known_count;
            for (long long dot_index = 0; dot_index < 24; dot_index++) {
                if ((additions[((replica * 24) + dot_index)] != 0)) {
                    answers[answer_count++] = (dot_index / 8);
                    answers[answer_count++] = ((dot_index % 8) + 1);
                    answers[answer_count++] = (additions[((replica * 24) + dot_index)] - 1);
                }
            }
            answers[answer_count++] = removed_count;
            for (long long dot_index = 0; dot_index < 24; dot_index++) {
                if ((tombstones[((replica * 24) + dot_index)] != 0)) {
                    answers[answer_count++] = (dot_index / 8);
                    answers[answer_count++] = ((dot_index % 8) + 1);
                }
            }
            visible_count = 0;
            for (long long item_index = 0; item_index < 6; item_index++) {
                visible[item_index] = 0;
                for (long long dot_index = 0; dot_index < 24; dot_index++) {
                    if (((additions[((replica * 24) + dot_index)] == (item_index + 1)) && !(tombstones[((replica * 24) + dot_index)] != 0))) {
                        visible[item_index] = 1;
                    }
                }
                visible_count += visible[item_index];
            }
            answers[answer_count++] = visible_count;
            for (long long item_index = 0; item_index < 6; item_index++) {
                if ((visible[item_index] != 0)) {
                    answers[answer_count++] = item_index;
                }
            }
        }
    }
    answers[0] = query_count;
    answers[answer_count++] = replica_count;
    for (long long replica = 0; replica < replica_count; replica++) {
        answers[answer_count++] = replica;
        known_count = 0;
        removed_count = 0;
        for (long long dot_index = 0; dot_index < 24; dot_index++) {
            if ((additions[((replica * 24) + dot_index)] != 0)) {
                known_count += 1;
            }
            if ((tombstones[((replica * 24) + dot_index)] != 0)) {
                removed_count += 1;
            }
        }
        answers[answer_count++] = known_count;
        for (long long dot_index = 0; dot_index < 24; dot_index++) {
            if ((additions[((replica * 24) + dot_index)] != 0)) {
                answers[answer_count++] = (dot_index / 8);
                answers[answer_count++] = ((dot_index % 8) + 1);
                answers[answer_count++] = (additions[((replica * 24) + dot_index)] - 1);
            }
        }
        answers[answer_count++] = removed_count;
        for (long long dot_index = 0; dot_index < 24; dot_index++) {
            if ((tombstones[((replica * 24) + dot_index)] != 0)) {
                answers[answer_count++] = (dot_index / 8);
                answers[answer_count++] = ((dot_index % 8) + 1);
            }
        }
        visible_count = 0;
        for (long long item_index = 0; item_index < 6; item_index++) {
            visible[item_index] = 0;
            for (long long dot_index = 0; dot_index < 24; dot_index++) {
                if (((additions[((replica * 24) + dot_index)] == (item_index + 1)) && !(tombstones[((replica * 24) + dot_index)] != 0))) {
                    visible[item_index] = 1;
                }
            }
            visible_count += visible[item_index];
        }
        answers[answer_count++] = visible_count;
        for (long long item_index = 0; item_index < 6; item_index++) {
            if ((visible[item_index] != 0)) {
                answers[answer_count++] = item_index;
            }
        }
    }
    size_t used = 0;
    for (long long index = 0; index < answer_count; index++) used += snprintf(output + used, sizeof(output) - used, "%s%lld", index ? " " : "", answers[index]);
    return output;
}
