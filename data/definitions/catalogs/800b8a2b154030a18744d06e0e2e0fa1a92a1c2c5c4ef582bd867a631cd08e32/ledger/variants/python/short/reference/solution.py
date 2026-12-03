def solve(v46: str) -> int:
    v0 = v46.split()
    v1 = 0
    v2 = set()
    v3 = {}
    v4 = set()
    for v6 in range(1, 1 + int(v0[0]) * 3, 3):
        v37, v7, v9 = v0[v6:v6 + 3]
        if v7 in v2:
            continue
        v2.add(v7)
        if v37 == "A":
            v10 = int(v9)
            v3[v7] = v10
            v1 += v10
        elif v9 in v3 and v9 not in v4:
            v1 -= v3[v9]
            v4.add(v9)
    return v1
