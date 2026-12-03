def solve(line):
    v13 = []
    def emit(value):
        v13.append(str(value))
    v18 = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    v12 = v18[0]
    v21 = v18[1]
    v2 = v18[2]
    v3 = [0] * 3
    v15 = [0] * 8
    v8 = [0] * 8
    v0 = [0] * 8
    v6 = [0] * 24
    v19 = [0] * 3
    v1 = [0] * 8
    for v20 in range(v21):
        v3[v20] = v18[3 + v20]
    v7 = 3 + v21
    for v11 in range(v12):
        v15[v11] = v18[v7]
        v8[v11] = v18[v7 + 1]
        v0[v11] = v18[v7 + 2]
        v7 += 3
        for v20 in range(v21):
            v6[v11 * 3 + v20] = v18[v7]
            v7 += 1
    v14 = 0
    v5 = 0
    for v11 in range(v12):
        v16 = v21
        v17 = 10000
        for v20 in range(v21):
            if v0[v11] & 1 << v20 != 0 and v19[v20] + v8[v11] <= v3[v20]:
                v4 = v6[v11 * 3 + v20]
                if v5 + v4 <= v2 and v4 < v17:
                    v16 = v20
                    v17 = v4
        v1[v11] = v16
        if v16 < v21:
            v19[v16] += v8[v11]
            v14 += v15[v11]
            v5 += v17
    emit(v14)
    emit(v5)
    emit('|')
    for v11 in range(v12):
        if v1[v11] == v21:
            emit('-')
        else:
            emit(v1[v11])
    return " ".join(v13)
