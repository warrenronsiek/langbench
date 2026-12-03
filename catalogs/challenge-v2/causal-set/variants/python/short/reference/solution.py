def solve(line):
    v20 = list(map(int, line.split()))
    v2 = []
    v2.append(0)
    v18 = v20[0]
    v11 = v20[1]
    v4 = 2
    v1 = [0] * 72
    v21 = [0] * 72
    v22 = [0] * 6
    v13 = 0
    for v12 in range(v11):
        v9 = v20[v4]
        v17 = v20[v4 + 1]
        v4 += 2
        if v9 == 0:
            v0 = v20[v4]
            v3 = v20[v4 + 1]
            v7 = v20[v4 + 2]
            v4 += 3
            v5 = v0 * 8 + v3 - 1
            v1[v17 * 24 + v5] = v7 + 1
        if v9 == 1:
            v14 = v20[v4]
            v4 += 1
            for v15 in range(v14):
                v5 = v20[v4] * 8 + v20[v4 + 1] - 1
                v4 += 2
                v21[v17 * 24 + v5] = 1
        if v9 == 2:
            v7 = v20[v4]
            v4 += 1
            for v6 in range(24):
                if v1[v17 * 24 + v6] == v7 + 1:
                    v21[v17 * 24 + v6] = 1
        if v9 == 3:
            v19 = v20[v4]
            v4 += 1
            for v6 in range(24):
                if v1[v19 * 24 + v6]:
                    v1[v17 * 24 + v6] = v1[v19 * 24 + v6]
                if v21[v19 * 24 + v6]:
                    v21[v17 * 24 + v6] = 1
        if v9 == 4:
            v13 += 1

            v2.append(v17)
            v10 = 0
            v16 = 0
            for v6 in range(24):
                if v1[v17 * 24 + v6]:
                    v10 += 1
                if v21[v17 * 24 + v6]:
                    v16 += 1
            v2.append(v10)
            for v6 in range(24):
                if v1[v17 * 24 + v6]:
                    v2.append(v6 // 8)
                    v2.append(v6 % 8 + 1)
                    v2.append(v1[v17 * 24 + v6] - 1)
            v2.append(v16)
            for v6 in range(24):
                if v21[v17 * 24 + v6]:
                    v2.append(v6 // 8)
                    v2.append(v6 % 8 + 1)
            v23 = 0
            for v8 in range(6):
                v22[v8] = 0
                for v6 in range(24):
                    if v1[v17 * 24 + v6] == v8 + 1 and not v21[v17 * 24 + v6]:
                        v22[v8] = 1
                v23 += v22[v8]
            v2.append(v23)
            for v8 in range(6):
                if v22[v8]:
                    v2.append(v8)

    v2[0] = v13
    v2.append(v18)
    for v17 in range(v18):

        v2.append(v17)
        v10 = 0
        v16 = 0
        for v6 in range(24):
            if v1[v17 * 24 + v6]:
                v10 += 1
            if v21[v17 * 24 + v6]:
                v16 += 1
        v2.append(v10)
        for v6 in range(24):
            if v1[v17 * 24 + v6]:
                v2.append(v6 // 8)
                v2.append(v6 % 8 + 1)
                v2.append(v1[v17 * 24 + v6] - 1)
        v2.append(v16)
        for v6 in range(24):
            if v21[v17 * 24 + v6]:
                v2.append(v6 // 8)
                v2.append(v6 % 8 + 1)
        v23 = 0
        for v8 in range(6):
            v22[v8] = 0
            for v6 in range(24):
                if v1[v17 * 24 + v6] == v8 + 1 and not v21[v17 * 24 + v6]:
                    v22[v8] = 1
            v23 += v22[v8]
        v2.append(v23)
        for v8 in range(6):
            if v22[v8]:
                v2.append(v8)
    return ' '.join(map(str, v2))
