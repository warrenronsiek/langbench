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
    long long tokens[32768] = {0};
    long long token_count = 0;
    char input[131072];
    strcpy(input, line);
    char *part = strtok(input, " \t\r\n");
    while (part != NULL) {
        tokens[token_count++] = strtoll(part, NULL, 10);
        part = strtok(NULL, " \t\r\n");
    }
    long long block = 0;
    long long block_count = 0;
    long long candidate = 0;
    long long changed = 0;
    long long cursor = 0;
    long long deepest = 0;
    long long defined = 0;
    long long incoming = 0;
    long long index = 0;
    long long intersection = 0;
    long long iteration = 0;
    long long mode = 0;
    long long other = 0;
    long long outgoing = 0;
    long long predecessor = 0;
    long long reachable_mask = 0;
    long long slot = 0;
    long long target = 0;
    long long updated = 0;
    long long used = 0;
    long long variable_count = 0;
    long long successor_count[8] = {0};
    long long successors[16] = {0};
    long long instruction_count[8] = {0};
    long long definitions[24] = {0};
    long long uses[24] = {0};
    long long reachable[8] = {0};
    long long dominators[8] = {0};
    long long frontiers[8] = {0};
    long long immediate[8] = {0};
    long long local_use[8] = {0};
    long long local_definition[8] = {0};
    long long live_in[8] = {0};
    long long live_out[8] = {0};
    mode = tokens[0];
    block_count = tokens[1];
    variable_count = tokens[2];
    if (mode != 0) {
        emit_number((-7));
        return output;
    }
    cursor = 3;
    for (block = 0; block < block_count; block++) {
        successor_count[block] = tokens[cursor];
        cursor += 1;
        for (slot = 0; slot < successor_count[block]; slot++) {
            successors[((block * 2) + slot)] = tokens[cursor];
            cursor += 1;
        }
        instruction_count[block] = tokens[cursor];
        cursor += 1;
        for (index = 0; index < instruction_count[block]; index++) {
            defined = tokens[cursor];
            used = tokens[(cursor + 1)];
            cursor += 2;
            definitions[((block * 3) + index)] = defined;
            uses[((block * 3) + index)] = used;
            local_use[block] = (local_use[block] | (used & (~local_definition[block])));
            if (defined >= 0) {
                local_definition[block] = (local_definition[block] | (1 << defined));
            }
        }
    }
    reachable[0] = 1;
    for (iteration = 0; iteration < block_count; iteration++) {
        for (block = 0; block < block_count; block++) {
            if (reachable[block] == 1) {
                for (slot = 0; slot < successor_count[block]; slot++) {
                    reachable[successors[((block * 2) + slot)]] = 1;
                }
            }
        }
    }
    reachable_mask = 0;
    for (block = 0; block < block_count; block++) {
        if (reachable[block] == 1) {
            reachable_mask = (reachable_mask | (1 << block));
        }
    }
    for (block = 0; block < block_count; block++) {
        dominators[block] = reachable_mask;
        if (reachable[block] == 0) {
            dominators[block] = 0;
        }
    }
    dominators[0] = 1;
    changed = 1;
    while (changed == 1) {
        changed = 0;
        for (block = 1; block < block_count; block++) {
            if (reachable[block] == 1) {
                intersection = reachable_mask;
                for (predecessor = 0; predecessor < block_count; predecessor++) {
                    if (reachable[predecessor] == 1) {
                        for (slot = 0; slot < successor_count[predecessor]; slot++) {
                            if (successors[((predecessor * 2) + slot)] == block) {
                                intersection = (intersection & dominators[predecessor]);
                            }
                        }
                    }
                }
                updated = (intersection | (1 << block));
                if (updated != dominators[block]) {
                    dominators[block] = updated;
                    changed = 1;
                }
            }
        }
    }
    for (block = 0; block < block_count; block++) {
        immediate[block] = (-2);
        if (reachable[block] == 1) {
            immediate[block] = (-1);
            for (candidate = 0; candidate < block_count; candidate++) {
                if ((candidate != block) && ((dominators[block] & (1 << candidate)) != 0)) {
                    deepest = 1;
                    for (other = 0; other < block_count; other++) {
                        if ((other != block) && (other != candidate) && ((dominators[block] & (1 << other)) != 0) && ((dominators[other] & (1 << candidate)) != 0)) {
                            deepest = 0;
                        }
                    }
                    if (deepest == 1) {
                        immediate[block] = candidate;
                    }
                }
            }
            for (target = 0; target < block_count; target++) {
                if ((reachable[target] == 1) && ((target == block) || ((dominators[target] & (1 << block)) == 0))) {
                    for (predecessor = 0; predecessor < block_count; predecessor++) {
                        if ((reachable[predecessor] == 1) && ((dominators[predecessor] & (1 << block)) != 0)) {
                            for (slot = 0; slot < successor_count[predecessor]; slot++) {
                                if (successors[((predecessor * 2) + slot)] == target) {
                                    frontiers[block] = (frontiers[block] | (1 << target));
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    changed = 1;
    while (changed == 1) {
        changed = 0;
        for (block = 0; block < block_count; block++) {
            if (reachable[block] == 1) {
                outgoing = 0;
                for (slot = 0; slot < successor_count[block]; slot++) {
                    outgoing = (outgoing | live_in[successors[((block * 2) + slot)]]);
                }
                incoming = (local_use[block] | (outgoing & (~local_definition[block])));
                if ((incoming != live_in[block]) || (outgoing != live_out[block])) {
                    changed = 1;
                    live_in[block] = incoming;
                    live_out[block] = outgoing;
                }
            }
        }
    }
    emit_number(block_count);
    emit_number(reachable_mask);
    for (block = 0; block < block_count; block++) {
        emit_number(block);
        emit_number(immediate[block]);
        emit_number(dominators[block]);
        emit_number(frontiers[block]);
        emit_number(live_in[block]);
        emit_number(live_out[block]);
    }
    return output;
}
