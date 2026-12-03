def solve(line):
    output = []
    def emit(value):
        output.append(str(value))
    tokens = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    width = tokens[0]
    lateness = tokens[1]
    operation_count = tokens[2]
    active = [0] * 32
    event_keys = [0] * 32
    event_times = [0] * 32
    event_values = [0] * 32
    watermarks = [0] * 2
    watermarks[0] = -1000
    watermarks[1] = -1000
    query_count = 0
    cursor = 3
    for operation_index in range(operation_count):
        kind = tokens[cursor]
        side = tokens[cursor + 1]
        identity = tokens[cursor + 2]
        key = tokens[cursor + 3]
        timestamp = tokens[cursor + 4]
        value = tokens[cursor + 5]
        cursor += 6
        slot = side * 16 + identity
        if kind == 0:
            watermarks[side] = max(watermarks[side], timestamp)
            if timestamp >= watermarks[side] - lateness and active[slot] == 0:
                active[slot] = 1
                event_keys[slot] = key
                event_times[slot] = timestamp
                event_values[slot] = value
        elif kind == 1:
            active[slot] = 0
        else:
            query_count += 1
            pair_count = 0
            for left in range(16):
                if active[left] == 1 and timestamp - width < event_times[left] and (event_times[left] <= timestamp):
                    for right in range(16):
                        right_slot = 16 + right
                        if active[right_slot] == 1 and event_keys[left] == event_keys[right_slot]:
                            if timestamp - width < event_times[right_slot] and event_times[right_slot] <= timestamp:
                                pair_count += 1
            emit('Q')
            emit(pair_count)
            for left in range(16):
                if active[left] == 1 and timestamp - width < event_times[left] and (event_times[left] <= timestamp):
                    for right in range(16):
                        right_slot = 16 + right
                        if active[right_slot] == 1 and event_keys[left] == event_keys[right_slot]:
                            if timestamp - width < event_times[right_slot] and event_times[right_slot] <= timestamp:
                                emit(left)
                                emit(right)
                                emit(event_values[left] + event_values[right_slot])
    if query_count == 0:
        emit('EMPTY')
    return " ".join(output)
