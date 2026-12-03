export function solve(line) {
    const v35 = line.trim().split(/\s+/).map(Number);
    const v2 = [];
    let v1 = 0;
    let v3 = 0;
    let v6 = 0;
    let v7 = 0;
    let v9 = 0;
    let v11 = 0;
    let v12 = 0;
    let v14 = 0;
    let v19 = 0;
    let v20 = 0;
    let v21 = 0;
    let v24 = 0;
    let v26 = 0;
    let v27 = 0;
    let v30 = 0;
    let v34 = 0;
    let v36 = 0;
    const v17 = new Array(36).fill(0);
    const v25 = new Array(6).fill(0);
    const v33 = new Array(12).fill(0);
    const v31 = new Array(12).fill(0);
    const v29 = new Array(12).fill(0);
    const v22 = new Array(12).fill(0);
    const v23 = new Array(60).fill(0);
    const v0 = new Array(12).fill(0);
    const v18 = new Array(6).fill(0);
    const v13 = new Array(12).fill(0);
    const v8 = new Array(49).fill(0);
    v2.push(0);
    v27 = v35[0];
    v9 = v35[1];
    v30 = v35[2];
    v14 = v35[3];
    v6 = 4;
    v17.fill(0);
    v25.fill(0);
    v33.fill(0);
    v31.fill(0);
    v29.fill(0);
    v22.fill(0);
    v23.fill(0);
    v0.fill(0);
    v18.fill(0);
    v13.fill(0);
    v8.fill(0);
    for (let v10 = 0; v10 < v9; v10++) {
        v17[((v35[v6] * 6) + v35[(v6 + 1)])] = 1;
        v6 += 2;
    }
    for (let v32 = 0; v32 < v30; v32++) {
        v33[v32] = v35[v6];
        v31[v32] = v35[(v6 + 1)];
        v29[v32] = v35[(v6 + 2)];
        v22[v32] = v35[(v6 + 3)];
        v0[v32] = 1;
        v6 += 4;
        for (let v21 = 0; v21 < v22[v32]; v21++) {
            v23[((v32 * 5) + v21)] = v35[v6];
            v6 += 1;
        }
    }
    v24 = 0;
    for (let v15 = 0; v15 < v14; v15++) {
        v11 = v35[v6];
        v12 = v35[(v6 + 1)];
        v26 = v35[(v6 + 2)];
        v20 = v35[(v6 + 3)];
        v6 += 4;
        for (let v19 = 0; v19 < v20; v19++) {
            v18[v19] = v35[v6];
            v6 += 1;
        }
        if ((v11 == 0)) {
            v17[((v12 * 6) + v26)] = 1;
        }
        if ((v11 == 1)) {
            v17[((v12 * 6) + v26)] = 0;
        }
        if ((v11 == 2)) {
            v0[v12] = 1;
        }
        if ((v11 == 3)) {
            v0[v12] = 0;
        }
        if ((v11 == 4)) {
            v24 += 1;
            for (let v28 = 0; v28 < v27; v28++) {
                v25[v28] = ((v28 == v12) ? 1 : 0);
            }
            for (let v5 = 0; v5 < v27; v5++) {
                for (let v28 = 0; v28 < v27; v28++) {
                    for (let v16 = 0; v16 < v27; v16++) {
                        if (((v25[v28] != 0) && (v17[((v28 * 6) + v16)] != 0))) {
                            v25[v16] = 1;
                        }
                    }
                }
            }
            v1 = 0;
            v7 = 0;
            v36 = 0;
            for (let v32 = 0; v32 < v30; v32++) {
                v13[v32] = 0;
                if (((v0[v32] != 0) && (v25[v33[v32]] != 0) && ((v29[v32] == v26) || (v29[v32] == 3)))) {
                    for (let v4 = 0; v4 < 49; v4++) {
                        v8[v4] = 0;
                    }
                    v21 = v22[v32];
                    while ((v21 >= 0)) {
                        v19 = v20;
                        while ((v19 >= 0)) {
                            v3 = ((v21 * 7) + v19);
                            if ((v21 == v22[v32])) {
                                v8[v3] = ((v19 == v20) ? 1 : 0);
                            }
                            else {
                                v34 = v23[((v32 * 5) + v21)];
                                if ((v34 == 5)) {
                                    v8[v3] = (((v8[(((v21 + 1) * 7) + v19)] != 0) || ((v19 < v20) && (v8[(v3 + 1)] != 0))) ? 1 : 0);
                                }
                                else {
                                    v8[v3] = (((v19 < v20) && ((v34 == 4) || (v34 == v18[v19])) && (v8[((((v21 + 1) * 7) + v19) + 1)] != 0)) ? 1 : 0);
                                }
                            }
                            v19 -= 1;
                        }
                        v21 -= 1;
                    }
                    if ((v8[0] != 0)) {
                        v13[v32] = 1;
                        v36 += 1;
                        if ((v31[v32] == 1)) {
                            v1 = 1;
                        }
                        else {
                            v7 = 1;
                        }
                    }
                }
            }
            v2.push((((v1 != 0) && !(v7 != 0)) ? 1 : 0));
            v2.push(v36);
            for (let v32 = 0; v32 < v30; v32++) {
                if ((v13[v32] != 0)) {
                    v2.push(v32);
                }
            }
        }
    }
    v2[0] = v24;
    return v2.join(' ');
}
