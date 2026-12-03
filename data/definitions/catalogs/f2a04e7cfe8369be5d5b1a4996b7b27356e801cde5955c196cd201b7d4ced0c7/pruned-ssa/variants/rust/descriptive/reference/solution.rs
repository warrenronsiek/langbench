pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut address: i64 = 0;
    let mut block: i64 = 0;
    let mut block_count: i64 = 0;
    let mut candidate: i64 = 0;
    let mut changed: i64 = 0;
    let mut child: i64 = 0;
    let mut copy_count: i64 = 0;
    let mut cursor: i64 = 0;
    let mut deepest: i64 = 0;
    let mut defined: i64 = 0;
    let mut defining: i64 = 0;
    let mut external: i64 = 0;
    let mut incoming: i64 = 0;
    let mut index: i64 = 0;
    let mut inside: i64 = 0;
    let mut instruction: i64 = 0;
    let mut intersection: i64 = 0;
    let mut iteration: i64 = 0;
    let mut ledger_count: i64 = 0;
    let mut left: i64 = 0;
    let mut member: i64 = 0;
    let mut member_address: i64 = 0;
    let mut mode: i64 = 0;
    let mut multiple: i64 = 0;
    let mut other: i64 = 0;
    let mut other_address: i64 = 0;
    let mut outgoing: i64 = 0;
    let mut phi_count: i64 = 0;
    let mut pivot: i64 = 0;
    let mut predecessor: i64 = 0;
    let mut predecessor_count: i64 = 0;
    let mut reachable_mask: i64 = 0;
    let mut read_count: i64 = 0;
    let mut reference: i64 = 0;
    let mut right: i64 = 0;
    let mut slot: i64 = 0;
    let mut survivor_count: i64 = 0;
    let mut target: i64 = 0;
    let mut updated: i64 = 0;
    let mut used: i64 = 0;
    let mut value: i64 = 0;
    let mut variable: i64 = 0;
    let mut variable_count: i64 = 0;
    let mut version: i64 = 0;
    let mut successor_count: Vec<i64> = vec![0; 8];
    let mut successors: Vec<i64> = vec![0; 16];
    let mut instruction_count: Vec<i64> = vec![0; 8];
    let mut definitions: Vec<i64> = vec![0; 24];
    let mut uses: Vec<i64> = vec![0; 24];
    let mut reachable: Vec<i64> = vec![0; 8];
    let mut dominators: Vec<i64> = vec![0; 8];
    let mut frontiers: Vec<i64> = vec![0; 8];
    let mut immediate: Vec<i64> = vec![0; 8];
    let mut local_use: Vec<i64> = vec![0; 8];
    let mut local_definition: Vec<i64> = vec![0; 8];
    let mut live_in: Vec<i64> = vec![0; 8];
    let mut live_out: Vec<i64> = vec![0; 8];
    let mut placement: Vec<i64> = vec![0; 32];
    let mut phi_version: Vec<i64> = vec![0; 32];
    let mut end_version: Vec<i64> = vec![0; 32];
    let mut counters: Vec<i64> = vec![0; 4];
    let mut instruction_version: Vec<i64> = vec![0; 24];
    let mut read_version: Vec<i64> = vec![0; 96];
    let mut visited: Vec<i64> = vec![0; 8];
    let mut representatives: Vec<i64> = vec![0; 512];
    let mut is_phi: Vec<i64> = vec![0; 512];
    let mut connections: Vec<i64> = vec![0; 1024];
    mode = tokens[(0) as usize];
    block_count = tokens[(1) as usize];
    variable_count = tokens[(2) as usize];
    cursor = 3;
    for block in 0..block_count {
        successor_count[(block) as usize] = tokens[(cursor) as usize];
        cursor += 1;
        for slot in 0..successor_count[(block) as usize] {
            successors[(((block * 2) + slot)) as usize] = tokens[(cursor) as usize];
            cursor += 1;
        }
        instruction_count[(block) as usize] = tokens[(cursor) as usize];
        cursor += 1;
        for index in 0..instruction_count[(block) as usize] {
            defined = tokens[(cursor) as usize];
            used = tokens[((cursor + 1)) as usize];
            cursor += 2;
            definitions[(((block * 3) + index)) as usize] = defined;
            uses[(((block * 3) + index)) as usize] = used;
            local_use[(block) as usize] = (local_use[(block) as usize] | (used & (!local_definition[(block) as usize])));
            if (defined >= 0) {
                local_definition[(block) as usize] = (local_definition[(block) as usize] | (1 << defined));
            }
        }
    }
    reachable[(0) as usize] = 1;
    for iteration in 0..block_count {
        for block in 0..block_count {
            if (reachable[(block) as usize] == 1) {
                for slot in 0..successor_count[(block) as usize] {
                    reachable[(successors[(((block * 2) + slot)) as usize]) as usize] = 1;
                }
            }
        }
    }
    reachable_mask = 0;
    for block in 0..block_count {
        if (reachable[(block) as usize] == 1) {
            reachable_mask = (reachable_mask | (1 << block));
        }
    }
    for block in 0..block_count {
        dominators[(block) as usize] = reachable_mask;
        if (reachable[(block) as usize] == 0) {
            dominators[(block) as usize] = 0;
        }
    }
    dominators[(0) as usize] = 1;
    changed = 1;
    while (changed == 1) {
        changed = 0;
        for block in 1..block_count {
            if (reachable[(block) as usize] == 1) {
                intersection = reachable_mask;
                for predecessor in 0..block_count {
                    if (reachable[(predecessor) as usize] == 1) {
                        for slot in 0..successor_count[(predecessor) as usize] {
                            if (successors[(((predecessor * 2) + slot)) as usize] == block) {
                                intersection = (intersection & dominators[(predecessor) as usize]);
                            }
                        }
                    }
                }
                updated = (intersection | (1 << block));
                if (updated != dominators[(block) as usize]) {
                    dominators[(block) as usize] = updated;
                    changed = 1;
                }
            }
        }
    }
    for block in 0..block_count {
        immediate[(block) as usize] = (-2);
        if (reachable[(block) as usize] == 1) {
            immediate[(block) as usize] = (-1);
            for candidate in 0..block_count {
                if ((candidate != block) && ((dominators[(block) as usize] & (1 << candidate)) != 0)) {
                    deepest = 1;
                    for other in 0..block_count {
                        if ((other != block) && (other != candidate) && ((dominators[(block) as usize] & (1 << other)) != 0) && ((dominators[(other) as usize] & (1 << candidate)) != 0)) {
                            deepest = 0;
                        }
                    }
                    if (deepest == 1) {
                        immediate[(block) as usize] = candidate;
                    }
                }
            }
            for target in 0..block_count {
                if ((reachable[(target) as usize] == 1) && ((target == block) || ((dominators[(target) as usize] & (1 << block)) == 0))) {
                    for predecessor in 0..block_count {
                        if ((reachable[(predecessor) as usize] == 1) && ((dominators[(predecessor) as usize] & (1 << block)) != 0)) {
                            for slot in 0..successor_count[(predecessor) as usize] {
                                if (successors[(((predecessor * 2) + slot)) as usize] == target) {
                                    frontiers[(block) as usize] = (frontiers[(block) as usize] | (1 << target));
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
        for block in 0..block_count {
            if (reachable[(block) as usize] == 1) {
                outgoing = 0;
                for slot in 0..successor_count[(block) as usize] {
                    outgoing = (outgoing | live_in[(successors[(((block * 2) + slot)) as usize]) as usize]);
                }
                incoming = (local_use[(block) as usize] | (outgoing & (!local_definition[(block) as usize])));
                if ((incoming != live_in[(block) as usize]) || (outgoing != live_out[(block) as usize])) {
                    changed = 1;
                    live_in[(block) as usize] = incoming;
                    live_out[(block) as usize] = outgoing;
                }
            }
        }
    }
    output.push((block_count).to_string());
    output.push((reachable_mask).to_string());
    for block in 0..block_count {
        output.push((block).to_string());
        output.push((immediate[(block) as usize]).to_string());
        output.push((dominators[(block) as usize]).to_string());
        output.push((frontiers[(block) as usize]).to_string());
        output.push((live_in[(block) as usize]).to_string());
        output.push((live_out[(block) as usize]).to_string());
    }
    if (mode == 0) {
        return output.join(" ");
    }
    for reference in 0..512 {
        representatives[(reference) as usize] = reference;
    }
    for variable in 0..variable_count {
        defining = 1;
        for block in 0..block_count {
            if ((reachable[(block) as usize] == 1) && ((local_definition[(block) as usize] & (1 << variable)) != 0)) {
                defining = (defining | (1 << block));
            }
        }
        changed = 1;
        while (changed == 1) {
            changed = 0;
            for block in 0..block_count {
                if ((defining & (1 << block)) != 0) {
                    for target in 0..block_count {
                        address = ((target * 4) + variable);
                        if (((frontiers[(block) as usize] & (1 << target)) != 0) && ((live_in[(target) as usize] & (1 << variable)) != 0) && (placement[(address) as usize] == 0)) {
                            placement[(address) as usize] = 1;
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
        if (visited[(block) as usize] == 0) {
            visited[(block) as usize] = 1;
            for variable in 0..variable_count {
                address = ((block * 4) + variable);
                value = (variable * 128);
                if (immediate[(block) as usize] >= 0) {
                    value = end_version[(((immediate[(block) as usize] * 4) + variable)) as usize];
                }
                if (placement[(address) as usize] == 1) {
                    counters[(variable) as usize] += 1;
                    value = ((variable * 128) + counters[(variable) as usize]);
                    phi_version[(address) as usize] = value;
                    is_phi[(value) as usize] = 1;
                }
                end_version[(address) as usize] = value;
            }
            for index in 0..instruction_count[(block) as usize] {
                instruction = ((block * 3) + index);
                for variable in 0..variable_count {
                    read_version[(((instruction * 4) + variable)) as usize] = end_version[(((block * 4) + variable)) as usize];
                }
                defined = definitions[(instruction) as usize];
                instruction_version[(instruction) as usize] = (-1);
                if (defined >= 0) {
                    counters[(defined) as usize] += 1;
                    value = ((defined * 128) + counters[(defined) as usize]);
                    instruction_version[(instruction) as usize] = value;
                    end_version[(((block * 4) + defined)) as usize] = value;
                }
            }
        }
        child = (-1);
        for candidate in 0..block_count {
            if ((immediate[(candidate) as usize] == block) && (visited[(candidate) as usize] == 0) && (child == (-1))) {
                child = candidate;
            }
        }
        if (child >= 0) {
            block = child;
        }
        else {
            block = immediate[(block) as usize];
        }
    }
    copy_count = 0;
    for block in 0..block_count {
        if (reachable[(block) as usize] == 1) {
            for index in 0..instruction_count[(block) as usize] {
                instruction = ((block * 3) + index);
                defined = definitions[(instruction) as usize];
                if (defined >= 0) {
                    if (uses[(instruction) as usize] == (1 << defined)) {
                        copy_count += 1;
                        representatives[(instruction_version[(instruction) as usize]) as usize] = read_version[(((instruction * 4) + defined)) as usize];
                    }
                }
            }
        }
    }
    for iteration in 0..32 {
        for reference in 0..512 {
            representatives[(reference) as usize] = representatives[(representatives[(reference) as usize]) as usize];
        }
    }
    changed = 1;
    while (changed == 1) {
        changed = 0;
        for address in 0..1024 {
            connections[(address) as usize] = 0;
        }
        for block in 0..block_count {
            for variable in 0..variable_count {
                address = ((block * 4) + variable);
                version = phi_version[(address) as usize];
                if ((placement[(address) as usize] == 1) && (representatives[(version) as usize] == version)) {
                    connections[(((address * 32) + address)) as usize] = 1;
                    for predecessor in 0..block_count {
                        if (reachable[(predecessor) as usize] == 1) {
                            for slot in 0..successor_count[(predecessor) as usize] {
                                if (successors[(((predecessor * 2) + slot)) as usize] == block) {
                                    value = end_version[(((predecessor * 4) + variable)) as usize];
                                    value = representatives[(value) as usize];
                                    for other in 0..block_count {
                                        other_address = ((other * 4) + variable);
                                        if ((placement[(other_address) as usize] == 1) && (phi_version[(other_address) as usize] == value) && (representatives[(value) as usize] == value)) {
                                            connections[(((address * 32) + other_address)) as usize] = 1;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        for pivot in 0..32 {
            for left in 0..32 {
                if (connections[(((left * 32) + pivot)) as usize] == 1) {
                    for right in 0..32 {
                        if (connections[(((pivot * 32) + right)) as usize] == 1) {
                            connections[(((left * 32) + right)) as usize] = 1;
                        }
                    }
                }
            }
        }
        for block in 0..block_count {
            for variable in 0..variable_count {
                address = ((block * 4) + variable);
                version = phi_version[(address) as usize];
                if ((placement[(address) as usize] == 1) && (representatives[(version) as usize] == version)) {
                    external = (-1);
                    multiple = 0;
                    for member in 0..block_count {
                        member_address = ((member * 4) + variable);
                        if ((connections[(((address * 32) + member_address)) as usize] == 1) && (connections[(((member_address * 32) + address)) as usize] == 1)) {
                            for predecessor in 0..block_count {
                                if (reachable[(predecessor) as usize] == 1) {
                                    for slot in 0..successor_count[(predecessor) as usize] {
                                        if (successors[(((predecessor * 2) + slot)) as usize] == member) {
                                            value = representatives[(end_version[(((predecessor * 4) + variable)) as usize]) as usize];
                                            inside = 0;
                                            for other in 0..block_count {
                                                other_address = ((other * 4) + variable);
                                                if ((placement[(other_address) as usize] == 1) && (phi_version[(other_address) as usize] == value) && (connections[(((address * 32) + other_address)) as usize] == 1) && (connections[(((other_address * 32) + address)) as usize] == 1)) {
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
                        for member in 0..block_count {
                            member_address = ((member * 4) + variable);
                            if ((connections[(((address * 32) + member_address)) as usize] == 1) && (connections[(((member_address * 32) + address)) as usize] == 1)) {
                                representatives[(phi_version[(member_address) as usize]) as usize] = external;
                            }
                        }
                        changed = 1;
                    }
                }
            }
        }
        for iteration in 0..32 {
            for reference in 0..512 {
                representatives[(reference) as usize] = representatives[(representatives[(reference) as usize]) as usize];
            }
        }
    }
    phi_count = 0;
    survivor_count = 0;
    for address in 0..32 {
        if (placement[(address) as usize] == 1) {
            phi_count += 1;
            if (representatives[(phi_version[(address) as usize]) as usize] == phi_version[(address) as usize]) {
                survivor_count += 1;
            }
        }
    }
    output.push((777).to_string());
    output.push((phi_count).to_string());
    for block in 0..block_count {
        for variable in 0..variable_count {
            address = ((block * 4) + variable);
            if (placement[(address) as usize] == 1) {
                output.push((block).to_string());
                output.push((variable).to_string());
                output.push((phi_version[(address) as usize]).to_string());
                output.push((representatives[(phi_version[(address) as usize]) as usize]).to_string());
            }
        }
    }
    output.push((copy_count).to_string());
    for block in 0..block_count {
        if (reachable[(block) as usize] == 1) {
            for index in 0..instruction_count[(block) as usize] {
                instruction = ((block * 3) + index);
                defined = definitions[(instruction) as usize];
                if (defined >= 0) {
                    if (uses[(instruction) as usize] == (1 << defined)) {
                        output.push((block).to_string());
                        output.push((index).to_string());
                        output.push((instruction_version[(instruction) as usize]).to_string());
                        output.push((representatives[(instruction_version[(instruction) as usize]) as usize]).to_string());
                    }
                }
            }
        }
    }
    output.push((survivor_count).to_string());
    for block in 0..block_count {
        for variable in 0..variable_count {
            address = ((block * 4) + variable);
            version = phi_version[(address) as usize];
            if ((placement[(address) as usize] == 1) && (representatives[(version) as usize] == version)) {
                predecessor_count = 0;
                for predecessor in 0..block_count {
                    if (reachable[(predecessor) as usize] == 1) {
                        for slot in 0..successor_count[(predecessor) as usize] {
                            if (successors[(((predecessor * 2) + slot)) as usize] == block) {
                                predecessor_count += 1;
                            }
                        }
                    }
                }
                output.push((block).to_string());
                output.push((variable).to_string());
                output.push((version).to_string());
                output.push((predecessor_count).to_string());
                for predecessor in 0..block_count {
                    if (reachable[(predecessor) as usize] == 1) {
                        for slot in 0..successor_count[(predecessor) as usize] {
                            if (successors[(((predecessor * 2) + slot)) as usize] == block) {
                                output.push((predecessor).to_string());
                                output.push((slot).to_string());
                                output.push((representatives[(end_version[(((predecessor * 4) + variable)) as usize]) as usize]).to_string());
                            }
                        }
                    }
                }
            }
        }
    }
    ledger_count = 0;
    for block in 0..block_count {
        if (reachable[(block) as usize] == 1) {
            ledger_count += instruction_count[(block) as usize];
        }
    }
    output.push((ledger_count).to_string());
    for block in 0..block_count {
        if (reachable[(block) as usize] == 1) {
            for index in 0..instruction_count[(block) as usize] {
                instruction = ((block * 3) + index);
                read_count = 0;
                for variable in 0..variable_count {
                    if ((uses[(instruction) as usize] & (1 << variable)) != 0) {
                        read_count += 1;
                    }
                }
                output.push((block).to_string());
                output.push((index).to_string());
                output.push((instruction_version[(instruction) as usize]).to_string());
                output.push((read_count).to_string());
                for variable in 0..variable_count {
                    if ((uses[(instruction) as usize] & (1 << variable)) != 0) {
                        output.push((variable).to_string());
                        output.push((representatives[(read_version[(((instruction * 4) + variable)) as usize]) as usize]).to_string());
                    }
                }
            }
        }
    }
    output.push((888).to_string());
    for variable in 0..variable_count {
        output.push((counters[(variable) as usize]).to_string());
    }
    output.join(" ")
}
