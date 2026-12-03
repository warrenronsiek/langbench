def solve(line):
    v32 = []
    def emit(value):
        v32.append(str(value))
    v53 = list(map(int, line.split()))
    def quotient(v23, v42):
        return int(v23 / v42)
    v8 = v53[0]
    v30 = v53[1]
    v9 = [0] * 6
    v25 = [0] * 6
    v19 = [0] * 6
    v20 = [0] * 96
    v21 = [0] * 6
    v5 = [0] * 6
    v6 = [0] * 6
    v4 = [0] * 6
    v12 = [0] * 6
    v16 = [0] * 6
    v15 = [0] * 6
    v50 = [0] * 32
    v49 = [0] * 32
    for v7 in range(v8):
        v25[v7] = v53[2 + v7]
    v11 = 2 + v8
    v45 = [0] * 6
    v46 = [0] * 6
    v44 = [0] * 6
    v43 = [0] * 96
    for v31 in range(v30):
        v41 = v53[v11]
        v36 = v53[v11 + 1]
        v37 = v11 + 2
        v11 = v37 + v36
        v10 = 0
        if v41 == 0:
            v7 = v53[v37]
            v9[v7] = 0
            v25[v7] = v53[v37 + 1]
            v19[v7] = 0
            v21[v7] += 1
            v10 = 1 << v7
            emit('W')
            emit(v7)
            emit(v21[v7])
        elif v41 == 1:
            v7 = v53[v37]
            v9[v7] = 1
            v19[v7] = v53[v37 + 1]
            for v52 in range(v19[v7]):
                v20[v7 * 16 + v52] = v53[v37 + 2 + v52]
            v21[v7] += 1
            v10 = 1 << v7
            emit('W')
            emit(v7)
            emit(v21[v7])
        elif v41 == 2:
            v39 = v53[v37]
        elif v41 == 3 or v41 == 5:
            v10 = 0
        elif v41 == 4:
            v7 = v53[v37]
            emit('C')
            if v21[v7] == v53[v37 + 1]:
                v9[v7] = 0
                v25[v7] = v53[v37 + 2]
                v19[v7] = 0
                v21[v7] += 1
                v10 = 1 << v7
                emit(1)
            else:
                emit(0)
            emit(v21[v7])
        elif v41 == 8:
            v35 = 0
            v22 = -1
            for v7 in range(v8):
                v45[v7] = v9[v7]
                v46[v7] = v25[v7]
                v44[v7] = v19[v7]
            for v47 in range(96):
                v43[v47] = v20[v47]
            v33 = v53[v37]
            v34 = v37 + 1
            for v54 in range(v33):
                v55 = v53[v34]
                v7 = v53[v34 + 1]
                v18 = v53[v34 + 2]
                v56 = v53[v34 + 3]
                if v18 != -1 and v18 != v21[v7]:
                    if v22 == -1:
                        v22 = v54
                v9[v7] = v55
                if v55 == 0:
                    v25[v7] = v53[v34 + 4]
                    v19[v7] = 0
                else:
                    v19[v7] = v56
                    for v52 in range(v56):
                        v20[v7 * 16 + v52] = v53[v34 + 4 + v52]
                v10 |= 1 << v7
                v34 += 4 + v56
        else:
            emit('U')
            emit(v41)
        for v7 in range(v8):
            v12[v7] = 1 << v7
            if v9[v7] == 1:
                for v52 in range(v19[v7]):
                    v51 = v20[v7 * 16 + v52]
                    if v51 >= 100 and v51 < 100 + v8:
                        v12[v7] |= 1 << v51 - 100
        for v38 in range(v8):
            for v7 in range(v8):
                if v12[v7] & 1 << v38 != 0:
                    v12[v7] |= v12[v38]
        if v41 == 2 or v41 == 8:
            for v7 in range(v8):
                v15[v7] = 0
                v16[v7] = 0
                if v9[v7] == 0:
                    v15[v7] = 1
                    v16[v7] = v25[v7]
            for v17 in range(v8):
                for v7 in range(v8):
                    if v15[v7] != 0:
                        continue
                    v40 = 1
                    for v52 in range(v19[v7]):
                        v51 = v20[v7 * 16 + v52]
                        if v51 >= 100 and v51 < 100 + v8:
                            if v15[v51 - 100] == 0:
                                v40 = 0
                    if v40 == 0:
                        continue
                    v48 = 0
                    v27 = 0
                    for v52 in range(v19[v7]):
                        v51 = v20[v7 * 16 + v52]
                        if v27 != 0:
                            continue
                        if v51 < 100:
                            v50[v48] = v51
                            v49[v48] = 1
                            v48 += 1
                        elif v51 < 200:
                            v50[v48] = v16[v51 - 100]
                            v49[v48] = v15[v51 - 100]
                            v48 += 1
                        else:
                            v2 = 2
                            if v51 == 206 or v51 == 210:
                                v2 = 3
                            if v51 == 209:
                                v2 = 1
                            if v48 < v2:
                                v27 = 1
                                continue
                            v24 = v48 - v2
                            v23 = v50[v24]
                            v42 = v50[v24 + v2 - 1]
                            v0 = 1
                            for v29 in range(v2):
                                if v0 == 1 and v49[v24 + v29] != 1:
                                    v0 = v49[v24 + v29]
                            v1 = 0
                            if v0 == 1:
                                if v51 == 200:
                                    v1 = v23 + v42
                                elif v51 == 201:
                                    v1 = v23 - v42
                                elif v51 == 202:
                                    v1 = v23 * v42
                                elif v51 == 203:
                                    if v42 == 0:
                                        v0 = 2
                                    else:
                                        v1 = quotient(v23, v42)
                                elif v51 == 204:
                                    v1 = min(v23, v42)
                                elif v51 == 205:
                                    v1 = max(v23, v42)
                                elif v51 == 206:
                                    if v23 != 0:
                                        v1 = v50[v24 + 1]
                                    else:
                                        v1 = v42
                                elif v51 == 207:
                                    if v23 == v42:
                                        v1 = 1
                                elif v51 == 208:
                                    if v23 < v42:
                                        v1 = 1
                                elif v51 == 209:
                                    v1 = v23
                                    if v23 < 0:
                                        v1 = -v23
                                elif v51 == 210:
                                    v26 = min(v50[v24 + 1], v42)
                                    v57 = max(v50[v24 + 1], v42)
                                    v1 = max(v26, min(v57, v23))
                                v1 = max(-1000, min(1000, v1))
                            v48 = v24 + 1
                            v50[v24] = v1
                            v49[v24] = v0
                    if v27 != 0 or v48 != 1:
                        v15[v7] = 3
                    else:
                        v15[v7] = v49[0]
                        v16[v7] = v50[0]
            for v7 in range(v8):
                if v15[v7] == 0:
                    v15[v7] = 4
        if v41 == 8:
            v3 = -1
            for v7 in range(v8):
                if v10 & 1 << v7 != 0 and v15[v7] != 1:
                    if v3 == -1:
                        v3 = v7
            emit('P')
            if v22 != -1:
                v35 = 1
                emit(0)
                emit(1)
                emit(v22)
                emit(0)
            elif v3 != -1:
                v35 = 1
                emit(0)
                emit(2)
                emit(v3)
                emit(v15[v3])
            else:
                emit(1)
                emit(0)
                emit(v10)
                emit(0)
                for v7 in range(v8):
                    if v10 & 1 << v7 != 0:
                        v21[v7] += 1
            if v35 == 1:
                for v7 in range(v8):
                    v9[v7] = v45[v7]
                    v25[v7] = v46[v7]
                    v19[v7] = v44[v7]
                for v47 in range(96):
                    v20[v47] = v43[v47]
                v10 = 0
        for v7 in range(v8):
            v12[v7] = 1 << v7
            if v9[v7] == 1:
                for v52 in range(v19[v7]):
                    v51 = v20[v7 * 16 + v52]
                    if v51 >= 100 and v51 < 100 + v8:
                        v12[v7] |= 1 << v51 - 100
        for v38 in range(v8):
            for v7 in range(v8):
                if v12[v7] & 1 << v38 != 0:
                    v12[v7] |= v12[v38]
        for v7 in range(v8):
            if v12[v7] & v10 != 0:
                v5[v7] = 0
        if v41 == 2:
            v58 = v5[v39]
            v28 = 0
            if v58 == 0:
                for v7 in range(v8):
                    if v12[v39] & 1 << v7 != 0:
                        if v5[v7] == 0:
                            v28 += 1
                            v5[v7] = 1
                            v4[v7] = v15[v7]
                            v6[v7] = v16[v7]
            emit('E')
            emit(v39)
            emit(v4[v39])
            emit(v6[v39])
            emit(v58)
            emit(v28)
        elif v41 == 3:
            emit('S')
            emit(v8)
            for v7 in range(v8):
                emit(v21[v7])
                emit(v5[v7])
                if v5[v7] != 0:
                    emit(v4[v7])
                    emit(v6[v7])
                else:
                    emit(0)
                    emit(0)
        elif v41 == 5:
            emit('A')
            emit(v8)
            for v7 in range(v8):
                emit(v12[v7])
    emit('F')
    emit(v8)
    for v7 in range(v8):
        emit(v9[v7])
        emit(v19[v7])
        emit(v21[v7])
        emit(v5[v7])
        if v5[v7] != 0:
            emit(v4[v7])
            emit(v6[v7])
        else:
            emit(0)
            emit(0)
        if v9[v7] == 0:
            emit(v25[v7])
        else:
            for v52 in range(v19[v7]):
                emit(v20[v7 * 16 + v52])
    return " ".join(v32)
