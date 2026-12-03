# Workspace index, legacy command protocol (one independent batch per line).
# First token: command count. Remaining records:
# 0 UPSERT path content; 1 REMOVE path; 2 LINK owner dependency; 3 UNLINK owner dependency;
# 4 ALIAS alias_id prefix; 5 LOOKUP path; 6 DIRTY; 7 BUILD path; 8 STATE; 9 RENAME from to.
# The implementation below is the definition of existing behavior and receipts.
# Paths are ASCII tokens. Directories are implicit; file IDs never recycle.
def solve(line):
    v69 = []
    def emit(value):
        v69.append(str(value))
    parts = line.split()
    v91 = [int(part) if part.lstrip("-").isdigit() else 0 for part in parts]
    v90 = []
    v89 = []
    v19 = []
    for part in parts:
        v90.append(len(v19))
        v89.append(len(part))
        v19.extend(map(ord, part))
    def v86():
        v69.append("")
    def v38(value):
        v69[-1] += chr(value)
    def quotient(left, right):
        return int(left / right)
    v21 = v91[0]
    v31 = 1
    v47 = 0
    v5 = 0
    v46 = 0
    v53 = 0
    v0 = [0] * 12
    v73 = [0] * 960
    v72 = [0] * 12
    v29 = [0] * 12
    v70 = [0] * 12
    v36 = [0] * 12
    v6 = [0] * 12
    v11 = [0] * 12
    v37 = [0] * 144
    v3 = [0] * 320
    v2 = [0] * 4
    v10 = [0] * 320
    v9 = [0] * 4
    v8 = [0] * 4
    v7 = [0] * 4
    v17 = [0] * 12
    v65 = [0] * 2
    v60 = [0] * 160
    v61 = [0] * 2
    v80 = [0] * 2
    v43 = [0] * 192
    v58 = [0] * 192
    v28 = [0] * 96
    v78 = [0] * 12
    v24 = [0] * 12
    v67 = [0] * 12
    v95 = [0] * 12
    v16 = [0] * 960
    v15 = [0] * 12
    v55 = [0] * 12
    v14 = [0] * 320
    v13 = [0] * 4
    for v22 in range(v21):
        v51 = v91[v31]
        v31 += 1
        v64 = 0
        v4 = 0
        if v51 == 0:
            v65[0] = v31
            v4 = v91[v31 + 1]
            v64 = 1
            v31 += 2
        elif v51 == 1 or v51 == 5 or v51 == 7:
            v65[0] = v31
            v64 = 1
            v31 += 1
        elif v51 == 2 or v51 == 3 or v51 == 9:
            v65[0] = v31
            v65[1] = v31 + 1
            v64 = 2
            v31 += 2
        elif v51 == 4:
            v4 = v91[v31]
            v65[0] = v31 + 1
            v64 = 1
            v31 += 2
        v94 = 1
        for v63 in range(v64):
            v88 = v65[v63]
            v77 = v90[v88]
            v76 = v89[v88]
            v44 = 0
            v75 = 0
            if v19[v77] == 64:
                v1 = v19[v77 + 1] - 48
                if v2[v1] == 0:
                    v94 = 0
                else:
                    for v18 in range(v2[v1]):
                        v43[v44] = v3[v1 * 80 + v18]
                        v44 += 1
                v75 = 2
            for v18 in range(v75, v76):
                v43[v44] = v19[v77 + v18]
                v44 += 1
            v59 = 1
            v58[0] = 47
            v25 = 0
            v82 = 0
            while v82 < v44:
                if v43[v82] == 47:
                    v82 += 1
                    continue
                v27 = v82
                while v82 < v44 and v43[v82] != 47:
                    v82 += 1
                v26 = v82 - v27
                if v26 == 1 and v43[v27] == 46:
                    continue
                if v26 == 2 and v43[v27] == 46 and (v43[v27 + 1] == 46):
                    if v25 > 0:
                        v25 -= 1
                        v59 = v28[v25]
                    continue
                v28[v25] = v59
                v25 += 1
                if v59 > 1:
                    v58[v59] = 47
                    v59 += 1
                for v18 in range(v27, v27 + v26):
                    v58[v59] = v43[v18]
                    v59 += 1
            if v59 > 64:
                v94 = 0
            else:
                v61[v63] = v59
                for v18 in range(v59):
                    v60[v63 * 80 + v18] = v58[v18]
            v80[v63] = -1
            for v45 in range(v46):
                v41 = 1
                if v0[v45] == 0 or v72[v45] != v59:
                    v41 = 0
                else:
                    for v18 in range(v59):
                        if v73[v45 * 80 + v18] != v58[v18]:
                            v41 = 0
                if v41 == 1:
                    v80[v63] = v45
        for v45 in range(v46):
            v17[v45] = 0
        v56 = 0
        v57 = v47 + 1
        if v94 == 0:
            emit('ERR')
            continue
        v49 = -1
        if v64 > 0:
            v49 = v80[0]
        if v51 == 0:
            v20 = 0
            if v61[0] == 1:
                v20 = 1
            if v49 < 0:
                for v45 in range(v46):
                    if v0[v45] == 1:
                        v23 = min(v61[0], v72[v45])
                        v41 = 1
                        for v18 in range(v23):
                            if v60[v18] != v73[v45 * 80 + v18]:
                                v41 = 0
                        if v41 == 1:
                            if v61[0] < v72[v45] and v73[v45 * 80 + v23] == 47:
                                v20 = 1
                            if v72[v45] < v61[0] and v60[v23] == 47:
                                v20 = 1
            if v20 == 1:
                emit('COLLISION')
            elif v49 < 0 and v46 == 12:
                emit('FULL')
            elif v49 >= 0 and v29[v49] == v4:
                emit('NOOP')
                emit(v49)
            else:
                if v49 < 0:
                    v49 = v46
                    v46 += 1
                    v0[v49] = 1
                    v72[v49] = v61[0]
                    for v18 in range(v61[0]):
                        v73[v49 * 80 + v18] = v60[v18]
                v29[v49] = v4
                v70[v49] = v57
                v17[v49] = 1
                v56 = 1
                emit('PUT')
                emit(v49)
        elif v51 == 1:
            if v49 < 0:
                emit('MISS')
            else:
                v17[v49] = 1
                for v45 in range(v46):
                    if v37[v45 * 12 + v49] == 1:
                        v17[v45] = 1
                        v70[v45] = v57
                    v37[v45 * 12 + v49] = 0
                    v37[v49 * 12 + v45] = 0
                v0[v49] = 0
                v56 = 1
                emit('REMOVE')
                emit(v49)
        elif v51 == 2 or v51 == 3:
            v33 = v80[1]
            if v49 < 0 or v33 < 0:
                emit('MISS')
            else:
                v35 = 0
                if v51 == 2:
                    v35 = 1
                if v37[v49 * 12 + v33] == v35:
                    emit('NOOP')
                else:
                    v37[v49 * 12 + v33] = v35
                    v70[v49] = v57
                    v17[v49] = 1
                    v56 = 1
                    emit('EDGE')
                emit(v49)
                emit(v33)
        elif v51 == 4:
            v41 = 1
            if v2[v4] != v61[0]:
                v41 = 0
            else:
                for v18 in range(v61[0]):
                    if v3[v4 * 80 + v18] != v60[v18]:
                        v41 = 0
            if v41 == 1:
                emit('NOOP')
            else:
                v2[v4] = v61[0]
                for v18 in range(v61[0]):
                    v3[v4 * 80 + v18] = v60[v18]
                v56 = 1
                emit('ALIAS')
            emit(v4)
        elif v51 == 5:
            v48 = -1
            for v85 in range(4):
                v41 = 1
                if v9[v85] != v61[0]:
                    v41 = 0
                else:
                    for v18 in range(v61[0]):
                        if v10[v85 * 80 + v18] != v60[v18]:
                            v41 = 0
                if v41 == 1:
                    v48 = v85
            v53 += 1
            emit('LOOK')
            if v48 >= 0:
                emit(v8[v48])
                emit('HIT')
            else:
                emit(v49)
                emit('MISS')
                for v85 in range(4):
                    if v9[v85] == 0 and v48 < 0:
                        v48 = v85
                if v48 < 0:
                    v48 = 0
                    for v85 in range(4):
                        if v7[v85] < v7[v48]:
                            v48 = v85
                v9[v48] = v61[0]
                v8[v48] = v49
                for v18 in range(v61[0]):
                    v10[v48 * 80 + v18] = v60[v18]
            v7[v48] = v53
        elif v51 == 6:
            v30 = 0
            for v45 in range(v46):
                v95[v45] = 0
                if v0[v45] == 1 and v36[v45] > 0:
                    v30 += 1
            emit('DIRTY')
            emit(v30)
            for v87 in range(v30):
                v83 = -1
                for v12 in range(v46):
                    if v0[v12] == 1 and v36[v12] > 0 and (v95[v12] == 0):
                        if v83 < 0:
                            v83 = v12
                        else:
                            v52 = 0
                            v42 = 1
                            v23 = min(v72[v12], v72[v83])
                            for v18 in range(v23):
                                if v42 == 1 and v73[v12 * 80 + v18] != v73[v83 * 80 + v18]:
                                    if v73[v12 * 80 + v18] < v73[v83 * 80 + v18]:
                                        v52 = 1
                                    v42 = 0
                            if v42 == 1 and v72[v12] < v72[v83]:
                                v52 = 1
                            if v36[v12] < v36[v83] or (v36[v12] == v36[v83] and v52 == 1):
                                v83 = v12
                v95[v83] = 1
                emit(v83)
                emit(v36[v83])
                emit(v70[v83])
                v86()
                for v18 in range(v72[v83]):
                    v38(v73[v83 * 80 + v18])
        elif v51 == 7:
            if v49 < 0:
                emit('MISS')
            else:
                for v45 in range(v46):
                    v78[v45] = 0
                    v24[v45] = 0
                v78[v49] = 1
                for v74 in range(v46):
                    for v71 in range(v46):
                        for v33 in range(v46):
                            if v78[v71] == 1 and v37[v71 * 12 + v33] == 1:
                                v78[v33] = 1
                v30 = 0
                for v45 in range(v46):
                    v30 += v78[v45]
                v32 = 0
                v66 = 0
                for v87 in range(v30):
                    v83 = -1
                    for v12 in range(v46):
                        if v78[v12] == 1 and v24[v12] == 0:
                            v79 = 1
                            for v33 in range(v46):
                                if v37[v12 * 12 + v33] == 1 and v24[v33] == 0:
                                    v79 = 0
                            if v79 == 1:
                                if v83 < 0:
                                    v83 = v12
                                else:
                                    v52 = 0
                                    v42 = 1
                                    v23 = min(v72[v12], v72[v83])
                                    for v18 in range(v23):
                                        if v42 == 1 and v73[v12 * 80 + v18] != v73[v83 * 80 + v18]:
                                            if v73[v12 * 80 + v18] < v73[v83 * 80 + v18]:
                                                v52 = 1
                                            v42 = 0
                                    if v42 == 1 and v72[v12] < v72[v83]:
                                        v52 = 1
                                    if v52 == 1:
                                        v83 = v12
                    if v83 < 0:
                        v32 = 1
                        break
                    v67[v66] = v83
                    v66 += 1
                    v24[v83] = 1
                if v32 == 1:
                    emit('CYCLE')
                else:
                    v30 = 0
                    for v87 in range(v66):
                        if v36[v67[v87]] > 0:
                            v30 += 1
                    emit('BUILD')
                    emit(v30)
                    for v87 in range(v66):
                        v45 = v67[v87]
                        if v36[v45] > 0:
                            for v33 in range(v46):
                                v78[v33] = 0
                            v78[v45] = 1
                            for v74 in range(v46):
                                for v71 in range(v46):
                                    for v33 in range(v46):
                                        if v78[v71] == 1 and v37[v71 * 12 + v33] == 1:
                                            v78[v33] = 1
                            v93 = 0
                            for v33 in range(v46):
                                if v78[v33] == 1:
                                    v93 += v29[v33]
                            v5 += 1
                            v6[v45] = v5
                            v11[v45] = v93
                            v36[v45] = 0
                            emit(v45)
                            emit(v5)
                            emit(v93)
                    emit('TOTAL')
                    emit(v11[v49])
        elif v51 == 8:
            v30 = 0
            for v45 in range(v46):
                if v0[v45] == 1:
                    v30 += 1
            emit('STATE')
            emit(v47)
            emit(v5)
            emit(v30)
            for v45 in range(v46):
                if v0[v45] == 1:
                    emit(v45)
                    v86()
                    for v18 in range(v72[v45]):
                        v38(v73[v45 * 80 + v18])
                    emit(v29[v45])
                    emit(v70[v45])
                    emit(v36[v45])
                    emit(v6[v45])
                    emit(v11[v45])
                    v30 = 0
                    for v33 in range(v46):
                        v30 += v37[v45 * 12 + v33]
                    emit(v30)
                    for v33 in range(v46):
                        if v37[v45 * 12 + v33] == 1:
                            emit(v33)
            v30 = 0
            for v1 in range(4):
                if v2[v1] > 0:
                    v30 += 1
            emit('ALIASES')
            emit(v30)
            for v1 in range(4):
                if v2[v1] > 0:
                    emit(v1)
                    v86()
                    for v18 in range(v2[v1]):
                        v38(v3[v1 * 80 + v18])
            v30 = 0
            for v85 in range(4):
                if v9[v85] > 0:
                    v30 += 1
            emit('CACHE')
            emit(v30)
            v62 = 0
            for v87 in range(v30):
                v84 = -1
                for v85 in range(4):
                    if v9[v85] > 0 and v7[v85] > v62:
                        if v84 < 0 or v7[v85] < v7[v84]:
                            v84 = v85
                v62 = v7[v84]
                v86()
                for v18 in range(v9[v84]):
                    v38(v10[v84 * 80 + v18])
                emit(v8[v84])
        elif v51 == 9:
            if v49 >= 0:
                v81 = 1
                if v61[0] != v61[1]:
                    v81 = 0
                else:
                    for v18 in range(v61[0]):
                        if v60[v18] != v60[80 + v18]:
                            v81 = 0
                v20 = 0
                if v61[1] == 1:
                    v20 = 1
                for v45 in range(v46):
                    if v0[v45] == 1 and v45 != v49:
                        v23 = min(v61[1], v72[v45])
                        v41 = 1
                        for v18 in range(v23):
                            if v60[80 + v18] != v73[v45 * 80 + v18]:
                                v41 = 0
                        if v41 == 1:
                            if v61[1] == v72[v45]:
                                v20 = 1
                            elif v61[1] < v72[v45]:
                                if v73[v45 * 80 + v23] == 47:
                                    v20 = 1
                            elif v60[80 + v23] == 47:
                                v20 = 1
                if v81 == 1:
                    emit('NOOP')
                    emit(v49)
                elif v20 == 1:
                    emit('COLLISION')
                else:
                    v72[v49] = v61[1]
                    for v18 in range(v61[1]):
                        v73[v49 * 80 + v18] = v60[80 + v18]
                    v70[v49] = v57
                    v17[v49] = 1
                    v56 = 1
                    emit('RENAMED')
                    emit(v49)
            else:
                v54 = 0
                for v45 in range(v46):
                    v55[v45] = 0
                    if v0[v45] == 1 and v72[v45] > v61[0]:
                        v50 = 1
                        for v18 in range(v61[0]):
                            if v73[v45 * 80 + v18] != v60[v18]:
                                v50 = 0
                        if v73[v45 * 80 + v61[0]] != 47:
                            v50 = 0
                        if v50 == 1:
                            v55[v45] = 1
                            v54 += 1
                v81 = 1
                v34 = 0
                if v61[0] != v61[1]:
                    v81 = 0
                for v18 in range(min(v61[0], v61[1])):
                    if v60[v18] != v60[80 + v18]:
                        v81 = 0
                if v61[1] > v61[0]:
                    v34 = 1
                    for v18 in range(v61[0]):
                        if v60[v18] != v60[80 + v18]:
                            v34 = 0
                    if v60[80 + v61[0]] != 47:
                        v34 = 0
                if v61[0] == 1 or v61[1] == 1:
                    emit('ROOT')
                elif v54 == 0:
                    emit('MISS')
                elif v81 == 1:
                    emit('SAME')
                elif v34 == 1:
                    emit('CYCLE')
                else:
                    v92 = 0
                    for v45 in range(v46):
                        v15[v45] = v72[v45]
                        if v55[v45] == 1:
                            v15[v45] = v61[1] + v72[v45] - v61[0]
                        if v15[v45] > 64:
                            v92 = 1
                        else:
                            for v18 in range(v15[v45]):
                                if v55[v45] == 0:
                                    v16[v45 * 80 + v18] = v73[v45 * 80 + v18]
                                elif v18 < v61[1]:
                                    v16[v45 * 80 + v18] = v60[80 + v18]
                                else:
                                    v16[v45 * 80 + v18] = v73[v45 * 80 + v18 - v61[1] + v61[0]]
                    for v1 in range(4):
                        v50 = 1
                        if v2[v1] < v61[0]:
                            v50 = 0
                        else:
                            for v18 in range(v61[0]):
                                if v3[v1 * 80 + v18] != v60[v18]:
                                    v50 = 0
                            if v2[v1] > v61[0] and v3[v1 * 80 + v61[0]] != 47:
                                v50 = 0
                        v13[v1] = v2[v1]
                        if v50 == 1:
                            v13[v1] = v61[1] + v2[v1] - v61[0]
                        if v13[v1] > 64:
                            v92 = 1
                        else:
                            for v18 in range(v13[v1]):
                                if v50 == 0:
                                    v14[v1 * 80 + v18] = v3[v1 * 80 + v18]
                                elif v18 < v61[1]:
                                    v14[v1 * 80 + v18] = v60[80 + v18]
                                else:
                                    v14[v1 * 80 + v18] = v3[v1 * 80 + v18 - v61[1] + v61[0]]
                    v20 = 0
                    if v92 == 0:
                        for v45 in range(v46):
                            if v0[v45] == 1:
                                for v68 in range(v45 + 1, v46):
                                    if v0[v68] == 1:
                                        v23 = min(v15[v45], v15[v68])
                                        v41 = 1
                                        for v18 in range(v23):
                                            if v16[v45 * 80 + v18] != v16[v68 * 80 + v18]:
                                                v41 = 0
                                        if v41 == 1:
                                            if v15[v45] == v15[v68]:
                                                v20 = 1
                                            elif v15[v45] < v15[v68]:
                                                if v16[v68 * 80 + v23] == 47:
                                                    v20 = 1
                                            elif v16[v45 * 80 + v23] == 47:
                                                v20 = 1
                    if v92 == 1:
                        emit('LONG')
                    elif v20 == 1:
                        emit('COLLISION')
                    else:
                        for v45 in range(v46):
                            if v55[v45] == 1:
                                v72[v45] = v15[v45]
                                for v18 in range(v72[v45]):
                                    v73[v45 * 80 + v18] = v16[v45 * 80 + v18]
                                v70[v45] = v57
                                v17[v45] = 1
                        for v1 in range(4):
                            v2[v1] = v13[v1]
                            for v18 in range(v2[v1]):
                                v3[v1 * 80 + v18] = v14[v1 * 80 + v18]
                        v56 = 1
                        emit('MOVED')
                        emit(v54)
                        for v45 in range(v46):
                            if v55[v45] == 1:
                                emit(v45)
        if v56 == 1:
            v47 = v57
            for v74 in range(v46):
                for v71 in range(v46):
                    for v33 in range(v46):
                        if v37[v71 * 12 + v33] == 1 and v17[v33] == 1:
                            v17[v71] = 1
            for v45 in range(v46):
                if v0[v45] == 1 and v17[v45] == 1 and (v36[v45] == 0):
                    v36[v45] = v47
            for v85 in range(4):
                v9[v85] = 0
    return " ".join(v69)
