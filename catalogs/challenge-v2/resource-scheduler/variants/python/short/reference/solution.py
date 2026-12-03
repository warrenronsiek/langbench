def solve(line):
    v26 = []
    def emit(value):
        v26.append(str(value))
    v34 = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    v19 = v34[0]
    v5 = v34[1]
    v6 = v34[2]
    v1 = v34[3]
    v11 = v34[4]
    v9 = [0] * 8
    v17 = [0] * 8
    v31 = [0] * 8
    v15 = [0] * 8
    v8 = [0] * 64
    v32 = [0] * 8
    v2 = [0] * 8
    v16 = [0] * 8
    v22 = [0] * 24
    v24 = [0] * 24
    v21 = [0] * 24
    v23 = [0] * 24
    v7 = 5
    for v18 in range(v19):
        v9[v18] = v34[v7]
        v17[v18] = v34[v7 + 1]
        v31[v18] = v34[v7 + 2]
        v15[v18] = v34[v7 + 3]
        v7 += 4
    for v10 in range(v11):
        v3 = v34[v7]
        v0 = v34[v7 + 1]
        v8[v3 * 8 + v0] = 1
        v7 += 2
    v30 = v19
    v33 = 0
    v35 = 0
    v36 = 0
    v20 = 0
    while v30 > 0:
        for v18 in range(v19):
            if v32[v18] == 1 and v16[v18] == v33:
                v35 -= v17[v18]
                v36 -= v31[v18]
                if v2[v18] <= v15[v18]:
                    if v2[v18] < v1:
                        v32[v18] = 0
                    else:
                        v32[v18] = 3
                        v30 -= 1
                else:
                    v32[v18] = 2
                    v30 -= 1
        for v28 in range(v19):
            for v18 in range(v19):
                if v32[v18] == 0:
                    v4 = 0
                    for v27 in range(v19):
                        if v8[v27 * 8 + v18] == 1:
                            if v32[v27] == 3 or v32[v27] == 4:
                                v4 = 1
                    if v4 == 1:
                        v32[v18] = 4
                        v30 -= 1
        for v18 in range(v19):
            if v32[v18] == 0:
                v29 = 1
                for v27 in range(v19):
                    if v8[v27 * 8 + v18] == 1 and v32[v27] != 2:
                        v29 = 0
                if v29 == 1 and v35 + v17[v18] <= v5 and (v36 + v31[v18] <= v6):
                    v32[v18] = 1
                    v2[v18] += 1
                    v16[v18] = v33 + v9[v18]
                    v35 += v17[v18]
                    v36 += v31[v18]
                    v22[v20] = v18
                    v24[v20] = v33
                    v21[v20] = v16[v18]
                    if v2[v18] <= v15[v18]:
                        v23[v20] = 0
                    else:
                        v23[v20] = 1
                    v20 += 1
        if v30 == 0:
            break
        v25 = 10000
        for v18 in range(v19):
            if v32[v18] == 1:
                v25 = min(v25, v16[v18])
        v33 = v25
    emit('L')
    emit(v20)
    for v14 in range(v20):
        emit(v22[v14])
        emit(v24[v14])
        emit(v21[v14])
        if v23[v14] == 1:
            emit('S')
        else:
            emit('F')
    emit('|')
    emit(v33)
    emit('|')
    for v18 in range(v19):
        if v32[v18] == 2:
            emit('S')
        elif v32[v18] == 3:
            emit('F')
        else:
            emit('B')
        emit(v2[v18])
    return " ".join(v26)
