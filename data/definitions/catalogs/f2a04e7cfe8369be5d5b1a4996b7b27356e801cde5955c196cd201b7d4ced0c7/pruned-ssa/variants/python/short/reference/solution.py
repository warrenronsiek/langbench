def solve(line):
    v43 = []
    def emit(v66):
        v43.append(str(v66))
    v62 = list(map(int, line.split()))
    def quotient(v31, v56):
        return int(v31 / v56)
    v38 = v62[0]
    v2 = v62[1]
    v68 = v62[2]
    v58 = [0] * 8
    v59 = [0] * 16
    v25 = [0] * 8
    v13 = [0] * 24
    v65 = [0] * 24
    v50 = [0] * 8
    v14 = [0] * 8
    v19 = [0] * 8
    v20 = [0] * 8
    v35 = [0] * 8
    v34 = [0] * 8
    v32 = [0] * 8
    v33 = [0] * 8
    v9 = 3
    for v1 in range(v2):
        v58[v1] = v62[v9]
        v9 += 1
        for v57 in range(v58[v1]):
            v59[v1 * 2 + v57] = v62[v9]
            v9 += 1
        v25[v1] = v62[v9]
        v9 += 1
        for v22 in range(v25[v1]):
            v11 = v62[v9]
            v64 = v62[v9 + 1]
            v9 += 2
            v13[v1 * 3 + v22] = v11
            v65[v1 * 3 + v22] = v64
            v35[v1] = v35[v1] | v64 & ~v34[v1]
            if v11 >= 0:
                v34[v1] = v34[v1] | 1 << v11
    v50[0] = 1
    for v29 in range(v2):
        for v1 in range(v2):
            if v50[v1] == 1:
                for v57 in range(v58[v1]):
                    v50[v59[v1 * 2 + v57]] = 1
    v51 = 0
    for v1 in range(v2):
        if v50[v1] == 1:
            v51 = v51 | 1 << v1
    for v1 in range(v2):
        v14[v1] = v51
        if v50[v1] == 0:
            v14[v1] = 0
    v14[0] = 1
    v4 = 1
    while v4 == 1:
        v4 = 0
        for v1 in range(1, v2):
            if v50[v1] == 1:
                v27 = v51
                for v48 in range(v2):
                    if v50[v48] == 1:
                        for v57 in range(v58[v48]):
                            if v59[v48 * 2 + v57] == v1:
                                v27 = v27 & v14[v48]
                v63 = v27 | 1 << v1
                if v63 != v14[v1]:
                    v14[v1] = v63
                    v4 = 1
    for v1 in range(v2):
        v20[v1] = -2
        if v50[v1] == 1:
            v20[v1] = -1
            for v3 in range(v2):
                if v3 != v1 and v14[v1] & 1 << v3 != 0:
                    v10 = 1
                    for v40 in range(v2):
                        if v40 != v1 and v40 != v3 and (v14[v1] & 1 << v40 != 0) and (v14[v40] & 1 << v3 != 0):
                            v10 = 0
                    if v10 == 1:
                        v20[v1] = v3
            for v61 in range(v2):
                if v50[v61] == 1 and (v61 == v1 or v14[v61] & 1 << v1 == 0):
                    for v48 in range(v2):
                        if v50[v48] == 1 and v14[v48] & 1 << v1 != 0:
                            for v57 in range(v58[v48]):
                                if v59[v48 * 2 + v57] == v61:
                                    v19[v1] = v19[v1] | 1 << v61
    v4 = 1
    while v4 == 1:
        v4 = 0
        for v1 in range(v2):
            if v50[v1] == 1:
                v42 = 0
                for v57 in range(v58[v1]):
                    v42 = v42 | v32[v59[v1 * 2 + v57]]
                v21 = v35[v1] | v42 & ~v34[v1]
                if v21 != v32[v1] or v42 != v33[v1]:
                    v4 = 1
                    v32[v1] = v21
                    v33[v1] = v42
    emit(v2)
    emit(v51)
    for v1 in range(v2):
        emit(v1)
        emit(v20[v1])
        emit(v14[v1])
        emit(v19[v1])
        emit(v32[v1])
        emit(v33[v1])
    if v38 == 0:
        return " ".join(v43)
    v47 = [0] * 32
    v45 = [0] * 32
    v17 = [0] * 32
    v8 = [0] * 4
    v26 = [0] * 24
    v53 = [0] * 96
    v70 = [0] * 8
    v55 = [0] * 512
    v28 = [0] * 512
    v6 = [0] * 1024
    for v54 in range(512):
        v55[v54] = v54
    for v67 in range(v68):
        v12 = 1
        for v1 in range(v2):
            if v50[v1] == 1 and v34[v1] & 1 << v67 != 0:
                v12 = v12 | 1 << v1
        v4 = 1
        while v4 == 1:
            v4 = 0
            for v1 in range(v2):
                if v12 & 1 << v1 != 0:
                    for v61 in range(v2):
                        v0 = v61 * 4 + v67
                        if v19[v1] & 1 << v61 != 0 and v32[v61] & 1 << v67 != 0 and (v47[v0] == 0):
                            v47[v0] = 1
                            v12 = v12 | 1 << v61
                            v4 = 1
    v1 = 0
    while v1 >= 0:
        if v70[v1] == 0:
            v70[v1] = 1
            for v67 in range(v68):
                v0 = v1 * 4 + v67
                v66 = v67 * 128
                if v20[v1] >= 0:
                    v66 = v17[v20[v1] * 4 + v67]
                if v47[v0] == 1:
                    v8[v67] += 1
                    v66 = v67 * 128 + v8[v67]
                    v45[v0] = v66
                    v28[v66] = 1
                v17[v0] = v66
            for v22 in range(v25[v1]):
                v24 = v1 * 3 + v22
                for v67 in range(v68):
                    v53[v24 * 4 + v67] = v17[v1 * 4 + v67]
                v11 = v13[v24]
                v26[v24] = -1
                if v11 >= 0:
                    v8[v11] += 1
                    v66 = v11 * 128 + v8[v11]
                    v26[v24] = v66
                    v17[v1 * 4 + v11] = v66
        v5 = -1
        for v3 in range(v2):
            if v20[v3] == v1 and v70[v3] == 0 and (v5 == -1):
                v5 = v3
        if v5 >= 0:
            v1 = v5
        else:
            v1 = v20[v1]
    v7 = 0
    for v1 in range(v2):
        if v50[v1] == 1:
            for v22 in range(v25[v1]):
                v24 = v1 * 3 + v22
                v11 = v13[v24]
                if v11 >= 0:
                    if v65[v24] == 1 << v11:
                        v7 += 1
                        v55[v26[v24]] = v53[v24 * 4 + v11]
    for v29 in range(32):
        for v54 in range(512):
            v55[v54] = v55[v55[v54]]
    v4 = 1
    while v4 == 1:
        v4 = 0
        for v0 in range(1024):
            v6[v0] = 0
        for v1 in range(v2):
            for v67 in range(v68):
                v0 = v1 * 4 + v67
                v69 = v45[v0]
                if v47[v0] == 1 and v55[v69] == v69:
                    v6[v0 * 32 + v0] = 1
                    for v48 in range(v2):
                        if v50[v48] == 1:
                            for v57 in range(v58[v48]):
                                if v59[v48 * 2 + v57] == v1:
                                    v66 = v17[v48 * 4 + v67]
                                    v66 = v55[v66]
                                    for v40 in range(v2):
                                        v41 = v40 * 4 + v67
                                        if v47[v41] == 1 and v45[v41] == v66 and (v55[v66] == v66):
                                            v6[v0 * 32 + v41] = 1
        for v46 in range(32):
            for v31 in range(32):
                if v6[v31 * 32 + v46] == 1:
                    for v56 in range(32):
                        if v6[v46 * 32 + v56] == 1:
                            v6[v31 * 32 + v56] = 1
        for v1 in range(v2):
            for v67 in range(v68):
                v0 = v1 * 4 + v67
                v69 = v45[v0]
                if v47[v0] == 1 and v55[v69] == v69:
                    v18 = -1
                    v39 = 0
                    for v36 in range(v2):
                        v37 = v36 * 4 + v67
                        if v6[v0 * 32 + v37] == 1 and v6[v37 * 32 + v0] == 1:
                            for v48 in range(v2):
                                if v50[v48] == 1:
                                    for v57 in range(v58[v48]):
                                        if v59[v48 * 2 + v57] == v36:
                                            v66 = v55[v17[v48 * 4 + v67]]
                                            v23 = 0
                                            for v40 in range(v2):
                                                v41 = v40 * 4 + v67
                                                if v47[v41] == 1 and v45[v41] == v66 and (v6[v0 * 32 + v41] == 1) and (v6[v41 * 32 + v0] == 1):
                                                    v23 = 1
                                            if v23 == 0:
                                                if v18 == -1:
                                                    v18 = v66
                                                elif v18 != v66:
                                                    v39 = 1
                    if v18 >= 0 and v39 == 0:
                        for v36 in range(v2):
                            v37 = v36 * 4 + v67
                            if v6[v0 * 32 + v37] == 1 and v6[v37 * 32 + v0] == 1:
                                v55[v45[v37]] = v18
                        v4 = 1
        for v29 in range(32):
            for v54 in range(512):
                v55[v54] = v55[v55[v54]]
    v44 = 0
    v60 = 0
    for v0 in range(32):
        if v47[v0] == 1:
            v44 += 1
            if v55[v45[v0]] == v45[v0]:
                v60 += 1
    emit(777)
    emit(v44)
    for v1 in range(v2):
        for v67 in range(v68):
            v0 = v1 * 4 + v67
            if v47[v0] == 1:
                emit(v1)
                emit(v67)
                emit(v45[v0])
                emit(v55[v45[v0]])
    emit(v7)
    for v1 in range(v2):
        if v50[v1] == 1:
            for v22 in range(v25[v1]):
                v24 = v1 * 3 + v22
                v11 = v13[v24]
                if v11 >= 0:
                    if v65[v24] == 1 << v11:
                        emit(v1)
                        emit(v22)
                        emit(v26[v24])
                        emit(v55[v26[v24]])
    emit(v60)
    for v1 in range(v2):
        for v67 in range(v68):
            v0 = v1 * 4 + v67
            v69 = v45[v0]
            if v47[v0] == 1 and v55[v69] == v69:
                v49 = 0
                for v48 in range(v2):
                    if v50[v48] == 1:
                        for v57 in range(v58[v48]):
                            if v59[v48 * 2 + v57] == v1:
                                v49 += 1
                emit(v1)
                emit(v67)
                emit(v69)
                emit(v49)
                for v48 in range(v2):
                    if v50[v48] == 1:
                        for v57 in range(v58[v48]):
                            if v59[v48 * 2 + v57] == v1:
                                emit(v48)
                                emit(v57)
                                emit(v55[v17[v48 * 4 + v67]])
    v30 = 0
    for v1 in range(v2):
        if v50[v1] == 1:
            v30 += v25[v1]
    emit(v30)
    for v1 in range(v2):
        if v50[v1] == 1:
            for v22 in range(v25[v1]):
                v24 = v1 * 3 + v22
                v52 = 0
                for v67 in range(v68):
                    if v65[v24] & 1 << v67 != 0:
                        v52 += 1
                emit(v1)
                emit(v22)
                emit(v26[v24])
                emit(v52)
                for v67 in range(v68):
                    if v65[v24] & 1 << v67 != 0:
                        emit(v67)
                        emit(v55[v53[v24 * 4 + v67]])
    emit(888)
    for v67 in range(v68):
        emit(v8[v67])
    return " ".join(v43)
