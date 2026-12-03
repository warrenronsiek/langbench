export function solve(line) {
    const v25 = [];
    const v33 = line.trim().split(/\s+/).map(Number);
    let v0 = 0;
    let v1 = 0;
    let v2 = 0;
    let v3 = 0;
    let v4 = 0;
    let v5 = 0;
    let v6 = 0;
    let v13 = 0;
    let v14 = 0;
    let v16 = 0;
    let v17 = 0;
    let v22 = 0;
    let v23 = 0;
    let v24 = 0;
    let v26 = 0;
    let v28 = 0;
    let v29 = 0;
    let v32 = 0;
    let v34 = 0;
    let v35 = 0;
    let v37 = 0;
    const v30 = Array(8).fill(0);
    const v31 = Array(16).fill(0);
    const v15 = Array(8).fill(0);
    const v7 = Array(24).fill(0);
    const v36 = Array(24).fill(0);
    const v27 = Array(8).fill(0);
    const v8 = Array(8).fill(0);
    const v11 = Array(8).fill(0);
    const v12 = Array(8).fill(0);
    const v21 = Array(8).fill(0);
    const v20 = Array(8).fill(0);
    const v18 = Array(8).fill(0);
    const v19 = Array(8).fill(0);
    v22 = v33[0];
    v1 = v33[1];
    v37 = v33[2];
    if (v22 != 0) {
        v25.push(String((-7)));
        return v25.join(" ");
    }
    v4 = 3;
    for (v0 = 0; v0 < v1; v0++) {
        v30[v0] = v33[v4];
        v4 += 1;
        for (v29 = 0; v29 < v30[v0]; v29++) {
            v31[((v0 * 2) + v29)] = v33[v4];
            v4 += 1;
        }
        v15[v0] = v33[v4];
        v4 += 1;
        for (v14 = 0; v14 < v15[v0]; v14++) {
            v6 = v33[v4];
            v35 = v33[(v4 + 1)];
            v4 += 2;
            v7[((v0 * 3) + v14)] = v6;
            v36[((v0 * 3) + v14)] = v35;
            v21[v0] = (v21[v0] | (v35 & (~v20[v0])));
            if (v6 >= 0) {
                v20[v0] = (v20[v0] | (1 << v6));
            }
        }
    }
    v27[0] = 1;
    for (v17 = 0; v17 < v1; v17++) {
        for (v0 = 0; v0 < v1; v0++) {
            if (v27[v0] == 1) {
                for (v29 = 0; v29 < v30[v0]; v29++) {
                    v27[v31[((v0 * 2) + v29)]] = 1;
                }
            }
        }
    }
    v28 = 0;
    for (v0 = 0; v0 < v1; v0++) {
        if (v27[v0] == 1) {
            v28 = (v28 | (1 << v0));
        }
    }
    for (v0 = 0; v0 < v1; v0++) {
        v8[v0] = v28;
        if (v27[v0] == 0) {
            v8[v0] = 0;
        }
    }
    v8[0] = 1;
    v3 = 1;
    while (v3 == 1) {
        v3 = 0;
        for (v0 = 1; v0 < v1; v0++) {
            if (v27[v0] == 1) {
                v16 = v28;
                for (v26 = 0; v26 < v1; v26++) {
                    if (v27[v26] == 1) {
                        for (v29 = 0; v29 < v30[v26]; v29++) {
                            if (v31[((v26 * 2) + v29)] == v0) {
                                v16 = (v16 & v8[v26]);
                            }
                        }
                    }
                }
                v34 = (v16 | (1 << v0));
                if (v34 != v8[v0]) {
                    v8[v0] = v34;
                    v3 = 1;
                }
            }
        }
    }
    for (v0 = 0; v0 < v1; v0++) {
        v12[v0] = (-2);
        if (v27[v0] == 1) {
            v12[v0] = (-1);
            for (v2 = 0; v2 < v1; v2++) {
                if ((v2 != v0) && ((v8[v0] & (1 << v2)) != 0)) {
                    v5 = 1;
                    for (v23 = 0; v23 < v1; v23++) {
                        if ((v23 != v0) && (v23 != v2) && ((v8[v0] & (1 << v23)) != 0) && ((v8[v23] & (1 << v2)) != 0)) {
                            v5 = 0;
                        }
                    }
                    if (v5 == 1) {
                        v12[v0] = v2;
                    }
                }
            }
            for (v32 = 0; v32 < v1; v32++) {
                if ((v27[v32] == 1) && ((v32 == v0) || ((v8[v32] & (1 << v0)) == 0))) {
                    for (v26 = 0; v26 < v1; v26++) {
                        if ((v27[v26] == 1) && ((v8[v26] & (1 << v0)) != 0)) {
                            for (v29 = 0; v29 < v30[v26]; v29++) {
                                if (v31[((v26 * 2) + v29)] == v32) {
                                    v11[v0] = (v11[v0] | (1 << v32));
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    v3 = 1;
    while (v3 == 1) {
        v3 = 0;
        for (v0 = 0; v0 < v1; v0++) {
            if (v27[v0] == 1) {
                v24 = 0;
                for (v29 = 0; v29 < v30[v0]; v29++) {
                    v24 = (v24 | v18[v31[((v0 * 2) + v29)]]);
                }
                v13 = (v21[v0] | (v24 & (~v20[v0])));
                if ((v13 != v18[v0]) || (v24 != v19[v0])) {
                    v3 = 1;
                    v18[v0] = v13;
                    v19[v0] = v24;
                }
            }
        }
    }
    v25.push(String(v1));
    v25.push(String(v28));
    for (v0 = 0; v0 < v1; v0++) {
        v25.push(String(v0));
        v25.push(String(v12[v0]));
        v25.push(String(v8[v0]));
        v25.push(String(v11[v0]));
        v25.push(String(v18[v0]));
        v25.push(String(v19[v0]));
    }
    return v25.join(" ");
}
