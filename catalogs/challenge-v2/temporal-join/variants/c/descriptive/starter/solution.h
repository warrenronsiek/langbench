#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char output[131072];
static void emit_text(const char *text) {
    if (output[0] != 0) strcat(output, " ");
    strcat(output, text);
}
static void emit_number(long long value) {
    char number[64];
    snprintf(number, sizeof(number), "%lld", value);
    emit_text(number);
}
static long long number_min(long long left, long long right) { return left < right ? left : right; }
static long long number_max(long long left, long long right) { return left > right ? left : right; }

static char *solve(const char *line) {
    output[0] = 0;
    long long tokens[4096] = {0};
    long long token_count = 0;
    char input[16384];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        tokens[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long cursor = 0;
    long long identity = 0;
    long long key = 0;
    long long kind = 0;
    long long left = 0;
    long long operation_count = 0;
    long long operation_index = 0;
    long long pair_count = 0;
    long long query_count = 0;
    long long right = 0;
    long long side = 0;
    long long slot = 0;
    long long value = 0;
    long long active[32] = {0};
    long long event_keys[32] = {0};
    long long event_values[32] = {0};
    operation_count = tokens[2];
    query_count = 0;
    cursor = 3;
    for (operation_index = 0; operation_index < operation_count; operation_index++) {
        kind = tokens[cursor];
        side = tokens[(cursor + 1)];
        identity = tokens[(cursor + 2)];
        key = tokens[(cursor + 3)];
        value = tokens[(cursor + 5)];
        cursor += 6;
        slot = ((side * 16) + identity);
        if ((kind == 0) && (active[slot] == 0)) {
            active[slot] = 1;
            event_keys[slot] = key;
            event_values[slot] = value;
        }
        else {
            if (kind == 2) {
                query_count += 1;
                pair_count = 0;
                for (left = 0; left < 16; left++) {
                    for (right = 0; right < 16; right++) {
                        if ((active[left] == 1) && (active[(16 + right)] == 1) && (event_keys[left] == event_keys[(16 + right)])) {
                            pair_count += 1;
                        }
                    }
                }
                emit_text("Q");
                emit_number(pair_count);
                for (left = 0; left < 16; left++) {
                    for (right = 0; right < 16; right++) {
                        if ((active[left] == 1) && (active[(16 + right)] == 1) && (event_keys[left] == event_keys[(16 + right)])) {
                            emit_number(left);
                            emit_number(right);
                            emit_number((event_values[left] + event_values[(16 + right)]));
                        }
                    }
                }
            }
        }
    }
    if (query_count == 0) {
        emit_text("EMPTY");
    }
    return output;
}
