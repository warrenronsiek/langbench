def solve(v102):
    v0 = list(map(int, v102.split()))
    v45, v27 = v0[:2]
    v46 = {}
    v47 = []
    for v31 in range(v27):
        v9, v48, v49 = v0[2 + v31 * 3:5 + v31 * 3]
        v50 = 0
        if v9 == 0:
            v45 += v49
            v50 = v45
        elif v9 == 1:
            if v48 not in v46:
                v50 = min(v45, v49)
                v45 -= v50
                v46[v48] = v50
        elif v9 == 2:
            v50 = v46.pop(v48, 0)
            v45 += v50
        v47.append(str(v50))
    return (" ".join(v47) or "EMPTY") + " | " + str(v45)
