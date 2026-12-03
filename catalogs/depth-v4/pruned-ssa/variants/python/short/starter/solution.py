def solve(line):
    v25 = []
    def emit(value):
        v25.append(str(value))
    v33 = list(map(int, line.split()))
    def quotient(left, right):
        return int(left / right)
    v22 = v33[0]
    v1 = v33[1]
    v37 = v33[2]
    if v22 != 0:
        emit(-7)
        return " ".join(v25)
    v30 = [0] * 8
    v31 = [0] * 16
    v15 = [0] * 8
    v7 = [0] * 24
    v36 = [0] * 24
    v27 = [0] * 8
    v8 = [0] * 8
    v11 = [0] * 8
    v12 = [0] * 8
    v21 = [0] * 8
    v20 = [0] * 8
    v18 = [0] * 8
    v19 = [0] * 8
    v4 = 3
    for v0 in range(v1):
        v30[v0] = v33[v4]
        v4 += 1
        for v29 in range(v30[v0]):
            v31[v0 * 2 + v29] = v33[v4]
            v4 += 1
        v15[v0] = v33[v4]
        v4 += 1
        for v14 in range(v15[v0]):
            v6 = v33[v4]
            v35 = v33[v4 + 1]
            v4 += 2
            v7[v0 * 3 + v14] = v6
            v36[v0 * 3 + v14] = v35
            v21[v0] = v21[v0] | v35 & ~v20[v0]
            if v6 >= 0:
                v20[v0] = v20[v0] | 1 << v6
    v27[0] = 1
    for v17 in range(v1):
        for v0 in range(v1):
            if v27[v0] == 1:
                for v29 in range(v30[v0]):
                    v27[v31[v0 * 2 + v29]] = 1
    v28 = 0
    for v0 in range(v1):
        if v27[v0] == 1:
            v28 = v28 | 1 << v0
    for v0 in range(v1):
        v8[v0] = v28
        if v27[v0] == 0:
            v8[v0] = 0
    v8[0] = 1
    v3 = 1
    while v3 == 1:
        v3 = 0
        for v0 in range(1, v1):
            if v27[v0] == 1:
                v16 = v28
                for v26 in range(v1):
                    if v27[v26] == 1:
                        for v29 in range(v30[v26]):
                            if v31[v26 * 2 + v29] == v0:
                                v16 = v16 & v8[v26]
                v34 = v16 | 1 << v0
                if v34 != v8[v0]:
                    v8[v0] = v34
                    v3 = 1
    for v0 in range(v1):
        v12[v0] = -2
        if v27[v0] == 1:
            v12[v0] = -1
            for v2 in range(v1):
                if v2 != v0 and v8[v0] & 1 << v2 != 0:
                    v5 = 1
                    for v23 in range(v1):
                        if v23 != v0 and v23 != v2 and (v8[v0] & 1 << v23 != 0) and (v8[v23] & 1 << v2 != 0):
                            v5 = 0
                    if v5 == 1:
                        v12[v0] = v2
            for v32 in range(v1):
                if v27[v32] == 1 and (v32 == v0 or v8[v32] & 1 << v0 == 0):
                    for v26 in range(v1):
                        if v27[v26] == 1 and v8[v26] & 1 << v0 != 0:
                            for v29 in range(v30[v26]):
                                if v31[v26 * 2 + v29] == v32:
                                    v11[v0] = v11[v0] | 1 << v32
    v3 = 1
    while v3 == 1:
        v3 = 0
        for v0 in range(v1):
            if v27[v0] == 1:
                v24 = 0
                for v29 in range(v30[v0]):
                    v24 = v24 | v18[v31[v0 * 2 + v29]]
                v13 = v21[v0] | v24 & ~v20[v0]
                if v13 != v18[v0] or v24 != v19[v0]:
                    v3 = 1
                    v18[v0] = v13
                    v19[v0] = v24
    emit(v1)
    emit(v28)
    for v0 in range(v1):
        emit(v0)
        emit(v12[v0])
        emit(v8[v0])
        emit(v11[v0])
        emit(v18[v0])
        emit(v19[v0])
    return " ".join(v25)
