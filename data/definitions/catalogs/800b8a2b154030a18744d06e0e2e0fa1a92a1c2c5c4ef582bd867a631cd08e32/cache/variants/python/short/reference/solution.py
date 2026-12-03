def solve(v102):
    v0 = list(map(int, v102.split()))
    v51, v52, v27 = v0[:3]
    v3, v53, v54 = {}, {}, {}
    v30 = []
    for v31 in range(v27):
        v9, now, v8, v10 = v0[3 + v31 * 4:7 + v31 * 4]
        for v55 in list(v3):
            if v53[v55] <= now:
                del v3[v55]
                del v53[v55]
                del v54[v55]
        if v9 == 0:
            if v51 == 0:
                continue
            if v8 not in v3 and len(v3) == v51:
                v56 = min(v54, key=v54.get)
                del v3[v56]
                del v53[v56]
                del v54[v56]
            v3[v8] = v10
            v53[v8] = now + v52
            v54[v8] = v31
        elif v8 in v3:
            v30.append(str(v3[v8]))
            v54[v8] = v31
        else:
            v30.append("M")
    return " ".join(v30) or "EMPTY"
