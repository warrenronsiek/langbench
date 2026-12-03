def solve(v46: str) -> int:
    v0 = list(map(int, v46.split()))
    v21 = v0[0]
    v11 = [(v0[v6], v0[v6 + 1]) for v6 in range(1, v21 * 2 + 1, 2)]
    v6 = v21 * 2 + 1
    v12 = [(v0[v22], v0[v22 + 1]) for v22 in range(v6 + 1, len(v0), 2)]
    v13 = v11
    for v15, v16 in v12:
        v14 = []
        for v17, v18 in v13:
            if v16 <= v17 or v15 >= v18:
                v14.append((v17, v18))
            else:
                if v17 < v15:
                    v14.append((v17, v15))
                if v16 < v18:
                    v14.append((v16, v18))
        v13 = v14
    v19 = 0
    v20 = -101
    for v17, v18 in sorted(v13):
        v19 += max(0, v18 - max(v17, v20))
        v20 = max(v20, v18)
    return v19
