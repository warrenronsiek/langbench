def solve(line):
    v39 = []
    def emit(value):
        v39.append(str(value))
    v68 = list(map(int, line.split()))
    def quotient(v34, v48):
        return int(v34 / v48)
    v14 = v68[0]
    v41 = v68[1]
    v62 = v68[2]
    v50 = v68[3]
    v8 = v68[4]
    v2 = v41 * v14 * v14
    v22 = [0] * 14
    v0 = [0] * 14
    v69 = [0] * 36
    v52 = [0] * 216
    v53 = [0] * 216
    v51 = [0] * 216
    v55 = [0] * 216
    v70 = [0] * 3
    v66 = [0] * 9
    v9 = 5
    for v61 in range(v62):
        v40 = v68[v9]
        v34 = v68[v9 + 1]
        v48 = v68[v9 + 2]
        v9 += 3
        if v40 >= 0:
            v0[v61] = 1
            v22[v61] = (v40 * v14 + v34) * v14 + v48
    v28 = 0
    for v49 in range(v50):
        v30 = v68[v9]
        v29 = v68[v9 + 1]
        v31 = v68[v9 + 2]
        v4 = v68[v9 + 3]
        v9 += 4
        for v54 in range(v4 * 3):
            v66[v54] = v68[v9 + v54]
        v9 += v4 * 3
        for v26 in range(v14):
            v70[0] = v26
            for v60 in range(v14):
                v70[1] = v60
                for v67 in range(v14):
                    v70[2] = v67
                    v34 = v29
                    v48 = v31
                    if v34 < 0:
                        v34 = v70[-v34 - 1]
                    if v48 < 0:
                        v48 = v70[-v48 - 1]
                    v52[v28] = (v30 * v14 + v34) * v14 + v48
                    v53[v28] = v4
                    for v54 in range(v4):
                        v40 = v66[v54 * 3]
                        v34 = v66[v54 * 3 + 1]
                        v48 = v66[v54 * 3 + 2]
                        if v34 < 0:
                            v34 = v70[-v34 - 1]
                        if v48 < 0:
                            v48 = v70[-v48 - 1]
                        v3 = (v40 * v14 + v34) * v14 + v48
                        if v54 == 0:
                            v51[v28] = v3
                        else:
                            v55[v28] = v3
                    v15 = 0
                    for v16 in range(v28):
                        v19 = 1
                        if v52[v16] != v52[v28]:
                            v19 = 0
                        if v53[v16] != v53[v28]:
                            v19 = 0
                        if v4 >= 1 and v51[v16] != v51[v28]:
                            v19 = 0
                        if v4 == 2 and v55[v16] != v55[v28]:
                            v19 = 0
                        if v19 != 0:
                            v15 = 1
                    if v15 == 0:
                        v28 += 1
    v42 = [0] * 36
    v43 = [0] * 123552
    v13 = [0] * 3432
    v37 = [0] * 3432
    v38 = [0] * 16384
    for v7 in range(v8):
        v33 = v68[v9]
        v9 += 1
        if v33 == 0:
            v61 = v68[v9]
            v40 = v68[v9 + 1]
            v34 = v68[v9 + 2]
            v48 = v68[v9 + 3]
            v9 += 4
            v0[v61] = 1
            v22[v61] = (v40 * v14 + v34) * v14 + v48
            emit('W')
            emit(v61)
        elif v33 == 1:
            v61 = v68[v9]
            v9 += 1
            v0[v61] = 0
            emit('D')
            emit(v61)
        else:
            for v1 in range(v2):
                v69[v1] = 0
            for v61 in range(v62):
                if v0[v61] != 0:
                    v69[v22[v61]] = 1
            v6 = 1
            while v6 != 0:
                v6 = 0
                for v49 in range(v28):
                    v56 = 1
                    if v53[v49] >= 1 and v69[v51[v49]] == 0:
                        v56 = 0
                    if v53[v49] == 2 and v69[v55[v49]] == 0:
                        v56 = 0
                    if v56 != 0 and v69[v52[v49]] == 0:
                        v69[v52[v49]] = 1
                        v6 = 1
            if v33 == 3:
                emit('S')
                v45 = 0
                for v1 in range(v2):
                    v45 += v69[v1]
                emit(v45)
                for v1 in range(v2):
                    if v69[v1] != 0:
                        emit(v1)
            else:
                v40 = v68[v9]
                v34 = v68[v9 + 1]
                v48 = v68[v9 + 2]
                v9 += 3
                v44 = (v40 * v14 + v34) * v14 + v48
                if v33 == 2:
                    emit('A')
                    emit(v69[v44])
                else:
                    for v1 in range(v2):
                        v42[v1] = 0
                    for v61 in range(v62):
                        if v0[v61] != 0:
                            v65 = v22[v61]
                            v5 = 1 << v61
                            v27 = 0
                            for v20 in range(v42[v65]):
                                v21 = v43[v65 * 3432 + v20]
                                if v21 & v5 == v21:
                                    v27 = 1
                            if v27 == 0:
                                v32 = 0
                                for v20 in range(v42[v65]):
                                    v21 = v43[v65 * 3432 + v20]
                                    if v21 & v5 != v5:
                                        v43[v65 * 3432 + v32] = v21
                                        v32 += 1
                                v43[v65 * 3432 + v32] = v5
                                v42[v65] = v32 + 1
                                v6 = 1
                    v6 = 1
                    while v6 != 0:
                        v6 = 0
                        for v49 in range(v28):
                            v65 = v52[v49]
                            if v53[v49] == 0:
                                v5 = 0
                                v27 = 0
                                for v20 in range(v42[v65]):
                                    v21 = v43[v65 * 3432 + v20]
                                    if v21 & v5 == v21:
                                        v27 = 1
                                if v27 == 0:
                                    v32 = 0
                                    for v20 in range(v42[v65]):
                                        v21 = v43[v65 * 3432 + v20]
                                        if v21 & v5 != v5:
                                            v43[v65 * 3432 + v32] = v21
                                            v32 += 1
                                    v43[v65 * 3432 + v32] = v5
                                    v42[v65] = v32 + 1
                                    v6 = 1
                            elif v53[v49] == 1:
                                v23 = v51[v49]
                                v24 = v42[v23]
                                for v25 in range(v24):
                                    v5 = v43[v23 * 3432 + v25]
                                    v27 = 0
                                    for v20 in range(v42[v65]):
                                        v21 = v43[v65 * 3432 + v20]
                                        if v21 & v5 == v21:
                                            v27 = 1
                                    if v27 == 0:
                                        v32 = 0
                                        for v20 in range(v42[v65]):
                                            v21 = v43[v65 * 3432 + v20]
                                            if v21 & v5 != v5:
                                                v43[v65 * 3432 + v32] = v21
                                                v32 += 1
                                        v43[v65 * 3432 + v32] = v5
                                        v42[v65] = v32 + 1
                                        v6 = 1
                            else:
                                v23 = v51[v49]
                                v57 = v55[v49]
                                v24 = v42[v23]
                                v58 = v42[v57]
                                for v25 in range(v24):
                                    for v59 in range(v58):
                                        v5 = v43[v23 * 3432 + v25] | v43[v57 * 3432 + v59]
                                        v27 = 0
                                        for v20 in range(v42[v65]):
                                            v21 = v43[v65 * 3432 + v20]
                                            if v21 & v5 == v21:
                                                v27 = 1
                                        if v27 == 0:
                                            v32 = 0
                                            for v20 in range(v42[v65]):
                                                v21 = v43[v65 * 3432 + v20]
                                                if v21 & v5 != v5:
                                                    v43[v65 * 3432 + v32] = v21
                                                    v32 += 1
                                            v43[v65 * 3432 + v32] = v5
                                            v42[v65] = v32 + 1
                                            v6 = 1
                    if v33 == 4:
                        v46 = v42[v44]
                        for v47 in range(v46):
                            v13[v47] = v43[v44 * 3432 + v47]
                        emit('E')
                    else:
                        v10 = 1
                        v13[0] = 0
                        for v63 in range(v42[v44]):
                            v64 = v43[v44 * 3432 + v63]
                            v36 = 0
                            for v11 in range(v10):
                                v12 = v13[v11]
                                if v12 & v64 != 0:
                                    v5 = v12
                                    v27 = 0
                                    for v20 in range(v36):
                                        v21 = v37[0 + v20]
                                        if v21 & v5 == v21:
                                            v27 = 1
                                    if v27 == 0:
                                        v32 = 0
                                        for v20 in range(v36):
                                            v21 = v37[0 + v20]
                                            if v21 & v5 != v5:
                                                v37[0 + v32] = v21
                                                v32 += 1
                                        v37[0 + v32] = v5
                                        v36 = v32 + 1
                                else:
                                    for v61 in range(v62):
                                        if v64 & 1 << v61 != 0:
                                            v5 = v12 | 1 << v61
                                            v27 = 0
                                            for v20 in range(v36):
                                                v21 = v37[0 + v20]
                                                if v21 & v5 == v21:
                                                    v27 = 1
                                            if v27 == 0:
                                                v32 = 0
                                                for v20 in range(v36):
                                                    v21 = v37[0 + v20]
                                                    if v21 & v5 != v5:
                                                        v37[0 + v32] = v21
                                                        v32 += 1
                                                v37[0 + v32] = v5
                                                v36 = v32 + 1
                            v10 = v36
                            for v11 in range(v10):
                                v13[v11] = v37[v11]
                        v46 = v10
                        emit('B')
                    emit(v44)
                    emit(v46)
                    for v35 in range(1 << v62):
                        v38[v35] = 0
                    for v47 in range(v46):
                        v38[v13[v47]] = 1
                    for v35 in range(1 << v62):
                        if v38[v35] != 0:
                            emit(v35)
    for v1 in range(v2):
        v69[v1] = 0
    for v61 in range(v62):
        if v0[v61] != 0:
            v69[v22[v61]] = 1
    v6 = 1
    while v6 != 0:
        v6 = 0
        for v49 in range(v28):
            v56 = 1
            if v53[v49] >= 1 and v69[v51[v49]] == 0:
                v56 = 0
            if v53[v49] == 2 and v69[v55[v49]] == 0:
                v56 = 0
            if v56 != 0 and v69[v52[v49]] == 0:
                v69[v52[v49]] = 1
                v6 = 1
    emit('F')
    v45 = 0
    for v1 in range(v2):
        v45 += v69[v1]
    emit(v45)
    for v1 in range(v2):
        if v69[v1] != 0:
            emit(v1)
    return " ".join(v39)
