def solve(line):
    v67 = list(map(int, line.split()))
    v0 = []
    v11 = v67[0]
    v61 = v67[1]
    v32 = v67[2]
    v8 = 3
    v60 = [0] * 8
    v58 = [0] * 8
    v47 = [0] * 6
    v45 = [0] * 6
    v48 = [0] * 6
    v65 = [0] * 5
    v63 = [0] * 5
    v4 = [0] * 14
    v39 = [0] * 2048
    v37 = [0] * 2048
    v36 = [0] * 2
    v17 = [0] * 1024
    v16 = [0] * 1024
    for v59 in range(v11):
        v60[v59] = v67[v8]
        v58[v59] = v67[v8 + 1]
        v8 += 2
    v9 = 0
    for v62 in range(v61):
        v7 = v67[v8]
        v8 += 1
        if v62 == 0:
            v9 = v7
        for v46 in range(v7):
            if v62 == 0:
                v47[v46] = v67[v8]
                v45[v46] = v67[v8 + 1]
                v48[v46] = v67[v8 + 2]
            v8 += 3
    for v64 in range(v32):
        v65[v64] = v67[v8]
        v63[v64] = v67[v8 + 1]
        v8 += 2
    for v59 in range(v11):
        v13 = v60[v59]
        v10 = v58[v59]
        v5 = 2
        v4[0] = v13
        v4[1] = v10
        for v46 in range(v9):
            if v13 < v47[v46] and v47[v46] < v10:
                v4[v5] = v47[v46]
                v5 += 1
            if v13 < v45[v46] and v45[v46] < v10:
                v4[v5] = v45[v46]
                v5 += 1
        for v57 in range(v5):
            for v6 in range(v5 - 1):
                if v4[v6] > v4[v6 + 1]:
                    v66 = v4[v6]
                    v4[v6] = v4[v6 + 1]
                    v4[v6 + 1] = v66
        for v6 in range(v5 - 1):
            v2 = v4[v6]
            v1 = v4[v6 + 1]
            if v2 < v1:
                v55 = 0
                v14 = 0
                for v46 in range(v9):
                    if not v14 and v47[v46] <= v2 and v2 < v45[v46]:
                        v55 = v48[v46]
                        v14 = 1
                v56 = v36[0]
                v39[v56] = v2 + v55
                v37[v56] = v1 + v55
                v36[0] += 1
                for v64 in range(v32):
                    v24 = max(v2, v65[v64] - v55)
                    v23 = min(v1, v63[v64] - v55)
                    if v24 < v23:
                        v56 = 1024 + v36[1]
                        v39[v56] = v24
                        v37[v56] = v23
                        v36[1] += 1
    for v31 in range(2):
        v3 = v31 * 1024
        v7 = v36[v31]
        for v57 in range(v7):
            for v38 in range(v7 - 1):
                v56 = v3 + v38
                if v39[v56] > v39[v56 + 1] or (v39[v56] == v39[v56 + 1] and v37[v56] > v37[v56 + 1]):
                    v66 = v39[v56]
                    v39[v56] = v39[v56 + 1]
                    v39[v56 + 1] = v66
                    v66 = v37[v56]
                    v37[v56] = v37[v56 + 1]
                    v37[v56 + 1] = v66
        v15 = 0
        if v7 > 0:
            v13 = v39[v3]
            v10 = v37[v3]
            for v38 in range(1, v7):
                v56 = v3 + v38
                if v39[v56] <= v10:
                    v10 = max(v10, v37[v56])
                else:
                    v17[v15] = v13
                    v16[v15] = v10
                    v15 += 1
                    v13 = v39[v56]
                    v10 = v37[v56]
            v17[v15] = v13
            v16[v15] = v10
            v15 += 1
        v0.append(v15)
        for v38 in range(v15):
            v0.append(v17[v38])
            v0.append(v16[v38])
    return ' '.join(map(str, v0))
