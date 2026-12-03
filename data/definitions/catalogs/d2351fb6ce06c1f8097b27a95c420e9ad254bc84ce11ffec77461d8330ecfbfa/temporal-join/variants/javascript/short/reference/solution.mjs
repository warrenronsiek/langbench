export function solve(line) {
    const v14 = [];
    const v22 = line.trim().split(/\s+/).map(Number);
    let v1 = 0;
    let v7 = 0;
    let v8 = 0;
    let v9 = 0;
    let v10 = 0;
    let v11 = 0;
    let v12 = 0;
    let v13 = 0;
    let v15 = 0;
    let v16 = 0;
    let v17 = 0;
    let v18 = 0;
    let v19 = 0;
    let v20 = 0;
    let v21 = 0;
    let v23 = 0;
    let v25 = 0;
    const v0 = Array(32).fill(0);
    const v4 = Array(32).fill(0);
    const v5 = Array(32).fill(0);
    const v6 = Array(32).fill(0);
    const v24 = Array(2).fill(0);
    v25 = v22[0];
    v10 = v22[1];
    v12 = v22[2];
    v24[0] = (-1000);
    v24[1] = (-1000);
    v16 = 0;
    v1 = 3;
    for (v13 = 0; v13 < v12; v13++) {
        v9 = v22[v1];
        v19 = v22[(v1 + 1)];
        v7 = v22[(v1 + 2)];
        v8 = v22[(v1 + 3)];
        v21 = v22[(v1 + 4)];
        v23 = v22[(v1 + 5)];
        v1 += 6;
        v20 = ((v19 * 16) + v7);
        if (v9 == 0) {
            v24[v19] = Math.max(v24[v19], v21);
            if ((v21 >= (v24[v19] - v10)) && (v0[v20] == 0)) {
                v0[v20] = 1;
                v4[v20] = v8;
                v5[v20] = v21;
                v6[v20] = v23;
            }
        }
        else {
            if (v9 == 1) {
                v0[v20] = 0;
            }
            else {
                v16 += 1;
                v15 = 0;
                for (v11 = 0; v11 < 16; v11++) {
                    if ((v0[v11] == 1) && ((v21 - v25) < v5[v11]) && (v5[v11] <= v21)) {
                        for (v17 = 0; v17 < 16; v17++) {
                            v18 = (16 + v17);
                            if ((v0[v18] == 1) && (v4[v11] == v4[v18])) {
                                if (((v21 - v25) < v5[v18]) && (v5[v18] <= v21)) {
                                    v15 += 1;
                                }
                            }
                        }
                    }
                }
                v14.push(String("Q"));
                v14.push(String(v15));
                for (v11 = 0; v11 < 16; v11++) {
                    if ((v0[v11] == 1) && ((v21 - v25) < v5[v11]) && (v5[v11] <= v21)) {
                        for (v17 = 0; v17 < 16; v17++) {
                            v18 = (16 + v17);
                            if ((v0[v18] == 1) && (v4[v11] == v4[v18])) {
                                if (((v21 - v25) < v5[v18]) && (v5[v18] <= v21)) {
                                    v14.push(String(v11));
                                    v14.push(String(v17));
                                    v14.push(String((v6[v11] + v6[v18])));
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    if (v16 == 0) {
        v14.push(String("EMPTY"));
    }
    return v14.join(" ");
}
