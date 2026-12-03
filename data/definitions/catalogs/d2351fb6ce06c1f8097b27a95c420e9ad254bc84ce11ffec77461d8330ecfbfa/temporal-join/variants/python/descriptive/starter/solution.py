def solve(line):
    output = []
    def emit(value):
        output.append(str(value))
    tokens = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    operation_count = tokens[2]
    active = [0] * 32
    event_keys = [0] * 32
    event_values = [0] * 32
    query_count = 0
    cursor = 3
    for operation_index in range(operation_count):
        kind = tokens[cursor]
        side = tokens[cursor + 1]
        identity = tokens[cursor + 2]
        key = tokens[cursor + 3]
        value = tokens[cursor + 5]
        cursor += 6
        slot = side * 16 + identity
        if kind == 0 and active[slot] == 0:
            active[slot] = 1
            event_keys[slot] = key
            event_values[slot] = value
        elif kind == 2:
            query_count += 1
            pair_count = 0
            for left in range(16):
                for right in range(16):
                    if active[left] == 1 and active[16 + right] == 1 and (event_keys[left] == event_keys[16 + right]):
                        pair_count += 1
            emit('Q')
            emit(pair_count)
            for left in range(16):
                for right in range(16):
                    if active[left] == 1 and active[16 + right] == 1 and (event_keys[left] == event_keys[16 + right]):
                        emit(left)
                        emit(right)
                        emit(event_values[left] + event_values[16 + right])
    if query_count == 0:
        emit('EMPTY')
    return " ".join(output)
