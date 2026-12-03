def solve(v102):
    v0 = list(map(int, v102.split()))
    v11, v12 = v0[:2]
    v13 = [[False] * v11 for _ in range(v11)]
    for v14 in range(v12):
        v15, v16 = v0[2 + v14 * 2:4 + v14 * 2]
        v13[v15][v16] = True
    v17 = [False] * v11
    v18 = []
    for v19 in range(v11):
        v23 = -1
        for v20 in range(v11):
            if v17[v20]:
                continue
            v21 = True
            for v22 in range(v11):
                if v13[v22][v20] and not v17[v22]:
                    v21 = False
            if v21:
                v23 = v20
                break
        if v23 < 0:
            return "CYCLE"
        v17[v23] = True
        v18.append(str(v23))
    return " ".join(v18) or "EMPTY"
