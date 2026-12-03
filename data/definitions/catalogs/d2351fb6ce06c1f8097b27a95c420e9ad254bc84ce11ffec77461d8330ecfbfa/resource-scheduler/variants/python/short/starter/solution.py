def solve(line):
    v15 = []
    def emit(value):
        v15.append(str(value))
    v23 = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    v10 = v23[0]
    v4 = v23[4]
    v2 = [0] * 8
    v8 = [0] * 8
    v1 = [0] * 64
    v20 = [0] * 8
    v13 = [0] * 8
    v14 = [0] * 8
    v12 = [0] * 8
    v0 = 5
    for v9 in range(v10):
        v2[v9] = v23[v0]
        v8[v9] = v23[v0 + 3]
        v0 += 4
    for v3 in range(v4):
        v1[v23[v0] * 8 + v23[v0 + 1]] = 1
        v0 += 2
    v22 = 0
    v11 = 0
    for v21 in range(v10):
        for v17 in range(v10):
            for v9 in range(v10):
                if v20[v9] == 0:
                    for v16 in range(v10):
                        if v1[v16 * 8 + v9] == 1 and v20[v16] >= 3:
                            v20[v9] = 4
        v19 = -1
        for v9 in range(v10):
            if v20[v9] == 0:
                v18 = 1
                for v16 in range(v10):
                    if v1[v16 * 8 + v9] == 1 and v20[v16] != 2:
                        v18 = 0
                if v18 == 1 and v19 == -1:
                    v19 = v9
        if v19 == -1:
            break
        v13[v11] = v19
        v14[v11] = v22
        v22 += v2[v19]
        v12[v11] = v22
        v11 += 1
        if v8[v19] > 0:
            v20[v19] = 3
        else:
            v20[v19] = 2
    emit('L')
    emit(v11)
    for v7 in range(v11):
        v9 = v13[v7]
        emit(v9)
        emit(v14[v7])
        emit(v12[v7])
        if v20[v9] == 2:
            emit('S')
        else:
            emit('F')
    emit('|')
    emit(v22)
    emit('|')
    for v9 in range(v10):
        if v20[v9] == 2:
            emit('S')
            emit(1)
        elif v20[v9] == 3:
            emit('F')
            emit(1)
        else:
            emit('B')
            emit(0)
    return " ".join(v15)
