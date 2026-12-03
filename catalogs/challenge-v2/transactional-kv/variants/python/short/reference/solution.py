def solve(line):
    v18 = []
    def emit(v29):
        v18.append(str(v29))
    v28 = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    v12 = v28[0]
    v15 = v28[1]
    v3 = [0] * 8
    v30 = [0] * 8
    v1 = [0] * 8
    v31 = [0] * 32
    v20 = [0] * 32
    v32 = [0] * 32
    v24 = [0] * 128
    v23 = [0] * 128
    v25 = [0] * 128
    v22 = [0] * 16
    v21 = [0] * 4
    for v11 in range(v12):
        v3[v11] = v28[2 + v11]
    v6 = 0
    v5 = 2 + v12
    for v16 in range(v15):
        v13 = v28[v5]
        v0 = v28[v5 + 1]
        v29 = v28[v5 + 2]
        v5 += 3
        v10 = v6 - 1
        if v13 == 0:
            emit('G')
            if v6 == 0:
                emit(v3[v0])
            else:
                v20[v10 * 8 + v0] = 1
                emit(v31[v10 * 8 + v0])
        elif v13 == 1:
            if v6 == 0:
                v3[v0] = v29
                v30[v0] += 1
            else:
                v31[v10 * 8 + v0] = v29
                v32[v10 * 8 + v0] = 1
            emit('W')
        elif v13 == 2:
            if v6 == 4:
                emit('LIMIT')
            else:
                for v11 in range(v12):
                    v7 = v6 * 8 + v11
                    if v6 == 0:
                        v31[v7] = v3[v11]
                        v1[v11] = v30[v11]
                    else:
                        v31[v7] = v31[v10 * 8 + v11]
                    v20[v7] = 0
                    v32[v7] = 0
                for v14 in range(4):
                    v22[v6 * 4 + v14] = 0
                v21[v6] = 0
                v6 += 1
                emit('B')
        elif v13 == 3:
            if v6 == 0:
                emit('NONE')
            elif v6 > 1:
                for v11 in range(v12):
                    v2 = v10 * 8 + v11
                    v19 = (v10 - 1) * 8 + v11
                    v31[v19] = v31[v2]
                    v20[v19] = max(v20[v19], v20[v2])
                    v32[v19] = max(v32[v19], v32[v2])
                v6 -= 1
                emit('C')
            else:
                v4 = 0
                for v11 in range(v12):
                    if v20[v11] + v32[v11] > 0 and v30[v11] != v1[v11]:
                        v4 = 1
                if v4 == 1:
                    emit('CONFLICT')
                else:
                    for v11 in range(v12):
                        if v32[v11] == 1:
                            v3[v11] = v31[v11]
                            v30[v11] += 1
                    emit('C')
                v6 = 0
        elif v13 == 4:
            if v6 == 0:
                emit('NONE')
            else:
                v6 -= 1
                emit('R')
        elif v13 == 5:
            if v6 == 0:
                emit('NONE')
            else:
                v26 = v10 * 4 + v0
                v21[v10] += 1
                v22[v26] = v21[v10]
                for v11 in range(v12):
                    v7 = v26 * 8 + v11
                    v27 = v10 * 8 + v11
                    v24[v7] = v31[v27]
                    v23[v7] = v20[v27]
                    v25[v7] = v32[v27]
                emit('S')
        elif v13 == 6:
            if v6 == 0:
                emit('NONE')
            else:
                v26 = v10 * 4 + v0
                if v22[v26] == 0:
                    emit('MISS')
                else:
                    v17 = v22[v26]
                    for v11 in range(v12):
                        v7 = v10 * 8 + v11
                        v27 = v26 * 8 + v11
                        v31[v7] = v24[v27]
                        v20[v7] = v23[v27]
                        v32[v7] = v25[v27]
                    for v14 in range(4):
                        if v22[v10 * 4 + v14] > v17:
                            v22[v10 * 4 + v14] = 0
                    emit('R')
        elif v13 == 7:
            v3[v0] = v29
            v30[v0] += 1
            emit('W')
    emit('|')
    for v11 in range(v12):
        emit(v3[v11])
    return " ".join(v18)
