def solve(v102):
    v0 = list(map(int, v102.split()))
    v62, v63, v64 = v0[:3]
    v65 = ["pending"] * v62
    v66 = [0] * v62
    for v67 in range(v64):
        v9, v68 = v0[3 + v67 * 2:5 + v67 * 2]
        if v9 == 0 and v65[v68] == "pending":
            v65[v68] = "running"
            v66[v68] += 1
        elif v9 == 1 and v65[v68] == "running":
            v65[v68] = "succeeded"
        elif v9 == 2 and v65[v68] == "running":
            v65[v68] = "pending" if v66[v68] < v63 else "failed"
        elif v9 == 3 and v65[v68] in ("pending", "running"):
            v65[v68] = "cancelled"
    return " ".join(v65[v68] + ":" + str(v66[v68]) for v68 in range(v62))
