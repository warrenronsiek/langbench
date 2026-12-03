export function solve(line) {
    const v29 = [];
    const v42 = line.trim().split(/\s+/).map(Number);
    let v0 = 0;
    let v1 = 0;
    let v2 = 0;
    let v6 = 0;
    let v7 = 0;
    let v9 = 0;
    let v10 = 0;
    let v16 = 0;
    let v20 = 0;
    let v21 = 0;
    let v23 = 0;
    let v24 = 0;
    let v25 = 0;
    let v26 = 0;
    let v27 = 0;
    let v28 = 0;
    let v30 = 0;
    let v31 = 0;
    let v32 = 0;
    let v33 = 0;
    let v34 = 0;
    let v35 = 0;
    let v36 = 0;
    let v37 = 0;
    let v40 = 0;
    let v41 = 0;
    let v43 = 0;
    let v44 = 0;
    const v8 = Array(6).fill(0);
    const v22 = Array(6).fill(0);
    const v17 = Array(6).fill(0);
    const v18 = Array(96).fill(0);
    const v19 = Array(6).fill(0);
    const v4 = Array(6).fill(0);
    const v5 = Array(6).fill(0);
    const v3 = Array(6).fill(0);
    const v11 = Array(6).fill(0);
    const v15 = Array(6).fill(0);
    const v14 = Array(6).fill(0);
    const v39 = Array(32).fill(0);
    const v38 = Array(32).fill(0);
    v7 = v42[0];
    v27 = v42[1];
    for (v6 = 0; v6 < v7; v6++) {
        v22[v6] = v42[(2 + v6)];
    }
    v10 = (2 + v7);
    for (v28 = 0; v28 < v27; v28++) {
        v35 = v42[v10];
        v30 = v42[(v10 + 1)];
        v31 = (v10 + 2);
        v10 = (v31 + v30);
        v9 = 0;
        if (v35 == 0) {
            v6 = v42[v31];
            v8[v6] = 0;
            v22[v6] = v42[(v31 + 1)];
            v17[v6] = 0;
            v19[v6] += 1;
            v9 = (1 << v6);
            v29.push(String("W"));
            v29.push(String(v6));
            v29.push(String(v19[v6]));
        }
        else {
            if (v35 == 1) {
                v6 = v42[v31];
                v8[v6] = 1;
                v17[v6] = v42[(v31 + 1)];
                for (v41 = 0; v41 < v17[v6]; v41++) {
                    v18[((v6 * 16) + v41)] = v42[((v31 + 2) + v41)];
                }
                v19[v6] += 1;
                v9 = (1 << v6);
                v29.push(String("W"));
                v29.push(String(v6));
                v29.push(String(v19[v6]));
            }
            else {
                if (v35 == 2) {
                    v33 = v42[v31];
                }
                else {
                    if ((v35 == 3) || (v35 == 5)) {
                        v9 = 0;
                    }
                    else {
                        if (v35 == 4) {
                            v6 = v42[v31];
                            v29.push(String("C"));
                            if (v19[v6] == v42[(v31 + 1)]) {
                                v8[v6] = 0;
                                v22[v6] = v42[(v31 + 2)];
                                v17[v6] = 0;
                                v19[v6] += 1;
                                v9 = (1 << v6);
                                v29.push(String(1));
                            }
                            else {
                                v29.push(String(0));
                            }
                            v29.push(String(v19[v6]));
                        }
                        else {
                            v29.push(String("U"));
                            v29.push(String(v35));
                        }
                    }
                }
            }
        }
        for (v6 = 0; v6 < v7; v6++) {
            v11[v6] = (1 << v6);
            if (v8[v6] == 1) {
                for (v41 = 0; v41 < v17[v6]; v41++) {
                    v40 = v18[((v6 * 16) + v41)];
                    if ((v40 >= 100) && (v40 < (100 + v7))) {
                        v11[v6] |= (1 << (v40 - 100));
                    }
                }
            }
        }
        for (v32 = 0; v32 < v7; v32++) {
            for (v6 = 0; v6 < v7; v6++) {
                if ((v11[v6] & (1 << v32)) != 0) {
                    v11[v6] |= v11[v32];
                }
            }
        }
        if (v35 == 2) {
            for (v6 = 0; v6 < v7; v6++) {
                v14[v6] = 0;
                v15[v6] = 0;
                if (v8[v6] == 0) {
                    v14[v6] = 1;
                    v15[v6] = v22[v6];
                }
            }
            for (v16 = 0; v16 < v7; v16++) {
                for (v6 = 0; v6 < v7; v6++) {
                    if (v14[v6] != 0) {
                        continue;
                    }
                    v34 = 1;
                    for (v41 = 0; v41 < v17[v6]; v41++) {
                        v40 = v18[((v6 * 16) + v41)];
                        if ((v40 >= 100) && (v40 < (100 + v7))) {
                            if (v14[(v40 - 100)] == 0) {
                                v34 = 0;
                            }
                        }
                    }
                    if (v34 == 0) {
                        continue;
                    }
                    v37 = 0;
                    v24 = 0;
                    for (v41 = 0; v41 < v17[v6]; v41++) {
                        v40 = v18[((v6 * 16) + v41)];
                        if (v24 != 0) {
                            continue;
                        }
                        if (v40 < 100) {
                            v39[v37] = v40;
                            v38[v37] = 1;
                            v37 += 1;
                        }
                        else {
                            if (v40 < 200) {
                                v39[v37] = v15[(v40 - 100)];
                                v38[v37] = v14[(v40 - 100)];
                                v37 += 1;
                            }
                            else {
                                v2 = 2;
                                if ((v40 == 206) || (v40 == 210)) {
                                    v2 = 3;
                                }
                                if (v40 == 209) {
                                    v2 = 1;
                                }
                                if (v37 < v2) {
                                    v24 = 1;
                                    continue;
                                }
                                v21 = (v37 - v2);
                                v20 = v39[v21];
                                v36 = v39[((v21 + v2) - 1)];
                                v0 = 1;
                                for (v26 = 0; v26 < v2; v26++) {
                                    if ((v0 == 1) && (v38[(v21 + v26)] != 1)) {
                                        v0 = v38[(v21 + v26)];
                                    }
                                }
                                v1 = 0;
                                if (v0 == 1) {
                                    if (v40 == 200) {
                                        v1 = (v20 + v36);
                                    }
                                    else {
                                        if (v40 == 201) {
                                            v1 = (v20 - v36);
                                        }
                                        else {
                                            if (v40 == 202) {
                                                v1 = (v20 * v36);
                                            }
                                            else {
                                                if (v40 == 203) {
                                                    if (v36 == 0) {
                                                        v0 = 2;
                                                    }
                                                    else {
                                                        v1 = Math.trunc(v20 / v36);
                                                    }
                                                }
                                                else {
                                                    if (v40 == 204) {
                                                        v1 = Math.min(v20, v36);
                                                    }
                                                    else {
                                                        if (v40 == 205) {
                                                            v1 = Math.max(v20, v36);
                                                        }
                                                        else {
                                                            if (v40 == 206) {
                                                                if (v20 != 0) {
                                                                    v1 = v39[(v21 + 1)];
                                                                }
                                                                else {
                                                                    v1 = v36;
                                                                }
                                                            }
                                                            else {
                                                                if (v40 == 207) {
                                                                    if (v20 == v36) {
                                                                        v1 = 1;
                                                                    }
                                                                }
                                                                else {
                                                                    if (v40 == 208) {
                                                                        if (v20 < v36) {
                                                                            v1 = 1;
                                                                        }
                                                                    }
                                                                    else {
                                                                        if (v40 == 209) {
                                                                            v1 = v20;
                                                                            if (v20 < 0) {
                                                                                v1 = (-v20);
                                                                            }
                                                                        }
                                                                        else {
                                                                            if (v40 == 210) {
                                                                                v23 = Math.min(v39[(v21 + 1)], v36);
                                                                                v43 = Math.max(v39[(v21 + 1)], v36);
                                                                                v1 = Math.max(v23, Math.min(v43, v20));
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                        }
                                    }
                                    v1 = Math.max((-1000), Math.min(1000, v1));
                                }
                                v37 = (v21 + 1);
                                v39[v21] = v1;
                                v38[v21] = v0;
                            }
                        }
                    }
                    if ((v24 != 0) || (v37 != 1)) {
                        v14[v6] = 3;
                    }
                    else {
                        v14[v6] = v38[0];
                        v15[v6] = v39[0];
                    }
                }
            }
            for (v6 = 0; v6 < v7; v6++) {
                if (v14[v6] == 0) {
                    v14[v6] = 4;
                }
            }
        }
        for (v6 = 0; v6 < v7; v6++) {
            if ((v11[v6] & v9) != 0) {
                v4[v6] = 0;
            }
        }
        if (v35 == 2) {
            v44 = v4[v33];
            v25 = 0;
            if (v44 == 0) {
                for (v6 = 0; v6 < v7; v6++) {
                    if ((v11[v33] & (1 << v6)) != 0) {
                        if (v4[v6] == 0) {
                            v25 += 1;
                            v4[v6] = 1;
                            v3[v6] = v14[v6];
                            v5[v6] = v15[v6];
                        }
                    }
                }
            }
            v29.push(String("E"));
            v29.push(String(v33));
            v29.push(String(v3[v33]));
            v29.push(String(v5[v33]));
            v29.push(String(v44));
            v29.push(String(v25));
        }
        else {
            if (v35 == 3) {
                v29.push(String("S"));
                v29.push(String(v7));
                for (v6 = 0; v6 < v7; v6++) {
                    v29.push(String(v19[v6]));
                    v29.push(String(v4[v6]));
                    if (v4[v6] != 0) {
                        v29.push(String(v3[v6]));
                        v29.push(String(v5[v6]));
                    }
                    else {
                        v29.push(String(0));
                        v29.push(String(0));
                    }
                }
            }
            else {
                if (v35 == 5) {
                    v29.push(String("A"));
                    v29.push(String(v7));
                    for (v6 = 0; v6 < v7; v6++) {
                        v29.push(String(v11[v6]));
                    }
                }
            }
        }
    }
    v29.push(String("F"));
    v29.push(String(v7));
    for (v6 = 0; v6 < v7; v6++) {
        v29.push(String(v8[v6]));
        v29.push(String(v17[v6]));
        v29.push(String(v19[v6]));
        v29.push(String(v4[v6]));
        if (v4[v6] != 0) {
            v29.push(String(v3[v6]));
            v29.push(String(v5[v6]));
        }
        else {
            v29.push(String(0));
            v29.push(String(0));
        }
        if (v8[v6] == 0) {
            v29.push(String(v22[v6]));
        }
        else {
            for (v41 = 0; v41 < v17[v6]; v41++) {
                v29.push(String(v18[((v6 * 16) + v41)]));
            }
        }
    }
    return v29.join(" ");
}
