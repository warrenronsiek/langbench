def solve(line):
    v25 = list(map(int, line.split()))
    v0 = []
    v1 = v25[0]
    v17 = v25[1]
    v12 = v25[2]
    v5 = 3
    v23 = [0] * 3
    v22 = [0] * 8
    v14 = [0] * 8
    v24 = [0] * 8
    v6 = [0] * 8
    v16 = [0] * 24
    v20 = [0] * 128
    v26 = [0] * 8
    for v2 in range(v1):
        v23[v2] = v25[v5]
        v5 += 1
    v0.append(v12 + 1)
    for v13 in range(-1, v12):
        if v13 >= 0:
            v10 = v25[v5]
            v11 = v25[v5 + 1]
            v4 = v25[v5 + 2]
            v9 = v25[v5 + 3]
            v15 = v25[v5 + 4]
            v7 = v25[v5 + 5]
            v5 += 6
            for v18 in range(v17):
                if (v22[v18] == 1 or v22[v18] == 2) and v6[v18] <= v11:
                    if v22[v18] == 2:
                        for v2 in range(v1):
                            v23[v2] += v16[v18 * 3 + v2]
                    v22[v18] = 3
            if not v20[v4]:
                v20[v4] = 1
                if v10 == 0:
                    for v2 in range(v1):
                        v23[v2] += v25[v5 + v2]
                if v10 == 1 and v22[v9] == 0:
                    v22[v9] = 1
                    v14[v9] = v15
                    v24[v9] = v13
                    v6[v9] = v7
                    for v2 in range(v1):
                        v16[v9 * 3 + v2] = v25[v5 + v2]
                if v10 == 2 and (v22[v9] == 1 or v22[v9] == 2):
                    if v22[v9] == 2:
                        for v2 in range(v1):
                            v23[v2] += v16[v9 * 3 + v2]
                    v22[v9] = 4
                if v10 == 3 and v22[v9] == 2:
                    v22[v9] = 5
            v5 += v1
            for v18 in range(v17):
                v26[v18] = 0
            for v19 in range(v17):
                v21 = -1
                for v3 in range(v17):
                    if v22[v3] == 1 and not v26[v3]:
                        if v21 < 0 or v14[v3] < v14[v21] or (v14[v3] == v14[v21] and v24[v3] < v24[v21]):
                            v21 = v3
                if v21 >= 0:
                    v26[v21] = 1
                    v8 = 1
                    for v2 in range(v1):
                        if v16[v21 * 3 + v2] > v23[v2]:
                            v8 = 0
                    if v8:
                        for v2 in range(v1):
                            v23[v2] -= v16[v21 * 3 + v2]
                        v22[v21] = 2
        for v2 in range(v1):
            v0.append(v23[v2])
        for v18 in range(v17):
            v0.append(v22[v18])
    return ' '.join(map(str, v0))
