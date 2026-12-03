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
    long long address = 0;
    long long block = 0;
    long long block_count = 0;
    long long candidate = 0;
    long long changed = 0;
    long long child = 0;
    long long copy_count = 0;
    long long cursor = 0;
    long long deepest = 0;
    long long defined = 0;
    long long defining = 0;
    long long external = 0;
    long long incoming = 0;
    long long index = 0;
    long long inside = 0;
    long long instruction = 0;
    long long intersection = 0;
    long long iteration = 0;
    long long ledger_count = 0;
    long long left = 0;
    long long member = 0;
    long long member_address = 0;
    long long mode = 0;
    long long multiple = 0;
    long long other = 0;
    long long other_address = 0;
    long long outgoing = 0;
    long long phi_count = 0;
    long long pivot = 0;
    long long predecessor = 0;
    long long predecessor_count = 0;
    long long reachable_mask = 0;
    long long read_count = 0;
    long long reference = 0;
    long long right = 0;
    long long slot = 0;
    long long survivor_count = 0;
    long long target = 0;
    long long updated = 0;
    long long used = 0;
    long long value = 0;
    long long variable = 0;
    long long variable_count = 0;
    long long version = 0;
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
    long long placement[32] = {0};
    long long phi_version[32] = {0};
    long long end_version[32] = {0};
    long long counters[4] = {0};
    long long instruction_version[24] = {0};
    long long read_version[96] = {0};
    long long visited[8] = {0};
    long long representatives[512] = {0};
    long long is_phi[512] = {0};
    long long connections[1024] = {0};
    mode = tokens[0];
    block_count = tokens[1];
    variable_count = tokens[2];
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
    if (mode == 0) {
        return output;
    }
    for (reference = 0; reference < 512; reference++) {
        representatives[reference] = reference;
    }
    for (variable = 0; variable < variable_count; variable++) {
        defining = 1;
        for (block = 0; block < block_count; block++) {
            if ((reachable[block] == 1) && ((local_definition[block] & (1 << variable)) != 0)) {
                defining = (defining | (1 << block));
            }
        }
        changed = 1;
        while (changed == 1) {
            changed = 0;
            for (block = 0; block < block_count; block++) {
                if ((defining & (1 << block)) != 0) {
                    for (target = 0; target < block_count; target++) {
                        address = ((target * 4) + variable);
                        if (((frontiers[block] & (1 << target)) != 0) && ((live_in[target] & (1 << variable)) != 0) && (placement[address] == 0)) {
                            placement[address] = 1;
                            defining = (defining | (1 << target));
                            changed = 1;
                        }
                    }
                }
            }
        }
    }
    block = 0;
    while (block >= 0) {
        if (visited[block] == 0) {
            visited[block] = 1;
            for (variable = 0; variable < variable_count; variable++) {
                address = ((block * 4) + variable);
                value = (variable * 128);
                if (immediate[block] >= 0) {
                    value = end_version[((immediate[block] * 4) + variable)];
                }
                if (placement[address] == 1) {
                    counters[variable] += 1;
                    value = ((variable * 128) + counters[variable]);
                    phi_version[address] = value;
                    is_phi[value] = 1;
                }
                end_version[address] = value;
            }
            for (index = 0; index < instruction_count[block]; index++) {
                instruction = ((block * 3) + index);
                for (variable = 0; variable < variable_count; variable++) {
                    read_version[((instruction * 4) + variable)] = end_version[((block * 4) + variable)];
                }
                defined = definitions[instruction];
                instruction_version[instruction] = (-1);
                if (defined >= 0) {
                    counters[defined] += 1;
                    value = ((defined * 128) + counters[defined]);
                    instruction_version[instruction] = value;
                    end_version[((block * 4) + defined)] = value;
                }
            }
        }
        child = (-1);
        for (candidate = 0; candidate < block_count; candidate++) {
            if ((immediate[candidate] == block) && (visited[candidate] == 0) && (child == (-1))) {
                child = candidate;
            }
        }
        if (child >= 0) {
            block = child;
        }
        else {
            block = immediate[block];
        }
    }
    copy_count = 0;
    for (block = 0; block < block_count; block++) {
        if (reachable[block] == 1) {
            for (index = 0; index < instruction_count[block]; index++) {
                instruction = ((block * 3) + index);
                defined = definitions[instruction];
                if (defined >= 0) {
                    if (uses[instruction] == (1 << defined)) {
                        copy_count += 1;
                        representatives[instruction_version[instruction]] = read_version[((instruction * 4) + defined)];
                    }
                }
            }
        }
    }
    for (iteration = 0; iteration < 32; iteration++) {
        for (reference = 0; reference < 512; reference++) {
            representatives[reference] = representatives[representatives[reference]];
        }
    }
    changed = 1;
    while (changed == 1) {
        changed = 0;
        for (address = 0; address < 1024; address++) {
            connections[address] = 0;
        }
        for (block = 0; block < block_count; block++) {
            for (variable = 0; variable < variable_count; variable++) {
                address = ((block * 4) + variable);
                version = phi_version[address];
                if ((placement[address] == 1) && (representatives[version] == version)) {
                    connections[((address * 32) + address)] = 1;
                    for (predecessor = 0; predecessor < block_count; predecessor++) {
                        if (reachable[predecessor] == 1) {
                            for (slot = 0; slot < successor_count[predecessor]; slot++) {
                                if (successors[((predecessor * 2) + slot)] == block) {
                                    value = end_version[((predecessor * 4) + variable)];
                                    value = representatives[value];
                                    for (other = 0; other < block_count; other++) {
                                        other_address = ((other * 4) + variable);
                                        if ((placement[other_address] == 1) && (phi_version[other_address] == value) && (representatives[value] == value)) {
                                            connections[((address * 32) + other_address)] = 1;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        for (pivot = 0; pivot < 32; pivot++) {
            for (left = 0; left < 32; left++) {
                if (connections[((left * 32) + pivot)] == 1) {
                    for (right = 0; right < 32; right++) {
                        if (connections[((pivot * 32) + right)] == 1) {
                            connections[((left * 32) + right)] = 1;
                        }
                    }
                }
            }
        }
        for (block = 0; block < block_count; block++) {
            for (variable = 0; variable < variable_count; variable++) {
                address = ((block * 4) + variable);
                version = phi_version[address];
                if ((placement[address] == 1) && (representatives[version] == version)) {
                    external = (-1);
                    multiple = 0;
                    for (member = 0; member < block_count; member++) {
                        member_address = ((member * 4) + variable);
                        if ((connections[((address * 32) + member_address)] == 1) && (connections[((member_address * 32) + address)] == 1)) {
                            for (predecessor = 0; predecessor < block_count; predecessor++) {
                                if (reachable[predecessor] == 1) {
                                    for (slot = 0; slot < successor_count[predecessor]; slot++) {
                                        if (successors[((predecessor * 2) + slot)] == member) {
                                            value = representatives[end_version[((predecessor * 4) + variable)]];
                                            inside = 0;
                                            for (other = 0; other < block_count; other++) {
                                                other_address = ((other * 4) + variable);
                                                if ((placement[other_address] == 1) && (phi_version[other_address] == value) && (connections[((address * 32) + other_address)] == 1) && (connections[((other_address * 32) + address)] == 1)) {
                                                    inside = 1;
                                                }
                                            }
                                            if (inside == 0) {
                                                if (external == (-1)) {
                                                    external = value;
                                                }
                                                else {
                                                    if (external != value) {
                                                        multiple = 1;
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                    if ((external >= 0) && (multiple == 0)) {
                        for (member = 0; member < block_count; member++) {
                            member_address = ((member * 4) + variable);
                            if ((connections[((address * 32) + member_address)] == 1) && (connections[((member_address * 32) + address)] == 1)) {
                                representatives[phi_version[member_address]] = external;
                            }
                        }
                        changed = 1;
                    }
                }
            }
        }
        for (iteration = 0; iteration < 32; iteration++) {
            for (reference = 0; reference < 512; reference++) {
                representatives[reference] = representatives[representatives[reference]];
            }
        }
    }
    phi_count = 0;
    survivor_count = 0;
    for (address = 0; address < 32; address++) {
        if (placement[address] == 1) {
            phi_count += 1;
            if (representatives[phi_version[address]] == phi_version[address]) {
                survivor_count += 1;
            }
        }
    }
    emit_number(777);
    emit_number(phi_count);
    for (block = 0; block < block_count; block++) {
        for (variable = 0; variable < variable_count; variable++) {
            address = ((block * 4) + variable);
            if (placement[address] == 1) {
                emit_number(block);
                emit_number(variable);
                emit_number(phi_version[address]);
                emit_number(representatives[phi_version[address]]);
            }
        }
    }
    emit_number(copy_count);
    for (block = 0; block < block_count; block++) {
        if (reachable[block] == 1) {
            for (index = 0; index < instruction_count[block]; index++) {
                instruction = ((block * 3) + index);
                defined = definitions[instruction];
                if (defined >= 0) {
                    if (uses[instruction] == (1 << defined)) {
                        emit_number(block);
                        emit_number(index);
                        emit_number(instruction_version[instruction]);
                        emit_number(representatives[instruction_version[instruction]]);
                    }
                }
            }
        }
    }
    emit_number(survivor_count);
    for (block = 0; block < block_count; block++) {
        for (variable = 0; variable < variable_count; variable++) {
            address = ((block * 4) + variable);
            version = phi_version[address];
            if ((placement[address] == 1) && (representatives[version] == version)) {
                predecessor_count = 0;
                for (predecessor = 0; predecessor < block_count; predecessor++) {
                    if (reachable[predecessor] == 1) {
                        for (slot = 0; slot < successor_count[predecessor]; slot++) {
                            if (successors[((predecessor * 2) + slot)] == block) {
                                predecessor_count += 1;
                            }
                        }
                    }
                }
                emit_number(block);
                emit_number(variable);
                emit_number(version);
                emit_number(predecessor_count);
                for (predecessor = 0; predecessor < block_count; predecessor++) {
                    if (reachable[predecessor] == 1) {
                        for (slot = 0; slot < successor_count[predecessor]; slot++) {
                            if (successors[((predecessor * 2) + slot)] == block) {
                                emit_number(predecessor);
                                emit_number(slot);
                                emit_number(representatives[end_version[((predecessor * 4) + variable)]]);
                            }
                        }
                    }
                }
            }
        }
    }
    ledger_count = 0;
    for (block = 0; block < block_count; block++) {
        if (reachable[block] == 1) {
            ledger_count += instruction_count[block];
        }
    }
    emit_number(ledger_count);
    for (block = 0; block < block_count; block++) {
        if (reachable[block] == 1) {
            for (index = 0; index < instruction_count[block]; index++) {
                instruction = ((block * 3) + index);
                read_count = 0;
                for (variable = 0; variable < variable_count; variable++) {
                    if ((uses[instruction] & (1 << variable)) != 0) {
                        read_count += 1;
                    }
                }
                emit_number(block);
                emit_number(index);
                emit_number(instruction_version[instruction]);
                emit_number(read_count);
                for (variable = 0; variable < variable_count; variable++) {
                    if ((uses[instruction] & (1 << variable)) != 0) {
                        emit_number(variable);
                        emit_number(representatives[read_version[((instruction * 4) + variable)]]);
                    }
                }
            }
        }
    }
    emit_number(888);
    for (variable = 0; variable < variable_count; variable++) {
        emit_number(counters[variable]);
    }
    return output;
}
