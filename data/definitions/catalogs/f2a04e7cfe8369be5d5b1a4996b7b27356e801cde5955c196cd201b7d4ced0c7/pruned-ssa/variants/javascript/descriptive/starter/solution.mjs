export function solve(line) {
    const output = [];
    const tokens = line.trim().split(/\s+/).map(Number);
    let block = 0;
    let block_count = 0;
    let candidate = 0;
    let changed = 0;
    let cursor = 0;
    let deepest = 0;
    let defined = 0;
    let incoming = 0;
    let index = 0;
    let intersection = 0;
    let iteration = 0;
    let mode = 0;
    let other = 0;
    let outgoing = 0;
    let predecessor = 0;
    let reachable_mask = 0;
    let slot = 0;
    let target = 0;
    let updated = 0;
    let used = 0;
    let variable_count = 0;
    const successor_count = Array(8).fill(0);
    const successors = Array(16).fill(0);
    const instruction_count = Array(8).fill(0);
    const definitions = Array(24).fill(0);
    const uses = Array(24).fill(0);
    const reachable = Array(8).fill(0);
    const dominators = Array(8).fill(0);
    const frontiers = Array(8).fill(0);
    const immediate = Array(8).fill(0);
    const local_use = Array(8).fill(0);
    const local_definition = Array(8).fill(0);
    const live_in = Array(8).fill(0);
    const live_out = Array(8).fill(0);
    mode = tokens[0];
    block_count = tokens[1];
    variable_count = tokens[2];
    if (mode != 0) {
        output.push(String((-7)));
        return output.join(" ");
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
    output.push(String(block_count));
    output.push(String(reachable_mask));
    for (block = 0; block < block_count; block++) {
        output.push(String(block));
        output.push(String(immediate[block]));
        output.push(String(dominators[block]));
        output.push(String(frontiers[block]));
        output.push(String(live_in[block]));
        output.push(String(live_out[block]));
    }
    return output.join(" ");
}
