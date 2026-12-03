def solve(v102):
    v0 = list(map(int, v102.split()))
    v27 = v0[2]
    v29 = []
    v30 = []
    for v31 in range(v27):
        v9, v32, v33 = v0[3 + v31 * 3:6 + v31 * 3]
        if v9 == 0:
            v29.append(v33)
        else:
            v34 = 0
            for v36 in v29:
                v34 += v36
            v30.append(str(v34))
    return " ".join(v30) or "EMPTY"
