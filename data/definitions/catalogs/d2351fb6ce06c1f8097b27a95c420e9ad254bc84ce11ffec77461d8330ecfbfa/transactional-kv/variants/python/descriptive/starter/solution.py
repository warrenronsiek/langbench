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
    snapshot = [0] * 8
    for key in range(key_count):
        committed[key] = tokens[2 + key]
    active = 0
    cursor = 2 + key_count
    for operation_index in range(operation_count):
        kind = tokens[cursor]
        argument = tokens[cursor + 1]
        value = tokens[cursor + 2]
        cursor += 3
        if kind == 0:
            emit('G')
            if active == 1:
                emit(snapshot[argument])
            else:
                emit(committed[argument])
        elif kind == 1:
            if active == 1:
                snapshot[argument] = value
            else:
                committed[argument] = value
            emit('W')
        elif kind == 2:
            if active == 1:
                emit('BUSY')
            else:
                for key in range(key_count):
                    snapshot[key] = committed[key]
                active = 1
                emit('B')
        elif kind == 3:
            if active == 0:
                emit('NONE')
            else:
                for key in range(key_count):
                    committed[key] = snapshot[key]
                active = 0
                emit('C')
        elif kind == 4:
            if active == 0:
                emit('NONE')
            else:
                active = 0
                emit('R')
        elif kind == 7:
            committed[argument] = value
            emit('W')
        else:
            emit('NONE')
    emit('|')
    for key in range(key_count):
        emit(committed[key])
    return " ".join(output)
