def solve(v46: str) -> int:
    v0 = v46.split()
    v1 = 0
    for v6 in range(1, 1 + int(v0[0]) * 3, 3):
        v37, v7, v9 = v0[v6:v6 + 3]
        if v37 == "A":
            v1 += int(v9)
    return v1
