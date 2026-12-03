# Workspace index, legacy command protocol (one independent batch per line).
# First token: command count. Remaining records:
# 0 UPSERT path content; 1 REMOVE path; 2 LINK owner dependency; 3 UNLINK owner dependency;
# 4 ALIAS alias_id prefix; 5 LOOKUP path; 6 DIRTY; 7 BUILD path; 8 STATE; 9 RENAME from to.
# The implementation below is the definition of existing behavior and receipts.
# Paths are ASCII tokens. Directories are implicit; file IDs never recycle.
def solve(line):
    v60 = []
    def emit(value):
        v60.append(str(value))
    parts = line.split()
    v82 = [int(part) if part.lstrip("-").isdigit() else 0 for part in parts]
    v81 = []
    v80 = []
    v15 = []
    for part in parts:
        v81.append(len(v15))
        v80.append(len(part))
        v15.extend(map(ord, part))
    def v77():
        v60.append("")
    def v33(value):
        v60[-1] += chr(value)
    def quotient(left, right):
        return int(left / right)
    v17 = v82[0]
    v27 = 1
    v42 = 0
    v5 = 0
    v41 = 0
    v47 = 0
    v0 = [0] * 12
    v64 = [0] * 960
    v63 = [0] * 12
    v25 = [0] * 12
    v61 = [0] * 12
    v31 = [0] * 12
    v6 = [0] * 12
    v11 = [0] * 12
    v32 = [0] * 144
    v3 = [0] * 320
    v2 = [0] * 4
    v10 = [0] * 320
    v9 = [0] * 4
    v8 = [0] * 4
    v7 = [0] * 4
    v13 = [0] * 12
    v57 = [0] * 2
    v52 = [0] * 160
    v53 = [0] * 2
    v71 = [0] * 2
    v38 = [0] * 192
    v50 = [0] * 192
    v24 = [0] * 96
    v69 = [0] * 12
    v20 = [0] * 12
    v59 = [0] * 12
    v85 = [0] * 12
    for v18 in range(v17):
        v45 = v82[v27]
        v27 += 1
        v56 = 0
        v4 = 0
        if v45 == 0:
            v57[0] = v27
            v4 = v82[v27 + 1]
            v56 = 1
            v27 += 2
        elif v45 == 1 or v45 == 5 or v45 == 7:
            v57[0] = v27
            v56 = 1
            v27 += 1
        elif v45 == 2 or v45 == 3 or v45 == 9:
            v57[0] = v27
            v57[1] = v27 + 1
            v56 = 2
            v27 += 2
        elif v45 == 4:
            v4 = v82[v27]
            v57[0] = v27 + 1
            v56 = 1
            v27 += 2
        v84 = 1
        for v55 in range(v56):
            v79 = v57[v55]
            v68 = v81[v79]
            v67 = v80[v79]
            v39 = 0
            v66 = 0
            if v15[v68] == 64:
                v1 = v15[v68 + 1] - 48
                if v2[v1] == 0:
                    v84 = 0
                else:
                    for v14 in range(v2[v1]):
                        v38[v39] = v3[v1 * 80 + v14]
                        v39 += 1
                v66 = 2
            for v14 in range(v66, v67):
                v38[v39] = v15[v68 + v14]
                v39 += 1
            v51 = 1
            v50[0] = 47
            v21 = 0
            v73 = 0
            while v73 < v39:
                if v38[v73] == 47:
                    v73 += 1
                    continue
                v23 = v73
                while v73 < v39 and v38[v73] != 47:
                    v73 += 1
                v22 = v73 - v23
                if v22 == 1 and v38[v23] == 46:
                    continue
                if v22 == 2 and v38[v23] == 46 and (v38[v23 + 1] == 46):
                    if v21 > 0:
                        v21 -= 1
                        v51 = v24[v21]
                    continue
                v24[v21] = v51
                v21 += 1
                if v51 > 1:
                    v50[v51] = 47
                    v51 += 1
                for v14 in range(v23, v23 + v22):
                    v50[v51] = v38[v14]
                    v51 += 1
            if v51 > 64:
                v84 = 0
            else:
                v53[v55] = v51
                for v14 in range(v51):
                    v52[v55 * 80 + v14] = v50[v14]
            v71[v55] = -1
            for v40 in range(v41):
                v36 = 1
                if v0[v40] == 0 or v63[v40] != v51:
                    v36 = 0
                else:
                    for v14 in range(v51):
                        if v64[v40 * 80 + v14] != v50[v14]:
                            v36 = 0
                if v36 == 1:
                    v71[v55] = v40
        for v40 in range(v41):
            v13[v40] = 0
        v48 = 0
        v49 = v42 + 1
        if v84 == 0:
            emit('ERR')
            continue
        v44 = -1
        if v56 > 0:
            v44 = v71[0]
        if v45 == 0:
            v16 = 0
            if v53[0] == 1:
                v16 = 1
            if v44 < 0:
                for v40 in range(v41):
                    if v0[v40] == 1:
                        v19 = min(v53[0], v63[v40])
                        v36 = 1
                        for v14 in range(v19):
                            if v52[v14] != v64[v40 * 80 + v14]:
                                v36 = 0
                        if v36 == 1:
                            if v53[0] < v63[v40] and v64[v40 * 80 + v19] == 47:
                                v16 = 1
                            if v63[v40] < v53[0] and v52[v19] == 47:
                                v16 = 1
            if v16 == 1:
                emit('COLLISION')
            elif v44 < 0 and v41 == 12:
                emit('FULL')
            elif v44 >= 0 and v25[v44] == v4:
                emit('NOOP')
                emit(v44)
            else:
                if v44 < 0:
                    v44 = v41
                    v41 += 1
                    v0[v44] = 1
                    v63[v44] = v53[0]
                    for v14 in range(v53[0]):
                        v64[v44 * 80 + v14] = v52[v14]
                v25[v44] = v4
                v61[v44] = v49
                v13[v44] = 1
                v48 = 1
                emit('PUT')
                emit(v44)
        elif v45 == 1:
            if v44 < 0:
                emit('MISS')
            else:
                v13[v44] = 1
                for v40 in range(v41):
                    if v32[v40 * 12 + v44] == 1:
                        v13[v40] = 1
                        v61[v40] = v49
                    v32[v40 * 12 + v44] = 0
                    v32[v44 * 12 + v40] = 0
                v0[v44] = 0
                v48 = 1
                emit('REMOVE')
                emit(v44)
        elif v45 == 2 or v45 == 3:
            v29 = v71[1]
            if v44 < 0 or v29 < 0:
                emit('MISS')
            else:
                v30 = 0
                if v45 == 2:
                    v30 = 1
                if v32[v44 * 12 + v29] == v30:
                    emit('NOOP')
                else:
                    v32[v44 * 12 + v29] = v30
                    v61[v44] = v49
                    v13[v44] = 1
                    v48 = 1
                    emit('EDGE')
                emit(v44)
                emit(v29)
        elif v45 == 4:
            v36 = 1
            if v2[v4] != v53[0]:
                v36 = 0
            else:
                for v14 in range(v53[0]):
                    if v3[v4 * 80 + v14] != v52[v14]:
                        v36 = 0
            if v36 == 1:
                emit('NOOP')
            else:
                v2[v4] = v53[0]
                for v14 in range(v53[0]):
                    v3[v4 * 80 + v14] = v52[v14]
                v48 = 1
                emit('ALIAS')
            emit(v4)
        elif v45 == 5:
            v43 = -1
            for v76 in range(4):
                v36 = 1
                if v9[v76] != v53[0]:
                    v36 = 0
                else:
                    for v14 in range(v53[0]):
                        if v10[v76 * 80 + v14] != v52[v14]:
                            v36 = 0
                if v36 == 1:
                    v43 = v76
            v47 += 1
            emit('LOOK')
            if v43 >= 0:
                emit(v8[v43])
                emit('HIT')
            else:
                emit(v44)
                emit('MISS')
                for v76 in range(4):
                    if v9[v76] == 0 and v43 < 0:
                        v43 = v76
                if v43 < 0:
                    v43 = 0
                    for v76 in range(4):
                        if v7[v76] < v7[v43]:
                            v43 = v76
                v9[v43] = v53[0]
                v8[v43] = v44
                for v14 in range(v53[0]):
                    v10[v43 * 80 + v14] = v52[v14]
            v7[v43] = v47
        elif v45 == 6:
            v26 = 0
            for v40 in range(v41):
                v85[v40] = 0
                if v0[v40] == 1 and v31[v40] > 0:
                    v26 += 1
            emit('DIRTY')
            emit(v26)
            for v78 in range(v26):
                v74 = -1
                for v12 in range(v41):
                    if v0[v12] == 1 and v31[v12] > 0 and (v85[v12] == 0):
                        if v74 < 0:
                            v74 = v12
                        else:
                            v46 = 0
                            v37 = 1
                            v19 = min(v63[v12], v63[v74])
                            for v14 in range(v19):
                                if v37 == 1 and v64[v12 * 80 + v14] != v64[v74 * 80 + v14]:
                                    if v64[v12 * 80 + v14] < v64[v74 * 80 + v14]:
                                        v46 = 1
                                    v37 = 0
                            if v37 == 1 and v63[v12] < v63[v74]:
                                v46 = 1
                            if v31[v12] < v31[v74] or (v31[v12] == v31[v74] and v46 == 1):
                                v74 = v12
                v85[v74] = 1
                emit(v74)
                emit(v31[v74])
                emit(v61[v74])
                v77()
                for v14 in range(v63[v74]):
                    v33(v64[v74 * 80 + v14])
        elif v45 == 7:
            if v44 < 0:
                emit('MISS')
            else:
                for v40 in range(v41):
                    v69[v40] = 0
                    v20[v40] = 0
                v69[v44] = 1
                for v65 in range(v41):
                    for v62 in range(v41):
                        for v29 in range(v41):
                            if v69[v62] == 1 and v32[v62 * 12 + v29] == 1:
                                v69[v29] = 1
                v26 = 0
                for v40 in range(v41):
                    v26 += v69[v40]
                v28 = 0
                v58 = 0
                for v78 in range(v26):
                    v74 = -1
                    for v12 in range(v41):
                        if v69[v12] == 1 and v20[v12] == 0:
                            v70 = 1
                            for v29 in range(v41):
                                if v32[v12 * 12 + v29] == 1 and v20[v29] == 0:
                                    v70 = 0
                            if v70 == 1:
                                if v74 < 0:
                                    v74 = v12
                                else:
                                    v46 = 0
                                    v37 = 1
                                    v19 = min(v63[v12], v63[v74])
                                    for v14 in range(v19):
                                        if v37 == 1 and v64[v12 * 80 + v14] != v64[v74 * 80 + v14]:
                                            if v64[v12 * 80 + v14] < v64[v74 * 80 + v14]:
                                                v46 = 1
                                            v37 = 0
                                    if v37 == 1 and v63[v12] < v63[v74]:
                                        v46 = 1
                                    if v46 == 1:
                                        v74 = v12
                    if v74 < 0:
                        v28 = 1
                        break
                    v59[v58] = v74
                    v58 += 1
                    v20[v74] = 1
                if v28 == 1:
                    emit('CYCLE')
                else:
                    v26 = 0
                    for v78 in range(v58):
                        if v31[v59[v78]] > 0:
                            v26 += 1
                    emit('BUILD')
                    emit(v26)
                    for v78 in range(v58):
                        v40 = v59[v78]
                        if v31[v40] > 0:
                            for v29 in range(v41):
                                v69[v29] = 0
                            v69[v40] = 1
                            for v65 in range(v41):
                                for v62 in range(v41):
                                    for v29 in range(v41):
                                        if v69[v62] == 1 and v32[v62 * 12 + v29] == 1:
                                            v69[v29] = 1
                            v83 = 0
                            for v29 in range(v41):
                                if v69[v29] == 1:
                                    v83 += v25[v29]
                            v5 += 1
                            v6[v40] = v5
                            v11[v40] = v83
                            v31[v40] = 0
                            emit(v40)
                            emit(v5)
                            emit(v83)
                    emit('TOTAL')
                    emit(v11[v44])
        elif v45 == 8:
            v26 = 0
            for v40 in range(v41):
                if v0[v40] == 1:
                    v26 += 1
            emit('STATE')
            emit(v42)
            emit(v5)
            emit(v26)
            for v40 in range(v41):
                if v0[v40] == 1:
                    emit(v40)
                    v77()
                    for v14 in range(v63[v40]):
                        v33(v64[v40 * 80 + v14])
                    emit(v25[v40])
                    emit(v61[v40])
                    emit(v31[v40])
                    emit(v6[v40])
                    emit(v11[v40])
                    v26 = 0
                    for v29 in range(v41):
                        v26 += v32[v40 * 12 + v29]
                    emit(v26)
                    for v29 in range(v41):
                        if v32[v40 * 12 + v29] == 1:
                            emit(v29)
            v26 = 0
            for v1 in range(4):
                if v2[v1] > 0:
                    v26 += 1
            emit('ALIASES')
            emit(v26)
            for v1 in range(4):
                if v2[v1] > 0:
                    emit(v1)
                    v77()
                    for v14 in range(v2[v1]):
                        v33(v3[v1 * 80 + v14])
            v26 = 0
            for v76 in range(4):
                if v9[v76] > 0:
                    v26 += 1
            emit('CACHE')
            emit(v26)
            v54 = 0
            for v78 in range(v26):
                v75 = -1
                for v76 in range(4):
                    if v9[v76] > 0 and v7[v76] > v54:
                        if v75 < 0 or v7[v76] < v7[v75]:
                            v75 = v76
                v54 = v7[v75]
                v77()
                for v14 in range(v9[v75]):
                    v33(v10[v75 * 80 + v14])
                emit(v8[v75])
        elif v45 == 9:
            if v44 < 0:
                emit('MISS')
            else:
                v72 = 1
                if v53[0] != v53[1]:
                    v72 = 0
                else:
                    for v14 in range(v53[0]):
                        if v52[v14] != v52[80 + v14]:
                            v72 = 0
                v16 = 0
                if v53[1] == 1:
                    v16 = 1
                for v40 in range(v41):
                    if v0[v40] == 1 and v40 != v44:
                        v19 = min(v53[1], v63[v40])
                        v36 = 1
                        for v14 in range(v19):
                            if v52[80 + v14] != v64[v40 * 80 + v14]:
                                v36 = 0
                        if v36 == 1:
                            if v53[1] == v63[v40]:
                                v16 = 1
                            elif v53[1] < v63[v40]:
                                if v64[v40 * 80 + v19] == 47:
                                    v16 = 1
                            elif v52[80 + v19] == 47:
                                v16 = 1
                if v72 == 1:
                    emit('NOOP')
                    emit(v44)
                elif v16 == 1:
                    emit('COLLISION')
                else:
                    v63[v44] = v53[1]
                    for v14 in range(v53[1]):
                        v64[v44 * 80 + v14] = v52[80 + v14]
                    v61[v44] = v49
                    v13[v44] = 1
                    v48 = 1
                    emit('RENAMED')
                    emit(v44)
        if v48 == 1:
            v42 = v49
            for v65 in range(v41):
                for v62 in range(v41):
                    for v29 in range(v41):
                        if v32[v62 * 12 + v29] == 1 and v13[v29] == 1:
                            v13[v62] = 1
            for v40 in range(v41):
                if v0[v40] == 1 and v13[v40] == 1 and (v31[v40] == 0):
                    v31[v40] = v42
            for v76 in range(4):
                v9[v76] = 0
    return " ".join(v60)
