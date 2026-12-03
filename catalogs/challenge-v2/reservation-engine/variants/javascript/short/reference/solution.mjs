export function solve(line) {
    const v25 = line.trim().split(/\s+/).map(Number);
    const v0 = [];
    let v1 = 0;
    let v4 = 0;
    let v5 = 0;
    let v7 = 0;
    let v8 = 0;
    let v9 = 0;
    let v10 = 0;
    let v11 = 0;
    let v12 = 0;
    let v15 = 0;
    let v17 = 0;
    let v21 = 0;
    const v23 = new Array(3).fill(0);
    const v22 = new Array(8).fill(0);
    const v14 = new Array(8).fill(0);
    const v24 = new Array(8).fill(0);
    const v6 = new Array(8).fill(0);
    const v16 = new Array(24).fill(0);
    const v20 = new Array(128).fill(0);
    const v26 = new Array(8).fill(0);
    v1 = v25[0];
    v17 = v25[1];
    v12 = v25[2];
    v5 = 3;
    v23.fill(0);
    v22.fill(0);
    v14.fill(0);
    v24.fill(0);
    v6.fill(0);
    v16.fill(0);
    v20.fill(0);
    v26.fill(0);
    for (let v2 = 0; v2 < v1; v2++) {
        v23[v2] = v25[v5];
        v5 += 1;
    }
    v0.push((v12 + 1));
    for (let v13 = (-1); v13 < v12; v13++) {
        if ((v13 >= 0)) {
            v10 = v25[v5];
            v11 = v25[(v5 + 1)];
            v4 = v25[(v5 + 2)];
            v9 = v25[(v5 + 3)];
            v15 = v25[(v5 + 4)];
            v7 = v25[(v5 + 5)];
            v5 += 6;
            for (let v18 = 0; v18 < v17; v18++) {
                if ((((v22[v18] == 1) || (v22[v18] == 2)) && (v6[v18] <= v11))) {
                    if ((v22[v18] == 2)) {
                        for (let v2 = 0; v2 < v1; v2++) {
                            v23[v2] += v16[((v18 * 3) + v2)];
                        }
                    }
                    v22[v18] = 3;
                }
            }
            if (!(v20[v4] != 0)) {
                v20[v4] = 1;
                if ((v10 == 0)) {
                    for (let v2 = 0; v2 < v1; v2++) {
                        v23[v2] += v25[(v5 + v2)];
                    }
                }
                if (((v10 == 1) && (v22[v9] == 0))) {
                    v22[v9] = 1;
                    v14[v9] = v15;
                    v24[v9] = v13;
                    v6[v9] = v7;
                    for (let v2 = 0; v2 < v1; v2++) {
                        v16[((v9 * 3) + v2)] = v25[(v5 + v2)];
                    }
                }
                if (((v10 == 2) && ((v22[v9] == 1) || (v22[v9] == 2)))) {
                    if ((v22[v9] == 2)) {
                        for (let v2 = 0; v2 < v1; v2++) {
                            v23[v2] += v16[((v9 * 3) + v2)];
                        }
                    }
                    v22[v9] = 4;
                }
                if (((v10 == 3) && (v22[v9] == 2))) {
                    v22[v9] = 5;
                }
            }
            v5 += v1;
            for (let v18 = 0; v18 < v17; v18++) {
                v26[v18] = 0;
            }
            for (let v19 = 0; v19 < v17; v19++) {
                v21 = (-1);
                for (let v3 = 0; v3 < v17; v3++) {
                    if (((v22[v3] == 1) && !(v26[v3] != 0))) {
                        if (((v21 < 0) || (v14[v3] < v14[v21]) || ((v14[v3] == v14[v21]) && (v24[v3] < v24[v21])))) {
                            v21 = v3;
                        }
                    }
                }
                if ((v21 >= 0)) {
                    v26[v21] = 1;
                    v8 = 1;
                    for (let v2 = 0; v2 < v1; v2++) {
                        if ((v16[((v21 * 3) + v2)] > v23[v2])) {
                            v8 = 0;
                        }
                    }
                    if ((v8 != 0)) {
                        for (let v2 = 0; v2 < v1; v2++) {
                            v23[v2] -= v16[((v21 * 3) + v2)];
                        }
                        v22[v21] = 2;
                    }
                }
            }
        }
        for (let v2 = 0; v2 < v1; v2++) {
            v0.push(v23[v2]);
        }
        for (let v18 = 0; v18 < v17; v18++) {
            v0.push(v22[v18]);
        }
    }
    return v0.join(' ');
}
