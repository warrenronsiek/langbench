export function solve(line) {
    const v20 = line.trim().split(/\s+/).map(Number);
    const v2 = [];
    let v0 = 0;
    let v3 = 0;
    let v4 = 0;
    let v5 = 0;
    let v7 = 0;
    let v9 = 0;
    let v10 = 0;
    let v11 = 0;
    let v13 = 0;
    let v14 = 0;
    let v16 = 0;
    let v17 = 0;
    let v18 = 0;
    let v19 = 0;
    let v23 = 0;
    const v1 = new Array(72).fill(0);
    const v21 = new Array(72).fill(0);
    const v22 = new Array(6).fill(0);
    v2.push(0);
    v18 = v20[0];
    v11 = v20[1];
    v4 = 2;
    v1.fill(0);
    v21.fill(0);
    v22.fill(0);
    v13 = 0;
    for (let v12 = 0; v12 < v11; v12++) {
        v9 = v20[v4];
        v17 = v20[(v4 + 1)];
        v4 += 2;
        if ((v9 == 0)) {
            v0 = v20[v4];
            v3 = v20[(v4 + 1)];
            v7 = v20[(v4 + 2)];
            v4 += 3;
            v5 = (((v0 * 8) + v3) - 1);
            v1[((v17 * 24) + v5)] = (v7 + 1);
        }
        if ((v9 == 1)) {
            v14 = v20[v4];
            v4 += 1;
            for (let v15 = 0; v15 < v14; v15++) {
                v5 = (((v20[v4] * 8) + v20[(v4 + 1)]) - 1);
                v4 += 2;
                v21[((v17 * 24) + v5)] = 1;
            }
        }
        if ((v9 == 2)) {
            v7 = v20[v4];
            v4 += 1;
            for (let v6 = 0; v6 < 24; v6++) {
                if ((v1[((v17 * 24) + v6)] == (v7 + 1))) {
                    v21[((v17 * 24) + v6)] = 1;
                }
            }
        }
        if ((v9 == 3)) {
            v19 = v20[v4];
            v4 += 1;
            for (let v6 = 0; v6 < 24; v6++) {
                if ((v1[((v19 * 24) + v6)] != 0)) {
                    v1[((v17 * 24) + v6)] = v1[((v19 * 24) + v6)];
                }
                if ((v21[((v19 * 24) + v6)] != 0)) {
                    v21[((v17 * 24) + v6)] = 1;
                }
            }
        }
        if ((v9 == 4)) {
            v13 += 1;
            v2.push(v17);
            v10 = 0;
            v16 = 0;
            for (let v6 = 0; v6 < 24; v6++) {
                if ((v1[((v17 * 24) + v6)] != 0)) {
                    v10 += 1;
                }
                if ((v21[((v17 * 24) + v6)] != 0)) {
                    v16 += 1;
                }
            }
            v2.push(v10);
            for (let v6 = 0; v6 < 24; v6++) {
                if ((v1[((v17 * 24) + v6)] != 0)) {
                    v2.push(Math.floor((v6 / 8)));
                    v2.push(((v6 % 8) + 1));
                    v2.push((v1[((v17 * 24) + v6)] - 1));
                }
            }
            v2.push(v16);
            for (let v6 = 0; v6 < 24; v6++) {
                if ((v21[((v17 * 24) + v6)] != 0)) {
                    v2.push(Math.floor((v6 / 8)));
                    v2.push(((v6 % 8) + 1));
                }
            }
            v23 = 0;
            for (let v8 = 0; v8 < 6; v8++) {
                v22[v8] = 0;
                for (let v6 = 0; v6 < 24; v6++) {
                    if (((v1[((v17 * 24) + v6)] == (v8 + 1)) && !(v21[((v17 * 24) + v6)] != 0))) {
                        v22[v8] = 1;
                    }
                }
                v23 += v22[v8];
            }
            v2.push(v23);
            for (let v8 = 0; v8 < 6; v8++) {
                if ((v22[v8] != 0)) {
                    v2.push(v8);
                }
            }
        }
    }
    v2[0] = v13;
    v2.push(v18);
    for (let v17 = 0; v17 < v18; v17++) {
        v2.push(v17);
        v10 = 0;
        v16 = 0;
        for (let v6 = 0; v6 < 24; v6++) {
            if ((v1[((v17 * 24) + v6)] != 0)) {
                v10 += 1;
            }
            if ((v21[((v17 * 24) + v6)] != 0)) {
                v16 += 1;
            }
        }
        v2.push(v10);
        for (let v6 = 0; v6 < 24; v6++) {
            if ((v1[((v17 * 24) + v6)] != 0)) {
                v2.push(Math.floor((v6 / 8)));
                v2.push(((v6 % 8) + 1));
                v2.push((v1[((v17 * 24) + v6)] - 1));
            }
        }
        v2.push(v16);
        for (let v6 = 0; v6 < 24; v6++) {
            if ((v21[((v17 * 24) + v6)] != 0)) {
                v2.push(Math.floor((v6 / 8)));
                v2.push(((v6 % 8) + 1));
            }
        }
        v23 = 0;
        for (let v8 = 0; v8 < 6; v8++) {
            v22[v8] = 0;
            for (let v6 = 0; v6 < 24; v6++) {
                if (((v1[((v17 * 24) + v6)] == (v8 + 1)) && !(v21[((v17 * 24) + v6)] != 0))) {
                    v22[v8] = 1;
                }
            }
            v23 += v22[v8];
        }
        v2.push(v23);
        for (let v8 = 0; v8 < 6; v8++) {
            if ((v22[v8] != 0)) {
                v2.push(v8);
            }
        }
    }
    return v2.join(' ');
}
