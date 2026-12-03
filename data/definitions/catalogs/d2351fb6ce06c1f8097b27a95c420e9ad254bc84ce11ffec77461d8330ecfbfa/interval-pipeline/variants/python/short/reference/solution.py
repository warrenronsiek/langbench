def solve(line):
    v67 = list(map(int, line.split()))
    v0 = []
    v11 = v67[0]
    v61 = v67[1]
    v32 = v67[2]
    v8 = 3
    v54 = [0] * 2048
    v51 = [0] * 2048
    v53 = [0] * 2048
    v21 = [0] * 2048
    v19 = [0] * 2048
    v20 = [0] * 2048
    v30 = [0] * 2048
    v28 = [0] * 2048
    v42 = [0] * 2048
    v41 = [0] * 2048
    v43 = [0] * 4
    v49 = [0] * 24
    v44 = [0] * 24
    v48 = [0] * 24
    v35 = [0] * 5
    v33 = [0] * 5
    v39 = [0] * 16384
    v37 = [0] * 16384
    v36 = [0] * 2
    v17 = [0] * 8192
    v16 = [0] * 8192
    v50 = 0
    for v12 in range(v11):
        v13 = v67[v8]
        v10 = v67[v8 + 1]
        v8 += 2
        if v13 < v10:
            v54[v50] = v13
            v51[v50] = v10
            v50 += 1
    for v62 in range(v61):
        v43[v62] = v67[v8]
        v8 += 1
        for v46 in range(v43[v62]):
            v56 = v62 * 6 + v46
            v49[v56] = v67[v8]
            v44[v56] = v67[v8 + 1]
            v48[v56] = v67[v8 + 2]
            v8 += 3
    for v34 in range(v32):
        v35[v34] = v67[v8]
        v33[v34] = v67[v8 + 1]
        v8 += 2
    for v62 in range(v61):
        v18 = 0
        for v52 in range(v50):
            v22 = v53[v52]
            v30[0] = v54[v52]
            v28[0] = v51[v52]
            v27 = 1
            for v46 in range(v43[v62]):
                v56 = v62 * 6 + v46
                v40 = 0
                for v29 in range(v27):
                    v13 = v30[v29]
                    v10 = v28[v29]
                    v26 = max(v13, v49[v56] - v22)
                    v25 = min(v10, v44[v56] - v22)
                    if v26 < v25:
                        v21[v18] = v26
                        v19[v18] = v25
                        v20[v18] = v22 + v48[v56]
                        v18 += 1
                        if v13 < v26:
                            v42[v40] = v13
                            v41[v40] = v26
                            v40 += 1
                        if v25 < v10:
                            v42[v40] = v25
                            v41[v40] = v10
                            v40 += 1
                    else:
                        v42[v40] = v13
                        v41[v40] = v10
                        v40 += 1
                v27 = v40
                for v29 in range(v27):
                    v30[v29] = v42[v29]
                    v28[v29] = v41[v29]
            for v29 in range(v27):
                v21[v18] = v30[v29]
                v19[v18] = v28[v29]
                v20[v18] = v22
                v18 += 1
        v50 = v18
        for v52 in range(v50):
            v54[v52] = v21[v52]
            v51[v52] = v19[v52]
            v53[v52] = v20[v52]
    for v52 in range(v50):
        v13 = v54[v52]
        v10 = v51[v52]
        v55 = v53[v52]
        v56 = v36[0]
        v39[v56] = v13 + v55
        v37[v56] = v10 + v55
        v36[0] += 1
        for v34 in range(v32):
            v24 = max(v13, v35[v34] - v55)
            v23 = min(v10, v33[v34] - v55)
            if v24 < v23:
                v56 = 8192 + v36[1]
                v39[v56] = v24
                v37[v56] = v23
                v36[1] += 1
    for v31 in range(2):
        v3 = v31 * 8192
        v7 = v36[v31]
        for v57 in range(v7):
            for v38 in range(v7 - 1):
                v56 = v3 + v38
                if v39[v56] > v39[v56 + 1] or (v39[v56] == v39[v56 + 1] and v37[v56] > v37[v56 + 1]):
                    v66 = v39[v56]
                    v39[v56] = v39[v56 + 1]
                    v39[v56 + 1] = v66
                    v66 = v37[v56]
                    v37[v56] = v37[v56 + 1]
                    v37[v56 + 1] = v66
        v15 = 0
        if v7 > 0:
            v13 = v39[v3]
            v10 = v37[v3]
            for v38 in range(1, v7):
                v56 = v3 + v38
                if v39[v56] <= v10:
                    v10 = max(v10, v37[v56])
                else:
                    v17[v15] = v13
                    v16[v15] = v10
                    v15 += 1
                    v13 = v39[v56]
                    v10 = v37[v56]
            v17[v15] = v13
            v16[v15] = v10
            v15 += 1
        v0.append(v15)
        for v38 in range(v15):
            v0.append(v17[v38])
            v0.append(v16[v38])
    return ' '.join(map(str, v0))
