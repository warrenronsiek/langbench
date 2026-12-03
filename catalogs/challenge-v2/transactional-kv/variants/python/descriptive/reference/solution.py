def solve(line):
    output = []
    def emit(value):
        output.append(str(value))
    tokens = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    key_count = tokens[0]
    operation_count = tokens[1]
    committed = [0] * 8
    versions = [0] * 8
    base_versions = [0] * 8
    views = [0] * 32
    reads = [0] * 32
    writes = [0] * 32
    saved_values = [0] * 128
    saved_reads = [0] * 128
    saved_writes = [0] * 128
    save_orders = [0] * 16
    save_clocks = [0] * 4
    for key in range(key_count):
        committed[key] = tokens[2 + key]
    depth = 0
    cursor = 2 + key_count
    for operation_index in range(operation_count):
        kind = tokens[cursor]
        argument = tokens[cursor + 1]
        value = tokens[cursor + 2]
        cursor += 3
        frame = depth - 1
        if kind == 0:
            emit('G')
            if depth == 0:
                emit(committed[argument])
            else:
                reads[frame * 8 + argument] = 1
                emit(views[frame * 8 + argument])
        elif kind == 1:
            if depth == 0:
                committed[argument] = value
                versions[argument] += 1
            else:
                views[frame * 8 + argument] = value
                writes[frame * 8 + argument] = 1
            emit('W')
        elif kind == 2:
            if depth == 4:
                emit('LIMIT')
            else:
                for key in range(key_count):
                    destination = depth * 8 + key
                    if depth == 0:
                        views[destination] = committed[key]
                        base_versions[key] = versions[key]
                    else:
                        views[destination] = views[frame * 8 + key]
                    reads[destination] = 0
                    writes[destination] = 0
                for name in range(4):
                    save_orders[depth * 4 + name] = 0
                save_clocks[depth] = 0
                depth += 1
                emit('B')
        elif kind == 3:
            if depth == 0:
                emit('NONE')
            elif depth > 1:
                for key in range(key_count):
                    child = frame * 8 + key
                    parent = (frame - 1) * 8 + key
                    views[parent] = views[child]
                    reads[parent] = max(reads[parent], reads[child])
                    writes[parent] = max(writes[parent], writes[child])
                depth -= 1
                emit('C')
            else:
                conflict = 0
                for key in range(key_count):
                    if reads[key] + writes[key] > 0 and versions[key] != base_versions[key]:
                        conflict = 1
                if conflict == 1:
                    emit('CONFLICT')
                else:
                    for key in range(key_count):
                        if writes[key] == 1:
                            committed[key] = views[key]
                            versions[key] += 1
                    emit('C')
                depth = 0
        elif kind == 4:
            if depth == 0:
                emit('NONE')
            else:
                depth -= 1
                emit('R')
        elif kind == 5:
            if depth == 0:
                emit('NONE')
            else:
                slot = frame * 4 + argument
                save_clocks[frame] += 1
                save_orders[slot] = save_clocks[frame]
                for key in range(key_count):
                    destination = slot * 8 + key
                    source = frame * 8 + key
                    saved_values[destination] = views[source]
                    saved_reads[destination] = reads[source]
                    saved_writes[destination] = writes[source]
                emit('S')
        elif kind == 6:
            if depth == 0:
                emit('NONE')
            else:
                slot = frame * 4 + argument
                if save_orders[slot] == 0:
                    emit('MISS')
                else:
                    order = save_orders[slot]
                    for key in range(key_count):
                        destination = frame * 8 + key
                        source = slot * 8 + key
                        views[destination] = saved_values[source]
                        reads[destination] = saved_reads[source]
                        writes[destination] = saved_writes[source]
                    for name in range(4):
                        if save_orders[frame * 4 + name] > order:
                            save_orders[frame * 4 + name] = 0
                    emit('R')
        elif kind == 7:
            committed[argument] = value
            versions[argument] += 1
            emit('W')
    emit('|')
    for key in range(key_count):
        emit(committed[key])
    return " ".join(output)
