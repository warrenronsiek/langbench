def solve(line):
    v14 = []
    def emit(v23):
        v14.append(str(v23))
    v22 = list(map(int, line.split()))
    def quotient(v11, v17):
        return int(v11 / v17)
    v25 = v22[0]
    v10 = v22[1]
    v12 = v22[2]
    v0 = [0] * 32
    v4 = [0] * 32
    v5 = [0] * 32
    v6 = [0] * 32
    v24 = [0] * 2
    v24[0] = -1000
    v24[1] = -1000
    v16 = 0
    v1 = 3
    for v13 in range(v12):
        v9 = v22[v1]
        v19 = v22[v1 + 1]
        v7 = v22[v1 + 2]
        v8 = v22[v1 + 3]
        v21 = v22[v1 + 4]
        v23 = v22[v1 + 5]
        v1 += 6
        v20 = v19 * 16 + v7
        if v9 == 0:
            v24[v19] = max(v24[v19], v21)
            if v21 >= v24[v19] - v10 and v0[v20] == 0:
                v0[v20] = 1
                v4[v20] = v8
                v5[v20] = v21
                v6[v20] = v23
        elif v9 == 1:
            v0[v20] = 0
        else:
            v16 += 1
            v15 = 0
            for v11 in range(16):
                if v0[v11] == 1 and v21 - v25 < v5[v11] and (v5[v11] <= v21):
                    for v17 in range(16):
                        v18 = 16 + v17
                        if v0[v18] == 1 and v4[v11] == v4[v18]:
                            if v21 - v25 < v5[v18] and v5[v18] <= v21:
                                v15 += 1
            emit('Q')
            emit(v15)
            for v11 in range(16):
                if v0[v11] == 1 and v21 - v25 < v5[v11] and (v5[v11] <= v21):
                    for v17 in range(16):
                        v18 = 16 + v17
                        if v0[v18] == 1 and v4[v11] == v4[v18]:
                            if v21 - v25 < v5[v18] and v5[v18] <= v21:
                                emit(v11)
                                emit(v17)
                                emit(v6[v11] + v6[v18])
    if v16 == 0:
        emit('EMPTY')
    return " ".join(v14)
