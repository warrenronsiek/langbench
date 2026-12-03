def solve(line):
    v41 = list(map(int, line.split()))
    v0 = []
    v21 = v41[0]
    v25 = v41[1]
    v29 = v41[2]
    v7 = 3
    v14 = [0] * 6
    v28 = [0] * 6
    v26 = [0] * 6
    v34 = [0] * 30
    v36 = [0] * 30
    v32 = [0] * 30
    v35 = [0] * 30
    v33 = [0] * 30
    v30 = [0] * 30
    v1 = [0] * 6
    v24 = [0] * 6
    v11 = [0] * 36
    v4 = [0] * 6
    v18 = [0] * 6
    for v22 in range(v21):
        v14[v22] = v41[v7]
        v26[v22] = 3
        v7 += 1
    for v27 in range(v25):
        v20 = v41[v7]
        v28[v20] = max(v28[v20], v41[v7 + 1])
        v26[v20] = min(v26[v20], v41[v7 + 2])
        v7 += 3
    for v31 in range(v29):
        v34[v31] = v41[v7]
        v36[v31] = v41[v7 + 1]
        v32[v31] = v41[v7 + 2]
        v35[v31] = v41[v7 + 3]
        v33[v31] = v41[v7 + 4]
        v30[v31] = v41[v7 + 5]
        v7 += 6

    v42 = 1
    for v22 in range(v21):
        if v28[v22] > 0:
            v1[v22] = 1
    for v6 in range(v21):
        for v31 in range(v29):
            if v1[v34[v31]] == 1 and v36[v31] == 1 and v32[v31] == 0:
                v1[v35[v31]] = 1
    for v22 in range(v21):
        if v1[v22] and not (v14[v22] & 1):
            v42 = 0
        if v28[v22] > 0 and not (v28[v22] <= v1[v22] and v1[v22] <= v26[v22]):
            v42 = 0
    for v31 in range(v29):
        if v1[v34[v31]] == v36[v31]:
            v13 = 1 if v33[v31] <= v1[v35[v31]] and v1[v35[v31]] <= v30[v31] else 0
            if (v32[v31] == 0 and not v13) or (v32[v31] == 1 and v13):
                v42 = 0

    for v22 in range(v21):
        v24[v22] = 1 if v28[v22] > 0 else 0
        v4[v22] = 0
    for v10 in range(36):
        v11[v10] = 0
    for v31 in range(v29):
        v39 = v34[v31]
        v40 = v35[v31]
        if v1[v39] == v36[v31] and v32[v31] == 0:
            v11[v40 * 6 + v39] = 1
    for v6 in range(v21):
        for v8 in range(v21):
            for v19 in range(v21):
                if v24[v19] and v11[v8 * 6 + v19]:
                    v24[v8] = 1
    v38 = 0
    for v22 in range(v21):
        if v1[v22] > 0:
            v38 += 1
            if not v24[v22]:
                v42 = 0
    v16 = 0
    for v3 in range(v38):
        v37 = -1
        for v5 in range(v21):
            if v1[v5] > 0 and not v4[v5]:
                v2 = 1
                for v23 in range(v21):
                    if v11[v23 * 6 + v5] and not v4[v23]:
                        v2 = 0
                if v2 and v37 < 0:
                    v37 = v5
        if v37 < 0:
            v42 = 0
        else:
            v4[v37] = 1
            v18[v16] = v37
            v16 += 1

    if v42:

        v0.append(1)
        for v22 in range(v21):
            v0.append(v1[v22])
        v0.append(v16)
        for v17 in range(v16):
            v0.append(v18[v17])

    else:
        v0.append(0)
    return ' '.join(map(str, v0))
