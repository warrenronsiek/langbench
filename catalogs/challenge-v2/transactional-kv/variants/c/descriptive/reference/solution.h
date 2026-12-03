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
    long long argument = 0;
    long long child = 0;
    long long conflict = 0;
    long long cursor = 0;
    long long depth = 0;
    long long destination = 0;
    long long frame = 0;
    long long key = 0;
    long long key_count = 0;
    long long kind = 0;
    long long name = 0;
    long long operation_count = 0;
    long long operation_index = 0;
    long long order = 0;
    long long parent = 0;
    long long slot = 0;
    long long source = 0;
    long long value = 0;
    long long committed[8] = {0};
    long long versions[8] = {0};
    long long base_versions[8] = {0};
    long long views[32] = {0};
    long long reads[32] = {0};
    long long writes[32] = {0};
    long long saved_values[128] = {0};
    long long saved_reads[128] = {0};
    long long saved_writes[128] = {0};
    long long save_orders[16] = {0};
    long long save_clocks[4] = {0};
    key_count = tokens[0];
    operation_count = tokens[1];
    for (key = 0; key < key_count; key++) {
        committed[key] = tokens[(2 + key)];
    }
    depth = 0;
    cursor = (2 + key_count);
    for (operation_index = 0; operation_index < operation_count; operation_index++) {
        kind = tokens[cursor];
        argument = tokens[(cursor + 1)];
        value = tokens[(cursor + 2)];
        cursor += 3;
        frame = (depth - 1);
        if (kind == 0) {
            emit_text("G");
            if (depth == 0) {
                emit_number(committed[argument]);
            }
            else {
                reads[((frame * 8) + argument)] = 1;
                emit_number(views[((frame * 8) + argument)]);
            }
        }
        else {
            if (kind == 1) {
                if (depth == 0) {
                    committed[argument] = value;
                    versions[argument] += 1;
                }
                else {
                    views[((frame * 8) + argument)] = value;
                    writes[((frame * 8) + argument)] = 1;
                }
                emit_text("W");
            }
            else {
                if (kind == 2) {
                    if (depth == 4) {
                        emit_text("LIMIT");
                    }
                    else {
                        for (key = 0; key < key_count; key++) {
                            destination = ((depth * 8) + key);
                            if (depth == 0) {
                                views[destination] = committed[key];
                                base_versions[key] = versions[key];
                            }
                            else {
                                views[destination] = views[((frame * 8) + key)];
                            }
                            reads[destination] = 0;
                            writes[destination] = 0;
                        }
                        for (name = 0; name < 4; name++) {
                            save_orders[((depth * 4) + name)] = 0;
                        }
                        save_clocks[depth] = 0;
                        depth += 1;
                        emit_text("B");
                    }
                }
                else {
                    if (kind == 3) {
                        if (depth == 0) {
                            emit_text("NONE");
                        }
                        else {
                            if (depth > 1) {
                                for (key = 0; key < key_count; key++) {
                                    child = ((frame * 8) + key);
                                    parent = (((frame - 1) * 8) + key);
                                    views[parent] = views[child];
                                    reads[parent] = number_max(reads[parent], reads[child]);
                                    writes[parent] = number_max(writes[parent], writes[child]);
                                }
                                depth -= 1;
                                emit_text("C");
                            }
                            else {
                                conflict = 0;
                                for (key = 0; key < key_count; key++) {
                                    if (((reads[key] + writes[key]) > 0) && (versions[key] != base_versions[key])) {
                                        conflict = 1;
                                    }
                                }
                                if (conflict == 1) {
                                    emit_text("CONFLICT");
                                }
                                else {
                                    for (key = 0; key < key_count; key++) {
                                        if (writes[key] == 1) {
                                            committed[key] = views[key];
                                            versions[key] += 1;
                                        }
                                    }
                                    emit_text("C");
                                }
                                depth = 0;
                            }
                        }
                    }
                    else {
                        if (kind == 4) {
                            if (depth == 0) {
                                emit_text("NONE");
                            }
                            else {
                                depth -= 1;
                                emit_text("R");
                            }
                        }
                        else {
                            if (kind == 5) {
                                if (depth == 0) {
                                    emit_text("NONE");
                                }
                                else {
                                    slot = ((frame * 4) + argument);
                                    save_clocks[frame] += 1;
                                    save_orders[slot] = save_clocks[frame];
                                    for (key = 0; key < key_count; key++) {
                                        destination = ((slot * 8) + key);
                                        source = ((frame * 8) + key);
                                        saved_values[destination] = views[source];
                                        saved_reads[destination] = reads[source];
                                        saved_writes[destination] = writes[source];
                                    }
                                    emit_text("S");
                                }
                            }
                            else {
                                if (kind == 6) {
                                    if (depth == 0) {
                                        emit_text("NONE");
                                    }
                                    else {
                                        slot = ((frame * 4) + argument);
                                        if (save_orders[slot] == 0) {
                                            emit_text("MISS");
                                        }
                                        else {
                                            order = save_orders[slot];
                                            for (key = 0; key < key_count; key++) {
                                                destination = ((frame * 8) + key);
                                                source = ((slot * 8) + key);
                                                views[destination] = saved_values[source];
                                                reads[destination] = saved_reads[source];
                                                writes[destination] = saved_writes[source];
                                            }
                                            for (name = 0; name < 4; name++) {
                                                if (save_orders[((frame * 4) + name)] > order) {
                                                    save_orders[((frame * 4) + name)] = 0;
                                                }
                                            }
                                            emit_text("R");
                                        }
                                    }
                                }
                                else {
                                    if (kind == 7) {
                                        committed[argument] = value;
                                        versions[argument] += 1;
                                        emit_text("W");
                                    }
                                }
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
