def solve(line):
    v35 = list(map(int, line.split()))
    v2 = []
    v2.append(0)
    v27 = v35[0]
    v9 = v35[1]
    v30 = v35[2]
    v14 = v35[3]
    v6 = 4
    v17 = [0] * 36
    v25 = [0] * 6
    v33 = [0] * 12
    v31 = [0] * 12
    v29 = [0] * 12
    v22 = [0] * 12
    v23 = [0] * 60
    v0 = [0] * 12
    v18 = [0] * 6
    v13 = [0] * 12
    v8 = [0] * 49
    for v10 in range(v9):
        v17[v35[v6] * 6 + v35[v6 + 1]] = 1
        v6 += 2
    for v32 in range(v30):
        v33[v32] = v35[v6]
        v31[v32] = v35[v6 + 1]
        v29[v32] = v35[v6 + 2]
        v22[v32] = v35[v6 + 3]
        v0[v32] = 1
        v6 += 4
        for v21 in range(v22[v32]):
            v23[v32 * 5 + v21] = v35[v6]
            v6 += 1
    v24 = 0
    for v15 in range(v14):
        v11 = v35[v6]
        v12 = v35[v6 + 1]
        v26 = v35[v6 + 2]
        v20 = v35[v6 + 3]
        v6 += 4
        for v19 in range(v20):
            v18[v19] = v35[v6]
            v6 += 1
        if v11 == 0:
            v17[v12 * 6 + v26] = 1
        if v11 == 1:
            v17[v12 * 6 + v26] = 0
        if v11 == 2:
            v0[v12] = 1
        if v11 == 3:
            v0[v12] = 0
        if v11 == 4:
            v24 += 1
            for v28 in range(v27):
                v25[v28] = 1 if v28 == v12 else 0
            for v5 in range(v27):
                for v28 in range(v27):
                    for v16 in range(v27):
                        if v25[v28] and v17[v28 * 6 + v16]:
                            v25[v16] = 1
            v1 = 0
            v7 = 0
            v36 = 0
            for v32 in range(v30):
                v13[v32] = 0
                if v0[v32] and v25[v33[v32]] and (v29[v32] == v26 or v29[v32] == 3):
                    for v4 in range(49):
                        v8[v4] = 0
                    v21 = v22[v32]
                    while v21 >= 0:
                        v19 = v20
                        while v19 >= 0:
                            v3 = v21 * 7 + v19
                            if v21 == v22[v32]:
                                v8[v3] = 1 if v19 == v20 else 0
                            else:
                                v34 = v23[v32 * 5 + v21]
                                if v34 == 5:
                                    v8[v3] = 1 if v8[(v21 + 1) * 7 + v19] or (v19 < v20 and v8[v3 + 1]) else 0
                                else:
                                    v8[v3] = 1 if v19 < v20 and (v34 == 4 or v34 == v18[v19]) and v8[(v21 + 1) * 7 + v19 + 1] else 0
                            v19 -= 1
                        v21 -= 1
                    if v8[0]:
                        v13[v32] = 1
                        v36 += 1
                        if v31[v32] == 1:
                            v1 = 1
                        else:
                            v7 = 1
            v2.append(1 if v1 and not v7 else 0)
            v2.append(v36)
            for v32 in range(v30):
                if v13[v32]:
                    v2.append(v32)
    v2[0] = v24
    return ' '.join(map(str, v2))
