# Public legacy regex engine. One input line encodes independent match input.
# Legacy AST kinds are EMPTY0, LITERAL1, ANY2, CONCAT3, ALT4, GREEDY-REPEAT5,
# BEGIN9 and END10. Existing code compiles child-first AST nodes to relative
# bytecode and uses ordered backtracking. Search tries starts left to right;
# mode1 accepts only a full-string match. Existing match spans are observable.
# The new request adds capture kinds6/7/8 and repeat's lazy priority0; legacy
# unknown operators fail. No external regular-expression package is used.
def solve(line):
    v62 = []
    def emit(value):
        v62.append(str(value))
    v80 = list(map(int, line.split()))
    v52 = v80[0]
    v78 = v80[1]
    v79 = [0] * 16
    for v77 in range(v78):
        v79[v77] = v80[2 + v77]
    v53 = v80[2 + v78]
    v57 = [0] * 32
    v58 = [0] * 32
    v59 = [0] * 32
    v55 = [0] * 32
    v54 = [0] * 32
    v9 = [0] * 16416
    v11 = [0] * 16416
    v12 = [0] * 16416
    v10 = [0] * 32
    for v56 in range(v53):
        v45 = 3 + v78 + 5 * v56
        v57[v56] = v80[v45]
        v58[v56] = v80[v45 + 1]
        v59[v56] = v80[v45 + 2]
        v55[v56] = v80[v45 + 3]
        v54[v56] = v80[v45 + 4]
        v47 = v57[v56]
        v48 = v58[v56]
        v65 = v59[v56]
        v34 = v55[v56]
        v4 = 513 * v56
        v81 = 0
        v16 = -1
        v14 = 0
        if v47 == 3:
            v14 = 2
        if v47 == 4:
            v9[v4] = 3
            v11[v4] = 1
            v12[v4] = v10[v48] + 2
            v81 = 1
            v14 = 2
        if v47 == 5:
            v14 = v34
        if v47 == 6:
            v9[v4] = 5
            v11[v4] = v65
            v81 = 1
            v14 = 1
        for v15 in range(v14):
            v16 = v48
            if v47 == 3 or v47 == 4:
                if v15 == 1:
                    v16 = v65
            if v47 == 5:
                if v15 >= v65:
                    v9[v4 + v81] = 3
                    v11[v4 + v81] = v81 + 1
                    v12[v4 + v81] = v10[v48] * v34 + v34 - v65
                    if v54[v56] == 0:
                        v75 = v11[v4 + v81]
                        v11[v4 + v81] = v12[v4 + v81]
                        v12[v4 + v81] = v75
                    v81 += 1
            v73 = 513 * v16
            v17 = v81
            for v46 in range(v10[v16]):
                v72 = v73 + v46
                v19 = v4 + v81
                v9[v19] = v9[v72]
                v11[v19] = v11[v72]
                v12[v19] = v12[v72]
                if v9[v72] == 3 or v9[v72] == 4:
                    v11[v19] += v17
                if v9[v72] == 3:
                    v12[v19] += v17
                v81 += 1
            if v47 == 4:
                if v15 == 0:
                    v9[v4 + v81] = 4
                    v11[v4 + v81] = v10[v48] + v10[v65] + 2
                    v81 += 1
        if v47 == 1 or v47 == 2 or v47 == 9 or (v47 == 10):
            v9[v4] = v47
            v11[v4] = v48
            v81 = 1
        if v47 == 6:
            v9[v4 + v81] = 6
            v11[v4 + v81] = v65
            v81 += 1
        if v47 == 7 or v47 == 8:
            v9[v4] = v47
            v11[v4] = v48
            v12[v4] = v65
            v81 = 1
        v10[v56] = v81
        v9[v4 + v81] = 0
    v31 = [0] * 3
    v28 = [0] * 3
    v68 = [0] * 768
    v42 = [0] * 140000
    v39 = [0] * 140000
    v44 = [0] * 140000
    v37 = [0] * 140000
    v43 = [0] * 8192
    v35 = 0
    v2 = 0
    v29 = [0] * 3
    v30 = [0] * 3
    v27 = [0] * 3
    v26 = [0] * 18
    v32 = [0] * 3
    v69 = [0] * 768
    v67 = [0] * 768
    v66 = [0] * 4608
    v24 = 0
    v51 = -1
    v50 = -1
    v1 = [0] * 6
    for v70 in range(v78 + 1):
        if v52 == 1 and v70 > 0:
            break
        v25 = 0
        v29[0] = v53 - 1
        v30[0] = 0
        v27[0] = v70
        v32[0] = 0
        v28[0] = 0
        for v7 in range(6):
            v26[v7] = -1
        v61 = 0
        while v61 == 0:
            v0 = v29[v25]
            v63 = v30[v25]
            v18 = v27[v25]
            v49 = 513 * v0 + v63
            v60 = v9[v49]
            v3 = v11[v49]
            v5 = v12[v49]
            v23 = 0
            v74 = 0
            if v60 == 0:
                if v25 == 0 and v52 == 1 and (v18 != v78):
                    v23 = 1
                else:
                    v74 = 1
            elif v60 == 1:
                if v18 >= v78:
                    v23 = 1
                elif v79[v18] != v3:
                    v23 = 1
                else:
                    v27[v25] += 1
                    v30[v25] += 1
            elif v60 == 2:
                if v18 >= v78:
                    v23 = 1
                else:
                    v27[v25] += 1
                    v30[v25] += 1
            elif v60 == 3:
                v71 = 256 * v25 + v32[v25]
                v68[v71] = v28[v25]
                v69[v71] = v5
                v67[v71] = v18
                for v7 in range(6):
                    v66[v71 * 6 + v7] = v26[v25 * 6 + v7]
                v32[v25] += 1
                v30[v25] = v3
            elif v60 == 4:
                v30[v25] = v3
            elif v60 == 5:
                v26[v25 * 6 + 2 * v3] = v18
                v26[v25 * 6 + 2 * v3 + 1] = -1
                v30[v25] += 1
            elif v60 == 6:
                v26[v25 * 6 + 2 * v3 + 1] = v18
                v35 += 1
                v42[v35] = v28[v25]
                v39[v35] = v3
                v44[v35] = v26[v25 * 6 + 2 * v3]
                v37[v35] = v18
                v28[v25] = v35
                v30[v25] += 1
            elif v60 == 7:
                v8 = v26[v25 * 6 + 2 * v3]
                v6 = v26[v25 * 6 + 2 * v3 + 1]
                if v8 < 0 or v6 < v8:
                    v23 = 1
                elif v18 + v6 - v8 > v78:
                    v23 = 1
                else:
                    for v13 in range(v6 - v8):
                        if v79[v18 + v13] != v79[v8 + v13]:
                            v23 = 1
                    if v23 == 0:
                        v27[v25] += v6 - v8
                        v30[v25] += 1
            elif v60 == 8:
                v30[v25] += 1
                v25 += 1
                v29[v25] = v3
                v30[v25] = 0
                v27[v25] = v18
                v32[v25] = 0
                v31[v25] = v5
                v28[v25] = v28[v25 - 1]
                for v7 in range(6):
                    v26[v25 * 6 + v7] = v26[(v25 - 1) * 6 + v7]
                continue
            elif v60 == 9:
                if v18 == 0:
                    v30[v25] += 1
                else:
                    v23 = 1
            elif v60 == 10:
                if v18 == v78:
                    v30[v25] += 1
                else:
                    v23 = 1
            else:
                v23 = 1
            v76 = 0
            if v74 == 1:
                v76 = 1
            if v23 == 1:
                v76 = 2
            while v76 != 0:
                if v76 == 2 and v32[v25] > 0:
                    v32[v25] -= 1
                    v71 = 256 * v25 + v32[v25]
                    v30[v25] = v69[v71]
                    v27[v25] = v67[v71]
                    v28[v25] = v68[v71]
                    for v7 in range(6):
                        v26[v25 * 6 + v7] = v66[v71 * 6 + v7]
                    v76 = 0
                elif v25 == 0:
                    v61 = v76
                    if v76 == 1:
                        v24 = 1
                        v51 = v70
                        v50 = v27[0]
                        v2 = v28[0]
                        for v7 in range(6):
                            v1[v7] = v26[v7]
                    v76 = 0
                else:
                    v64 = v31[v25]
                    if v76 == 1 and v64 == 1:
                        v28[v25 - 1] = v28[v25]
                        for v7 in range(6):
                            v26[(v25 - 1) * 6 + v7] = v26[v25 * 6 + v7]
                    v25 -= 1
                    if v76 == 1 and v64 == 1:
                        v76 = 0
                    elif v76 == 2 and v64 == 0:
                        v76 = 0
                    else:
                        v76 = 2
        if v24 == 1:
            break
    if v24 == 0:
        emit(0)
    else:
        emit(1)
        emit(v51)
        emit(v50)
        for v7 in range(6):
            emit(v1[v7])
        v41 = 0
        v36 = v2
        while v36 != 0:
            v43[v41] = v36
            v41 += 1
            v36 = v42[v36]
        for v38 in range(3):
            v33 = 0
            for v40 in range(v41):
                v22 = v43[v40]
                if v39[v22] == v38:
                    v33 += 1
            emit(v33)
            for v40 in range(v41):
                v22 = v43[v41 - v40 - 1]
                if v39[v22] == v38:
                    emit(v44[v22])
                    emit(v37[v22])
    return " ".join(v62)
