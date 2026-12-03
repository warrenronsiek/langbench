def solve(line):
    v29 = []
    def emit(value):
        v29.append(str(value))
    v42 = list(map(int, line.split()))
    def quotient(v20, v36):
        return int(v20 / v36)
    v7 = v42[0]
    v27 = v42[1]
    v8 = [0] * 6
    v22 = [0] * 6
    v17 = [0] * 6
    v18 = [0] * 96
    v19 = [0] * 6
    v4 = [0] * 6
    v5 = [0] * 6
    v3 = [0] * 6
    v11 = [0] * 6
    v15 = [0] * 6
    v14 = [0] * 6
    v39 = [0] * 32
    v38 = [0] * 32
    for v6 in range(v7):
        v22[v6] = v42[2 + v6]
    v10 = 2 + v7
    for v28 in range(v27):
        v35 = v42[v10]
        v30 = v42[v10 + 1]
        v31 = v10 + 2
        v10 = v31 + v30
        v9 = 0
        if v35 == 0:
            v6 = v42[v31]
            v8[v6] = 0
            v22[v6] = v42[v31 + 1]
            v17[v6] = 0
            v19[v6] += 1
            v9 = 1 << v6
            emit('W')
            emit(v6)
            emit(v19[v6])
        elif v35 == 1:
            v6 = v42[v31]
            v8[v6] = 1
            v17[v6] = v42[v31 + 1]
            for v41 in range(v17[v6]):
                v18[v6 * 16 + v41] = v42[v31 + 2 + v41]
            v19[v6] += 1
            v9 = 1 << v6
            emit('W')
            emit(v6)
            emit(v19[v6])
        elif v35 == 2:
            v33 = v42[v31]
        elif v35 == 3 or v35 == 5:
            v9 = 0
        elif v35 == 4:
            v6 = v42[v31]
            emit('C')
            if v19[v6] == v42[v31 + 1]:
                v8[v6] = 0
                v22[v6] = v42[v31 + 2]
                v17[v6] = 0
                v19[v6] += 1
                v9 = 1 << v6
                emit(1)
            else:
                emit(0)
            emit(v19[v6])
        else:
            emit('U')
            emit(v35)
        for v6 in range(v7):
            v11[v6] = 1 << v6
            if v8[v6] == 1:
                for v41 in range(v17[v6]):
                    v40 = v18[v6 * 16 + v41]
                    if v40 >= 100 and v40 < 100 + v7:
                        v11[v6] |= 1 << v40 - 100
        for v32 in range(v7):
            for v6 in range(v7):
                if v11[v6] & 1 << v32 != 0:
                    v11[v6] |= v11[v32]
        if v35 == 2:
            for v6 in range(v7):
                v14[v6] = 0
                v15[v6] = 0
                if v8[v6] == 0:
                    v14[v6] = 1
                    v15[v6] = v22[v6]
            for v16 in range(v7):
                for v6 in range(v7):
                    if v14[v6] != 0:
                        continue
                    v34 = 1
                    for v41 in range(v17[v6]):
                        v40 = v18[v6 * 16 + v41]
                        if v40 >= 100 and v40 < 100 + v7:
                            if v14[v40 - 100] == 0:
                                v34 = 0
                    if v34 == 0:
                        continue
                    v37 = 0
                    v24 = 0
                    for v41 in range(v17[v6]):
                        v40 = v18[v6 * 16 + v41]
                        if v24 != 0:
                            continue
                        if v40 < 100:
                            v39[v37] = v40
                            v38[v37] = 1
                            v37 += 1
                        elif v40 < 200:
                            v39[v37] = v15[v40 - 100]
                            v38[v37] = v14[v40 - 100]
                            v37 += 1
                        else:
                            v2 = 2
                            if v40 == 206 or v40 == 210:
                                v2 = 3
                            if v40 == 209:
                                v2 = 1
                            if v37 < v2:
                                v24 = 1
                                continue
                            v21 = v37 - v2
                            v20 = v39[v21]
                            v36 = v39[v21 + v2 - 1]
                            v0 = 1
                            for v26 in range(v2):
                                if v0 == 1 and v38[v21 + v26] != 1:
                                    v0 = v38[v21 + v26]
                            v1 = 0
                            if v0 == 1:
                                if v40 == 200:
                                    v1 = v20 + v36
                                elif v40 == 201:
                                    v1 = v20 - v36
                                elif v40 == 202:
                                    v1 = v20 * v36
                                elif v40 == 203:
                                    if v36 == 0:
                                        v0 = 2
                                    else:
                                        v1 = quotient(v20, v36)
                                elif v40 == 204:
                                    v1 = min(v20, v36)
                                elif v40 == 205:
                                    v1 = max(v20, v36)
                                elif v40 == 206:
                                    if v20 != 0:
                                        v1 = v39[v21 + 1]
                                    else:
                                        v1 = v36
                                elif v40 == 207:
                                    if v20 == v36:
                                        v1 = 1
                                elif v40 == 208:
                                    if v20 < v36:
                                        v1 = 1
                                elif v40 == 209:
                                    v1 = v20
                                    if v20 < 0:
                                        v1 = -v20
                                elif v40 == 210:
                                    v23 = min(v39[v21 + 1], v36)
                                    v43 = max(v39[v21 + 1], v36)
                                    v1 = max(v23, min(v43, v20))
                                v1 = max(-1000, min(1000, v1))
                            v37 = v21 + 1
                            v39[v21] = v1
                            v38[v21] = v0
                    if v24 != 0 or v37 != 1:
                        v14[v6] = 3
                    else:
                        v14[v6] = v38[0]
                        v15[v6] = v39[0]
            for v6 in range(v7):
                if v14[v6] == 0:
                    v14[v6] = 4
        for v6 in range(v7):
            if v11[v6] & v9 != 0:
                v4[v6] = 0
        if v35 == 2:
            v44 = v4[v33]
            v25 = 0
            if v44 == 0:
                for v6 in range(v7):
                    if v11[v33] & 1 << v6 != 0:
                        if v4[v6] == 0:
                            v25 += 1
                            v4[v6] = 1
                            v3[v6] = v14[v6]
                            v5[v6] = v15[v6]
            emit('E')
            emit(v33)
            emit(v3[v33])
            emit(v5[v33])
            emit(v44)
            emit(v25)
        elif v35 == 3:
            emit('S')
            emit(v7)
            for v6 in range(v7):
                emit(v19[v6])
                emit(v4[v6])
                if v4[v6] != 0:
                    emit(v3[v6])
                    emit(v5[v6])
                else:
                    emit(0)
                    emit(0)
        elif v35 == 5:
            emit('A')
            emit(v7)
            for v6 in range(v7):
                emit(v11[v6])
    emit('F')
    emit(v7)
    for v6 in range(v7):
        emit(v8[v6])
        emit(v17[v6])
        emit(v19[v6])
        emit(v4[v6])
        if v4[v6] != 0:
            emit(v3[v6])
            emit(v5[v6])
        else:
            emit(0)
            emit(0)
        if v8[v6] == 0:
            emit(v22[v6])
        else:
            for v41 in range(v17[v6]):
                emit(v18[v6 * 16 + v41])
    return " ".join(v29)
