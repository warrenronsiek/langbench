export function solve(line) {
    const v41 = line.trim().split(/\s+/).map(Number);
    const v0 = [];
    let v2 = 0;
    let v7 = 0;
    let v9 = 0;
    let v12 = 0;
    let v13 = 0;
    let v15 = 0;
    let v16 = 0;
    let v20 = 0;
    let v21 = 0;
    let v25 = 0;
    let v29 = 0;
    let v37 = 0;
    let v38 = 0;
    let v39 = 0;
    let v40 = 0;
    let v42 = 0;
    const v14 = new Array(6).fill(0);
    const v28 = new Array(6).fill(0);
    const v26 = new Array(6).fill(0);
    const v34 = new Array(30).fill(0);
    const v36 = new Array(30).fill(0);
    const v32 = new Array(30).fill(0);
    const v35 = new Array(30).fill(0);
    const v33 = new Array(30).fill(0);
    const v30 = new Array(30).fill(0);
    const v1 = new Array(6).fill(0);
    const v24 = new Array(6).fill(0);
    const v11 = new Array(36).fill(0);
    const v4 = new Array(6).fill(0);
    const v18 = new Array(6).fill(0);
    v21 = v41[0];
    v25 = v41[1];
    v29 = v41[2];
    v7 = 3;
    v14.fill(0);
    v28.fill(0);
    v26.fill(0);
    v34.fill(0);
    v36.fill(0);
    v32.fill(0);
    v35.fill(0);
    v33.fill(0);
    v30.fill(0);
    v1.fill(0);
    v24.fill(0);
    v11.fill(0);
    v4.fill(0);
    v18.fill(0);
    for (let v22 = 0; v22 < v21; v22++) {
        v14[v22] = v41[v7];
        v26[v22] = 3;
        v7 += 1;
    }
    for (let v27 = 0; v27 < v25; v27++) {
        v20 = v41[v7];
        v28[v20] = Math.max(v28[v20], v41[(v7 + 1)]);
        v26[v20] = Math.min(v26[v20], v41[(v7 + 2)]);
        v7 += 3;
    }
    for (let v31 = 0; v31 < v29; v31++) {
        v34[v31] = v41[v7];
        v36[v31] = v41[(v7 + 1)];
        v32[v31] = v41[(v7 + 2)];
        v35[v31] = v41[(v7 + 3)];
        v33[v31] = v41[(v7 + 4)];
        v30[v31] = v41[(v7 + 5)];
        v7 += 6;
    }
    for (let v22 = 0; v22 < v21; v22++) {
        v1[v22] = (-1);
    }
    v9 = 0;
    v12 = 0;
    while ((v9 >= 0)) {
        v15 = (v1[v9] + 1);
        while ((v15 <= 3)) {
            if (((v15 == 0) || ((v14[v9] & (1 << (v15 - 1))) != 0))) {
                break;
            }
            v15 += 1;
        }
        if ((v15 > 3)) {
            v1[v9] = (-1);
            v9 -= 1;
            continue;
        }
        v1[v9] = v15;
        v42 = 1;
        for (let v22 = 0; v22 < (v9 + 1); v22++) {
            if (((v28[v22] > 0) && ((v1[v22] < v28[v22]) || (v1[v22] > v26[v22])))) {
                v42 = 0;
            }
        }
        for (let v31 = 0; v31 < v29; v31++) {
            v39 = v34[v31];
            v40 = v35[v31];
            if (((v39 <= v9) && (v40 <= v9) && (v1[v39] == v36[v31]))) {
                v13 = (((v33[v31] <= v1[v40]) && (v1[v40] <= v30[v31])) ? 1 : 0);
                if ((((v32[v31] == 0) && !(v13 != 0)) || ((v32[v31] == 1) && (v13 != 0)))) {
                    v42 = 0;
                }
            }
        }
        if (!(v42 != 0)) {
            continue;
        }
        if (((v9 + 1) < v21)) {
            v9 += 1;
            v1[v9] = (-1);
            continue;
        }
        for (let v22 = 0; v22 < v21; v22++) {
            v24[v22] = ((v28[v22] > 0) ? 1 : 0);
            v4[v22] = 0;
        }
        for (let v10 = 0; v10 < 36; v10++) {
            v11[v10] = 0;
        }
        for (let v31 = 0; v31 < v29; v31++) {
            v39 = v34[v31];
            v40 = v35[v31];
            if (((v1[v39] == v36[v31]) && (v32[v31] == 0))) {
                v11[((v40 * 6) + v39)] = 1;
            }
        }
        for (let v6 = 0; v6 < v21; v6++) {
            for (let v8 = 0; v8 < v21; v8++) {
                for (let v19 = 0; v19 < v21; v19++) {
                    if (((v24[v19] != 0) && (v11[((v8 * 6) + v19)] != 0))) {
                        v24[v8] = 1;
                    }
                }
            }
        }
        v38 = 0;
        for (let v22 = 0; v22 < v21; v22++) {
            if ((v1[v22] > 0)) {
                v38 += 1;
                if (!(v24[v22] != 0)) {
                    v42 = 0;
                }
            }
        }
        v16 = 0;
        for (let v3 = 0; v3 < v38; v3++) {
            v37 = (-1);
            for (let v5 = 0; v5 < v21; v5++) {
                if (((v1[v5] > 0) && !(v4[v5] != 0))) {
                    v2 = 1;
                    for (let v23 = 0; v23 < v21; v23++) {
                        if (((v11[((v23 * 6) + v5)] != 0) && !(v4[v23] != 0))) {
                            v2 = 0;
                        }
                    }
                    if (((v2 != 0) && (v37 < 0))) {
                        v37 = v5;
                    }
                }
            }
            if ((v37 < 0)) {
                v42 = 0;
            }
            else {
                v4[v37] = 1;
                v18[v16] = v37;
                v16 += 1;
            }
        }
        if ((v42 != 0)) {
            v12 = 1;
            v0.push(1);
            for (let v22 = 0; v22 < v21; v22++) {
                v0.push(v1[v22]);
            }
            v0.push(v16);
            for (let v17 = 0; v17 < v16; v17++) {
                v0.push(v18[v17]);
            }
            break;
        }
    }
    if (!(v12 != 0)) {
        v0.push(0);
    }
    return v0.join(' ');
}
