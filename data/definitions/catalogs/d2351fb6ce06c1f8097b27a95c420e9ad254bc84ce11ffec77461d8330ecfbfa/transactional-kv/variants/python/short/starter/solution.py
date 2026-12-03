def solve(line):
    v11 = []
    def emit(v14):
        v11.append(str(v14))
    v13 = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    v7 = v13[0]
    v9 = v13[1]
    v2 = [0] * 8
    v12 = [0] * 8
    for v6 in range(v7):
        v2[v6] = v13[2 + v6]
    v0 = 0
    v3 = 2 + v7
    for v10 in range(v9):
        v8 = v13[v3]
        v1 = v13[v3 + 1]
        v14 = v13[v3 + 2]
        v3 += 3
        if v8 == 0:
            emit('G')
            if v0 == 1:
                emit(v12[v1])
            else:
                emit(v2[v1])
        elif v8 == 1:
            if v0 == 1:
                v12[v1] = v14
            else:
                v2[v1] = v14
            emit('W')
        elif v8 == 2:
            if v0 == 1:
                emit('BUSY')
            else:
                for v6 in range(v7):
                    v12[v6] = v2[v6]
                v0 = 1
                emit('B')
        elif v8 == 3:
            if v0 == 0:
                emit('NONE')
            else:
                for v6 in range(v7):
                    v2[v6] = v12[v6]
                v0 = 0
                emit('C')
        elif v8 == 4:
            if v0 == 0:
                emit('NONE')
            else:
                v0 = 0
                emit('R')
        elif v8 == 7:
            v2[v1] = v14
            emit('W')
        else:
            emit('NONE')
    emit('|')
    for v6 in range(v7):
        emit(v2[v6])
    return " ".join(v11)
