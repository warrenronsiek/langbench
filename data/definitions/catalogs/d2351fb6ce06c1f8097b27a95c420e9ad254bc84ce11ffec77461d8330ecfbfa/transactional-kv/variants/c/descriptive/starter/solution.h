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
    long long active = 0;
    long long argument = 0;
    long long cursor = 0;
    long long key = 0;
    long long key_count = 0;
    long long kind = 0;
    long long operation_count = 0;
    long long operation_index = 0;
    long long value = 0;
    long long committed[8] = {0};
    long long snapshot[8] = {0};
    key_count = tokens[0];
    operation_count = tokens[1];
    for (key = 0; key < key_count; key++) {
        committed[key] = tokens[(2 + key)];
    }
    active = 0;
    cursor = (2 + key_count);
    for (operation_index = 0; operation_index < operation_count; operation_index++) {
        kind = tokens[cursor];
        argument = tokens[(cursor + 1)];
        value = tokens[(cursor + 2)];
        cursor += 3;
        if (kind == 0) {
            emit_text("G");
            if (active == 1) {
                emit_number(snapshot[argument]);
            }
            else {
                emit_number(committed[argument]);
            }
        }
        else {
            if (kind == 1) {
                if (active == 1) {
                    snapshot[argument] = value;
                }
                else {
                    committed[argument] = value;
                }
                emit_text("W");
            }
            else {
                if (kind == 2) {
                    if (active == 1) {
                        emit_text("BUSY");
                    }
                    else {
                        for (key = 0; key < key_count; key++) {
                            snapshot[key] = committed[key];
                        }
                        active = 1;
                        emit_text("B");
                    }
                }
                else {
                    if (kind == 3) {
                        if (active == 0) {
                            emit_text("NONE");
                        }
                        else {
                            for (key = 0; key < key_count; key++) {
                                committed[key] = snapshot[key];
                            }
                            active = 0;
                            emit_text("C");
                        }
                    }
                    else {
                        if (kind == 4) {
                            if (active == 0) {
                                emit_text("NONE");
                            }
                            else {
                                active = 0;
                                emit_text("R");
                            }
                        }
                        else {
                            if (kind == 7) {
                                committed[argument] = value;
                                emit_text("W");
                            }
                            else {
                                emit_text("NONE");
                            }
                        }
                    }
                }
            }
        }
    }
    emit_text("|");
    for (key = 0; key < key_count; key++) {
        emit_number(committed[key]);
    }
    return output;
}
