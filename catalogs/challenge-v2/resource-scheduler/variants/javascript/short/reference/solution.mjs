export function solve(line) {
    const v26 = [];
    const v34 = line.trim().split(/\s+/).map(Number);
    let v0 = 0;
    let v1 = 0;
    let v3 = 0;
    let v4 = 0;
    let v5 = 0;
    let v6 = 0;
    let v7 = 0;
    let v10 = 0;
    let v11 = 0;
    let v14 = 0;
    let v18 = 0;
    let v19 = 0;
    let v20 = 0;
    let v25 = 0;
    let v27 = 0;
    let v28 = 0;
    let v29 = 0;
    let v30 = 0;
    let v33 = 0;
    let v35 = 0;
    let v36 = 0;
    const v9 = Array(8).fill(0);
    const v17 = Array(8).fill(0);
    const v31 = Array(8).fill(0);
    const v15 = Array(8).fill(0);
    const v8 = Array(64).fill(0);
    const v32 = Array(8).fill(0);
    const v2 = Array(8).fill(0);
    const v16 = Array(8).fill(0);
    const v22 = Array(24).fill(0);
    const v24 = Array(24).fill(0);
    const v21 = Array(24).fill(0);
    const v23 = Array(24).fill(0);
    v19 = v34[0];
    v5 = v34[1];
    v6 = v34[2];
    v1 = v34[3];
    v11 = v34[4];
    v7 = 5;
    for (v18 = 0; v18 < v19; v18++) {
        v9[v18] = v34[v7];
        v17[v18] = v34[(v7 + 1)];
        v31[v18] = v34[(v7 + 2)];
        v15[v18] = v34[(v7 + 3)];
        v7 += 4;
    }
    for (v10 = 0; v10 < v11; v10++) {
        v3 = v34[v7];
        v0 = v34[(v7 + 1)];
        v8[((v3 * 8) + v0)] = 1;
        v7 += 2;
    }
    v30 = v19;
    v33 = 0;
    v35 = 0;
    v36 = 0;
    v20 = 0;
    while (v30 > 0) {
        for (v18 = 0; v18 < v19; v18++) {
            if ((v32[v18] == 1) && (v16[v18] == v33)) {
                v35 -= v17[v18];
                v36 -= v31[v18];
                if (v2[v18] <= v15[v18]) {
                    if (v2[v18] < v1) {
                        v32[v18] = 0;
                    }
                    else {
                        v32[v18] = 3;
                        v30 -= 1;
                    }
                }
                else {
                    v32[v18] = 2;
                    v30 -= 1;
                }
            }
        }
        for (v28 = 0; v28 < v19; v28++) {
            for (v18 = 0; v18 < v19; v18++) {
                if (v32[v18] == 0) {
                    v4 = 0;
                    for (v27 = 0; v27 < v19; v27++) {
                        if (v8[((v27 * 8) + v18)] == 1) {
                            if ((v32[v27] == 3) || (v32[v27] == 4)) {
                                v4 = 1;
                            }
                        }
                    }
                    if (v4 == 1) {
                        v32[v18] = 4;
                        v30 -= 1;
                    }
                }
            }
        }
        for (v18 = 0; v18 < v19; v18++) {
            if (v32[v18] == 0) {
                v29 = 1;
                for (v27 = 0; v27 < v19; v27++) {
                    if ((v8[((v27 * 8) + v18)] == 1) && (v32[v27] != 2)) {
                        v29 = 0;
                    }
                }
                if ((v29 == 1) && ((v35 + v17[v18]) <= v5) && ((v36 + v31[v18]) <= v6)) {
                    v32[v18] = 1;
                    v2[v18] += 1;
                    v16[v18] = (v33 + v9[v18]);
                    v35 += v17[v18];
                    v36 += v31[v18];
                    v22[v20] = v18;
                    v24[v20] = v33;
                    v21[v20] = v16[v18];
                    if (v2[v18] <= v15[v18]) {
                        v23[v20] = 0;
                    }
                    else {
                        v23[v20] = 1;
                    }
                    v20 += 1;
                }
            }
        }
        if (v30 == 0) {
            break;
        }
        v25 = 10000;
        for (v18 = 0; v18 < v19; v18++) {
            if (v32[v18] == 1) {
                v25 = Math.min(v25, v16[v18]);
            }
        }
        v33 = v25;
    }
    v26.push(String("L"));
    v26.push(String(v20));
    for (v14 = 0; v14 < v20; v14++) {
        v26.push(String(v22[v14]));
        v26.push(String(v24[v14]));
        v26.push(String(v21[v14]));
        if (v23[v14] == 1) {
            v26.push(String("S"));
        }
        else {
            v26.push(String("F"));
        }
    }
    v26.push(String("|"));
    v26.push(String(v33));
    v26.push(String("|"));
    for (v18 = 0; v18 < v19; v18++) {
        if (v32[v18] == 2) {
            v26.push(String("S"));
        }
        else {
            if (v32[v18] == 3) {
                v26.push(String("F"));
            }
            else {
                v26.push(String("B"));
            }
        }
        v26.push(String(v2[v18]));
    }
    return v26.join(" ");
}
