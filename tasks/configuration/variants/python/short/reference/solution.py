def solve(v102):
    v0 = list(map(int, v102.split()))
    v1, v2 = v0[:2]
    v3 = ["M"] * v1
    v4 = 2
    for v5 in range(v2):
        v6 = v0[v4]
        v4 += 1
        for v7 in range(v6):
            v8, v9, v10 = v0[v4:v4 + 3]
            v4 += 3
            if v9 == 0:
                v3[v8] = str(v10)
            elif v9 == 1:
                v3[v8] = "N"
            elif v9 == 2:
                v3[v8] = "M"
    return " ".join(v3)
