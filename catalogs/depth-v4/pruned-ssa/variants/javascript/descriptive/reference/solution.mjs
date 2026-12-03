export function solve(line) {
    const output = [];
    const tokens = line.trim().split(/\s+/).map(Number);
    let address = 0;
    let block = 0;
    let block_count = 0;
    let candidate = 0;
    let changed = 0;
    let child = 0;
    let copy_count = 0;
    let cursor = 0;
    let deepest = 0;
    let defined = 0;
    let defining = 0;
    let external = 0;
    let incoming = 0;
    let index = 0;
    let inside = 0;
    let instruction = 0;
    let intersection = 0;
    let iteration = 0;
    let ledger_count = 0;
    let left = 0;
    let member = 0;
    let member_address = 0;
    let mode = 0;
    let multiple = 0;
    let other = 0;
    let other_address = 0;
    let outgoing = 0;
    let phi_count = 0;
    let pivot = 0;
    let predecessor = 0;
    let predecessor_count = 0;
    let reachable_mask = 0;
    let read_count = 0;
    let reference = 0;
    let right = 0;
    let slot = 0;
    let survivor_count = 0;
    let target = 0;
    let updated = 0;
    let used = 0;
    let value = 0;
    let variable = 0;
    let variable_count = 0;
    let version = 0;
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
    const placement = Array(32).fill(0);
    const phi_version = Array(32).fill(0);
    const end_version = Array(32).fill(0);
    const counters = Array(4).fill(0);
    const instruction_version = Array(24).fill(0);
    const read_version = Array(96).fill(0);
    const visited = Array(8).fill(0);
    const representatives = Array(512).fill(0);
    const is_phi = Array(512).fill(0);
    const connections = Array(1024).fill(0);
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
    if (mode == 0) {
        return output.join(" ");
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
    output.push(String(777));
    output.push(String(phi_count));
    for (block = 0; block < block_count; block++) {
        for (variable = 0; variable < variable_count; variable++) {
            address = ((block * 4) + variable);
            if (placement[address] == 1) {
                output.push(String(block));
                output.push(String(variable));
                output.push(String(phi_version[address]));
                output.push(String(representatives[phi_version[address]]));
            }
        }
    }
    output.push(String(copy_count));
    for (block = 0; block < block_count; block++) {
        if (reachable[block] == 1) {
            for (index = 0; index < instruction_count[block]; index++) {
                instruction = ((block * 3) + index);
                defined = definitions[instruction];
                if (defined >= 0) {
                    if (uses[instruction] == (1 << defined)) {
                        output.push(String(block));
                        output.push(String(index));
                        output.push(String(instruction_version[instruction]));
                        output.push(String(representatives[instruction_version[instruction]]));
                    }
                }
            }
        }
    }
    output.push(String(survivor_count));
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
                output.push(String(block));
                output.push(String(variable));
                output.push(String(version));
                output.push(String(predecessor_count));
                for (predecessor = 0; predecessor < block_count; predecessor++) {
                    if (reachable[predecessor] == 1) {
                        for (slot = 0; slot < successor_count[predecessor]; slot++) {
                            if (successors[((predecessor * 2) + slot)] == block) {
                                output.push(String(predecessor));
                                output.push(String(slot));
                                output.push(String(representatives[end_version[((predecessor * 4) + variable)]]));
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
    output.push(String(ledger_count));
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
                output.push(String(block));
                output.push(String(index));
                output.push(String(instruction_version[instruction]));
                output.push(String(read_count));
                for (variable = 0; variable < variable_count; variable++) {
                    if ((uses[instruction] & (1 << variable)) != 0) {
                        output.push(String(variable));
                        output.push(String(representatives[read_version[((instruction * 4) + variable)]]));
                    }
                }
            }
        }
    }
    output.push(String(888));
    for (variable = 0; variable < variable_count; variable++) {
        output.push(String(counters[variable]));
    }
    return output.join(" ");
}
