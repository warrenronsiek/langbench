def solve(line):
    v17 = []
    def emit(value):
        v17.append(str(value))
    v22 = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    v16 = v22[0]
    v26 = v22[1]
    v5 = v22[2]
    v7 = [0] * 3
    v21 = [0] * 8
    v12 = [0] * 8
    v0 = [0] * 8
    v10 = [0] * 24
    v23 = [0] * 3
    v1 = [0] * 8
    v2 = [0] * 8
    for v25 in range(v26):
        v7[v25] = v22[3 + v25]
    v11 = 3 + v26
    for v15 in range(v16):
        v21[v15] = v22[v11]
        v12[v15] = v22[v11 + 1]
        v0[v15] = v22[v11 + 2]
        v11 += 3
        for v25 in range(v26):
            v10[v15 * 3 + v25] = v22[v11]
            v11 += 1
    v6 = 1
    for v15 in range(v16):
        v6 *= v26 + 1
    v4 = -1
    v3 = 0
    for v8 in range(v6):
        v18 = v8
        for v19 in range(v16):
            v15 = v16 - v19 - 1
            v1[v15] = v18 % (v26 + 1)
            v18 = v18 // (v26 + 1)
        for v25 in range(v26):
            v23[v25] = 0
        v24 = 1
        v20 = 0
        v9 = 0
        for v15 in range(v16):
            v25 = v1[v15]
            if v25 < v26:
                if v0[v15] & 1 << v25 == 0:
                    v24 = 0
                v23[v25] += v12[v15]
                if v23[v25] > v7[v25]:
                    v24 = 0
                v20 += v21[v15]
                v9 += v10[v15 * 3 + v25]
        if v9 > v5:
            v24 = 0
        if v24 == 1:
            if v20 > v4 or (v20 == v4 and v9 < v3):
                v4 = v20
                v3 = v9
                for v15 in range(v16):
                    v2[v15] = v1[v15]
    emit(v4)
    emit(v3)
    emit('|')
    for v15 in range(v16):
        if v2[v15] == v26:
            emit('-')
        else:
            emit(v2[v15])
    return " ".join(v17)
