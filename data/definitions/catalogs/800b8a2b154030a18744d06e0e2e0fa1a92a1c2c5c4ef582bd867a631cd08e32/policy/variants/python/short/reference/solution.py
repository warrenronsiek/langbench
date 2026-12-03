def solve(v46: str) -> int:
    v0 = v46.split()
    v23, v24 = v0[:2]
    v25 = False
    for v6 in range(3, 3 + int(v0[2]) * 3, 3):
        v26, v27, v29 = v0[v6:v6 + 3]
        v30 = v29 == "*" or v29 == v24
        if v29.endswith("/*"):
            v30 = v24.startswith(v29[:-1])
        if v27 in ("*", v23) and v30:
            if v26 == "deny":
                return 0
            v25 = True
    return int(v25)
