def solve(line):
    v12 = []
    def emit(v19):
        v12.append(str(v19))
    v18 = list(map(int, line.split()))
    def quotient(v9, v15):
        return int(v9 / v15)
    v10 = v18[2]
    v0 = [0] * 32
    v4 = [0] * 32
    v5 = [0] * 32
    v14 = 0
    v1 = 3
    for v11 in range(v10):
        v8 = v18[v1]
        v16 = v18[v1 + 1]
        v6 = v18[v1 + 2]
        v7 = v18[v1 + 3]
        v19 = v18[v1 + 5]
        v1 += 6
        v17 = v16 * 16 + v6
        if v8 == 0 and v0[v17] == 0:
            v0[v17] = 1
            v4[v17] = v7
            v5[v17] = v19
        elif v8 == 2:
            v14 += 1
            v13 = 0
            for v9 in range(16):
                for v15 in range(16):
                    if v0[v9] == 1 and v0[16 + v15] == 1 and (v4[v9] == v4[16 + v15]):
                        v13 += 1
            emit('Q')
            emit(v13)
            for v9 in range(16):
                for v15 in range(16):
                    if v0[v9] == 1 and v0[16 + v15] == 1 and (v4[v9] == v4[16 + v15]):
                        emit(v9)
                        emit(v15)
                        emit(v5[v9] + v5[16 + v15])
    if v14 == 0:
        emit('EMPTY')
    return " ".join(v12)
