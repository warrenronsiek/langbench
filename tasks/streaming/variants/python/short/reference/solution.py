def solve(v102):
    v0 = list(map(int, v102.split()))
    v25, v26, v27 = v0[:3]
    v28 = -1
    v29 = []
    v30 = []
    for v31 in range(v27):
        v9, v32, v33 = v0[3 + v31 * 3:6 + v31 * 3]
        if v9 == 0:
            v28 = max(v28, v32)
            if v32 >= v28 - v26:
                v29.append((v32, v33))
        else:
            v34 = 0
            for v35, v36 in v29:
                if v32 - v25 < v35 <= v32:
                    v34 += v36
            v30.append(str(v34))
    return " ".join(v30) or "EMPTY"
