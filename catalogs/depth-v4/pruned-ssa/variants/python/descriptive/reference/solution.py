def solve(line):
    output = []
    def emit(value):
        output.append(str(value))
    tokens = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    mode = tokens[0]
    block_count = tokens[1]
    variable_count = tokens[2]
    successor_count = [0] * 8
    successors = [0] * 16
    instruction_count = [0] * 8
    definitions = [0] * 24
    uses = [0] * 24
    reachable = [0] * 8
    dominators = [0] * 8
    frontiers = [0] * 8
    immediate = [0] * 8
    local_use = [0] * 8
    local_definition = [0] * 8
    live_in = [0] * 8
    live_out = [0] * 8
    cursor = 3
    for block in range(block_count):
        successor_count[block] = tokens[cursor]
        cursor += 1
        for slot in range(successor_count[block]):
            successors[block * 2 + slot] = tokens[cursor]
            cursor += 1
        instruction_count[block] = tokens[cursor]
        cursor += 1
        for index in range(instruction_count[block]):
            defined = tokens[cursor]
            used = tokens[cursor + 1]
            cursor += 2
            definitions[block * 3 + index] = defined
            uses[block * 3 + index] = used
            local_use[block] = local_use[block] | used & ~local_definition[block]
            if defined >= 0:
                local_definition[block] = local_definition[block] | 1 << defined
    reachable[0] = 1
    for iteration in range(block_count):
        for block in range(block_count):
            if reachable[block] == 1:
                for slot in range(successor_count[block]):
                    reachable[successors[block * 2 + slot]] = 1
    reachable_mask = 0
    for block in range(block_count):
        if reachable[block] == 1:
            reachable_mask = reachable_mask | 1 << block
    for block in range(block_count):
        dominators[block] = reachable_mask
        if reachable[block] == 0:
            dominators[block] = 0
    dominators[0] = 1
    changed = 1
    while changed == 1:
        changed = 0
        for block in range(1, block_count):
            if reachable[block] == 1:
                intersection = reachable_mask
                for predecessor in range(block_count):
                    if reachable[predecessor] == 1:
                        for slot in range(successor_count[predecessor]):
                            if successors[predecessor * 2 + slot] == block:
                                intersection = intersection & dominators[predecessor]
                updated = intersection | 1 << block
                if updated != dominators[block]:
                    dominators[block] = updated
                    changed = 1
    for block in range(block_count):
        immediate[block] = -2
        if reachable[block] == 1:
            immediate[block] = -1
            for candidate in range(block_count):
                if candidate != block and dominators[block] & 1 << candidate != 0:
                    deepest = 1
                    for other in range(block_count):
                        if other != block and other != candidate and (dominators[block] & 1 << other != 0) and (dominators[other] & 1 << candidate != 0):
                            deepest = 0
                    if deepest == 1:
                        immediate[block] = candidate
            for target in range(block_count):
                if reachable[target] == 1 and (target == block or dominators[target] & 1 << block == 0):
                    for predecessor in range(block_count):
                        if reachable[predecessor] == 1 and dominators[predecessor] & 1 << block != 0:
                            for slot in range(successor_count[predecessor]):
                                if successors[predecessor * 2 + slot] == target:
                                    frontiers[block] = frontiers[block] | 1 << target
    changed = 1
    while changed == 1:
        changed = 0
        for block in range(block_count):
            if reachable[block] == 1:
                outgoing = 0
                for slot in range(successor_count[block]):
                    outgoing = outgoing | live_in[successors[block * 2 + slot]]
                incoming = local_use[block] | outgoing & ~local_definition[block]
                if incoming != live_in[block] or outgoing != live_out[block]:
                    changed = 1
                    live_in[block] = incoming
                    live_out[block] = outgoing
    emit(block_count)
    emit(reachable_mask)
    for block in range(block_count):
        emit(block)
        emit(immediate[block])
        emit(dominators[block])
        emit(frontiers[block])
        emit(live_in[block])
        emit(live_out[block])
    if mode == 0:
        return " ".join(output)
    placement = [0] * 32
    phi_version = [0] * 32
    end_version = [0] * 32
    counters = [0] * 4
    instruction_version = [0] * 24
    read_version = [0] * 96
    visited = [0] * 8
    representatives = [0] * 512
    is_phi = [0] * 512
    connections = [0] * 1024
    for reference in range(512):
        representatives[reference] = reference
    for variable in range(variable_count):
        defining = 1
        for block in range(block_count):
            if reachable[block] == 1 and local_definition[block] & 1 << variable != 0:
                defining = defining | 1 << block
        changed = 1
        while changed == 1:
            changed = 0
            for block in range(block_count):
                if defining & 1 << block != 0:
                    for target in range(block_count):
                        address = target * 4 + variable
                        if frontiers[block] & 1 << target != 0 and live_in[target] & 1 << variable != 0 and (placement[address] == 0):
                            placement[address] = 1
                            defining = defining | 1 << target
                            changed = 1
    block = 0
    while block >= 0:
        if visited[block] == 0:
            visited[block] = 1
            for variable in range(variable_count):
                address = block * 4 + variable
                value = variable * 128
                if immediate[block] >= 0:
                    value = end_version[immediate[block] * 4 + variable]
                if placement[address] == 1:
                    counters[variable] += 1
                    value = variable * 128 + counters[variable]
                    phi_version[address] = value
                    is_phi[value] = 1
                end_version[address] = value
            for index in range(instruction_count[block]):
                instruction = block * 3 + index
                for variable in range(variable_count):
                    read_version[instruction * 4 + variable] = end_version[block * 4 + variable]
                defined = definitions[instruction]
                instruction_version[instruction] = -1
                if defined >= 0:
                    counters[defined] += 1
                    value = defined * 128 + counters[defined]
                    instruction_version[instruction] = value
                    end_version[block * 4 + defined] = value
        child = -1
        for candidate in range(block_count):
            if immediate[candidate] == block and visited[candidate] == 0 and (child == -1):
                child = candidate
        if child >= 0:
            block = child
        else:
            block = immediate[block]
    copy_count = 0
    for block in range(block_count):
        if reachable[block] == 1:
            for index in range(instruction_count[block]):
                instruction = block * 3 + index
                defined = definitions[instruction]
                if defined >= 0:
                    if uses[instruction] == 1 << defined:
                        copy_count += 1
                        representatives[instruction_version[instruction]] = read_version[instruction * 4 + defined]
    for iteration in range(32):
        for reference in range(512):
            representatives[reference] = representatives[representatives[reference]]
    changed = 1
    while changed == 1:
        changed = 0
        for address in range(1024):
            connections[address] = 0
        for block in range(block_count):
            for variable in range(variable_count):
                address = block * 4 + variable
                version = phi_version[address]
                if placement[address] == 1 and representatives[version] == version:
                    connections[address * 32 + address] = 1
                    for predecessor in range(block_count):
                        if reachable[predecessor] == 1:
                            for slot in range(successor_count[predecessor]):
                                if successors[predecessor * 2 + slot] == block:
                                    value = end_version[predecessor * 4 + variable]
                                    value = representatives[value]
                                    for other in range(block_count):
                                        other_address = other * 4 + variable
                                        if placement[other_address] == 1 and phi_version[other_address] == value and (representatives[value] == value):
                                            connections[address * 32 + other_address] = 1
        for pivot in range(32):
            for left in range(32):
                if connections[left * 32 + pivot] == 1:
                    for right in range(32):
                        if connections[pivot * 32 + right] == 1:
                            connections[left * 32 + right] = 1
        for block in range(block_count):
            for variable in range(variable_count):
                address = block * 4 + variable
                version = phi_version[address]
                if placement[address] == 1 and representatives[version] == version:
                    external = -1
                    multiple = 0
                    for member in range(block_count):
                        member_address = member * 4 + variable
                        if connections[address * 32 + member_address] == 1 and connections[member_address * 32 + address] == 1:
                            for predecessor in range(block_count):
                                if reachable[predecessor] == 1:
                                    for slot in range(successor_count[predecessor]):
                                        if successors[predecessor * 2 + slot] == member:
                                            value = representatives[end_version[predecessor * 4 + variable]]
                                            inside = 0
                                            for other in range(block_count):
                                                other_address = other * 4 + variable
                                                if placement[other_address] == 1 and phi_version[other_address] == value and (connections[address * 32 + other_address] == 1) and (connections[other_address * 32 + address] == 1):
                                                    inside = 1
                                            if inside == 0:
                                                if external == -1:
                                                    external = value
                                                elif external != value:
                                                    multiple = 1
                    if external >= 0 and multiple == 0:
                        for member in range(block_count):
                            member_address = member * 4 + variable
                            if connections[address * 32 + member_address] == 1 and connections[member_address * 32 + address] == 1:
                                representatives[phi_version[member_address]] = external
                        changed = 1
        for iteration in range(32):
            for reference in range(512):
                representatives[reference] = representatives[representatives[reference]]
    phi_count = 0
    survivor_count = 0
    for address in range(32):
        if placement[address] == 1:
            phi_count += 1
            if representatives[phi_version[address]] == phi_version[address]:
                survivor_count += 1
    emit(777)
    emit(phi_count)
    for block in range(block_count):
        for variable in range(variable_count):
            address = block * 4 + variable
            if placement[address] == 1:
                emit(block)
                emit(variable)
                emit(phi_version[address])
                emit(representatives[phi_version[address]])
    emit(copy_count)
    for block in range(block_count):
        if reachable[block] == 1:
            for index in range(instruction_count[block]):
                instruction = block * 3 + index
                defined = definitions[instruction]
                if defined >= 0:
                    if uses[instruction] == 1 << defined:
                        emit(block)
                        emit(index)
                        emit(instruction_version[instruction])
                        emit(representatives[instruction_version[instruction]])
    emit(survivor_count)
    for block in range(block_count):
        for variable in range(variable_count):
            address = block * 4 + variable
            version = phi_version[address]
            if placement[address] == 1 and representatives[version] == version:
                predecessor_count = 0
                for predecessor in range(block_count):
                    if reachable[predecessor] == 1:
                        for slot in range(successor_count[predecessor]):
                            if successors[predecessor * 2 + slot] == block:
                                predecessor_count += 1
                emit(block)
                emit(variable)
                emit(version)
                emit(predecessor_count)
                for predecessor in range(block_count):
                    if reachable[predecessor] == 1:
                        for slot in range(successor_count[predecessor]):
                            if successors[predecessor * 2 + slot] == block:
                                emit(predecessor)
                                emit(slot)
                                emit(representatives[end_version[predecessor * 4 + variable]])
    ledger_count = 0
    for block in range(block_count):
        if reachable[block] == 1:
            ledger_count += instruction_count[block]
    emit(ledger_count)
    for block in range(block_count):
        if reachable[block] == 1:
            for index in range(instruction_count[block]):
                instruction = block * 3 + index
                read_count = 0
                for variable in range(variable_count):
                    if uses[instruction] & 1 << variable != 0:
                        read_count += 1
                emit(block)
                emit(index)
                emit(instruction_version[instruction])
                emit(read_count)
                for variable in range(variable_count):
                    if uses[instruction] & 1 << variable != 0:
                        emit(variable)
                        emit(representatives[read_version[instruction * 4 + variable]])
    emit(888)
    for variable in range(variable_count):
        emit(counters[variable])
    return " ".join(output)
