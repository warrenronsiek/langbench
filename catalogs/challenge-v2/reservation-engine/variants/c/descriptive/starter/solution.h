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
    long long asset_count = 0;
    long long command_id = 0;
    long long cursor = 0;
    long long expiry = 0;
    long long fits = 0;
    long long identity = 0;
    long long kind = 0;
    long long now = 0;
    long long operation_count = 0;
    long long priority = 0;
    long long reservation_count = 0;
    long long selected = 0;
    long long stock[3] = {0};
    long long states[8] = {0};
    long long submitted[8] = {0};
    long long requested[24] = {0};
    long long visited[8] = {0};
    asset_count = tokens[0];
    reservation_count = tokens[1];
    operation_count = tokens[2];
    cursor = 3;
    memset(stock, 0, sizeof(stock));
    memset(states, 0, sizeof(states));
    memset(submitted, 0, sizeof(submitted));
    memset(requested, 0, sizeof(requested));
    memset(visited, 0, sizeof(visited));
    for (long long asset_index = 0; asset_index < asset_count; asset_index++) {
        stock[asset_index] = tokens[cursor];
        cursor += 1;
    }
    answers[answer_count++] = (operation_count + 1);
    for (long long operation_index = (-1); operation_index < operation_count; operation_index++) {
        if ((operation_index >= 0)) {
            kind = tokens[cursor];
            now = tokens[(cursor + 1)];
            command_id = tokens[(cursor + 2)];
            identity = tokens[(cursor + 3)];
            priority = tokens[(cursor + 4)];
            expiry = tokens[(cursor + 5)];
            cursor += 6;
            if ((kind == 0)) {
                for (long long asset_index = 0; asset_index < asset_count; asset_index++) {
                    stock[asset_index] += tokens[(cursor + asset_index)];
                }
            }
            if (((kind == 1) && (states[identity] == 0))) {
                states[identity] = 1;
                submitted[identity] = operation_index;
                for (long long asset_index = 0; asset_index < asset_count; asset_index++) {
                    requested[((identity * 3) + asset_index)] = tokens[(cursor + asset_index)];
                }
            }
            if (((kind == 2) && ((states[identity] == 1) || (states[identity] == 2)))) {
                if ((states[identity] == 2)) {
                    for (long long asset_index = 0; asset_index < asset_count; asset_index++) {
                        stock[asset_index] += requested[((identity * 3) + asset_index)];
                    }
                }
                states[identity] = 4;
            }
            if (((kind == 3) && (states[identity] == 2))) {
                states[identity] = 5;
            }
            cursor += asset_count;
            for (long long reservation_index = 0; reservation_index < reservation_count; reservation_index++) {
                visited[reservation_index] = 0;
            }
            for (long long scheduling_step = 0; scheduling_step < reservation_count; scheduling_step++) {
                selected = (-1);
                for (long long candidate = 0; candidate < reservation_count; candidate++) {
                    if (((states[candidate] == 1) && !(visited[candidate] != 0))) {
                        if (((selected < 0) || (submitted[candidate] < submitted[selected]))) {
                            selected = candidate;
                        }
                    }
                }
                if ((selected >= 0)) {
                    visited[selected] = 1;
                    fits = 1;
                    for (long long asset_index = 0; asset_index < asset_count; asset_index++) {
                        if ((requested[((selected * 3) + asset_index)] > stock[asset_index])) {
                            fits = 0;
                        }
                    }
                    if ((fits != 0)) {
                        for (long long asset_index = 0; asset_index < asset_count; asset_index++) {
                            stock[asset_index] -= requested[((selected * 3) + asset_index)];
                        }
                        states[selected] = 2;
                    }
                }
            }
        }
        for (long long asset_index = 0; asset_index < asset_count; asset_index++) {
            answers[answer_count++] = stock[asset_index];
        }
        for (long long reservation_index = 0; reservation_index < reservation_count; reservation_index++) {
            answers[answer_count++] = states[reservation_index];
        }
    }
    size_t used = 0;
    for (long long index = 0; index < answer_count; index++) used += snprintf(output + used, sizeof(output) - used, "%s%lld", index ? " " : "", answers[index]);
    return output;
}
