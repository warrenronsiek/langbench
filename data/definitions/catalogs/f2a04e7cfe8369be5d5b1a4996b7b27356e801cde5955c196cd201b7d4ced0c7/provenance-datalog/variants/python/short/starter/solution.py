def solve(line):
    v23 = []
    def emit(value):
        v23.append(str(value))
    v42 = list(map(int, line.split()))
    def quotient(v22, v28):
        return int(v22 / v28)
    v9 = v42[0]
    v25 = v42[1]
    v39 = v42[2]
    v30 = v42[3]
    v7 = v42[4]
    v2 = v25 * v9 * v9
    v15 = [0] * 14
    v0 = [0] * 14
    v43 = [0] * 36
    v32 = [0] * 216
    v33 = [0] * 216
    v31 = [0] * 216
    v35 = [0] * 216
    v44 = [0] * 3
    v40 = [0] * 9
    v8 = 5
    for v38 in range(v39):
        v24 = v42[v8]
        v22 = v42[v8 + 1]
        v28 = v42[v8 + 2]
        v8 += 3
        if v24 >= 0:
            v0[v38] = 1
            v15[v38] = (v24 * v9 + v22) * v9 + v28
    v17 = 0
    for v29 in range(v30):
        v19 = v42[v8]
        v18 = v42[v8 + 1]
        v20 = v42[v8 + 2]
        v4 = v42[v8 + 3]
        v8 += 4
        for v34 in range(v4 * 3):
            v40[v34] = v42[v8 + v34]
        v8 += v4 * 3
        for v16 in range(v9):
            v44[0] = v16
            for v37 in range(v9):
                v44[1] = v37
                for v41 in range(v9):
                    v44[2] = v41
                    v22 = v18
                    v28 = v20
                    if v22 < 0:
                        v22 = v44[-v22 - 1]
                    if v28 < 0:
                        v28 = v44[-v28 - 1]
                    v32[v17] = (v19 * v9 + v22) * v9 + v28
                    v33[v17] = v4
                    for v34 in range(v4):
                        v24 = v40[v34 * 3]
                        v22 = v40[v34 * 3 + 1]
                        v28 = v40[v34 * 3 + 2]
                        if v22 < 0:
                            v22 = v44[-v22 - 1]
                        if v28 < 0:
                            v28 = v44[-v28 - 1]
                        v3 = (v24 * v9 + v22) * v9 + v28
                        if v34 == 0:
                            v31[v17] = v3
                        else:
                            v35[v17] = v3
                    v10 = 0
                    for v11 in range(v17):
                        v14 = 1
                        if v32[v11] != v32[v17]:
                            v14 = 0
                        if v33[v11] != v33[v17]:
                            v14 = 0
                        if v4 >= 1 and v31[v11] != v31[v17]:
                            v14 = 0
                        if v4 == 2 and v35[v11] != v35[v17]:
                            v14 = 0
                        if v14 != 0:
                            v10 = 1
                    if v10 == 0:
                        v17 += 1
    for v6 in range(v7):
        v21 = v42[v8]
        v8 += 1
        if v21 == 0:
            v38 = v42[v8]
            v24 = v42[v8 + 1]
            v22 = v42[v8 + 2]
            v28 = v42[v8 + 3]
            v8 += 4
            v0[v38] = 1
            v15[v38] = (v24 * v9 + v22) * v9 + v28
            emit('W')
            emit(v38)
        elif v21 == 1:
            v38 = v42[v8]
            v8 += 1
            v0[v38] = 0
            emit('D')
            emit(v38)
        else:
            for v1 in range(v2):
                v43[v1] = 0
            for v38 in range(v39):
                if v0[v38] != 0:
                    v43[v15[v38]] = 1
            v5 = 1
            while v5 != 0:
                v5 = 0
                for v29 in range(v17):
                    v36 = 1
                    if v33[v29] >= 1 and v43[v31[v29]] == 0:
                        v36 = 0
                    if v33[v29] == 2 and v43[v35[v29]] == 0:
                        v36 = 0
                    if v36 != 0 and v43[v32[v29]] == 0:
                        v43[v32[v29]] = 1
                        v5 = 1
            if v21 == 3:
                emit('S')
                v27 = 0
                for v1 in range(v2):
                    v27 += v43[v1]
                emit(v27)
                for v1 in range(v2):
                    if v43[v1] != 0:
                        emit(v1)
            else:
                v24 = v42[v8]
                v22 = v42[v8 + 1]
                v28 = v42[v8 + 2]
                v8 += 3
                v26 = (v24 * v9 + v22) * v9 + v28
                if v21 == 2:
                    emit('A')
                    emit(v43[v26])
                else:
                    emit('U')
                    emit(v21)
    for v1 in range(v2):
        v43[v1] = 0
    for v38 in range(v39):
        if v0[v38] != 0:
            v43[v15[v38]] = 1
    v5 = 1
    while v5 != 0:
        v5 = 0
        for v29 in range(v17):
            v36 = 1
            if v33[v29] >= 1 and v43[v31[v29]] == 0:
                v36 = 0
            if v33[v29] == 2 and v43[v35[v29]] == 0:
                v36 = 0
            if v36 != 0 and v43[v32[v29]] == 0:
                v43[v32[v29]] = 1
                v5 = 1
    emit('F')
    v27 = 0
    for v1 in range(v2):
        v27 += v43[v1]
    emit(v27)
    for v1 in range(v2):
        if v43[v1] != 0:
            emit(v1)
    return " ".join(v23)
