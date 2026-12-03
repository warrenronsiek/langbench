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
    if mode != 0:
        emit(-7)
        return " ".join(output)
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
    return " ".join(output)
