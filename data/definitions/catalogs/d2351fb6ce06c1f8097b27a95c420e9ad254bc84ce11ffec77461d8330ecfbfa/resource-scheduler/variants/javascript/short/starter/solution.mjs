export function solve(line) {
    const v15 = [];
    const v23 = line.trim().split(/\s+/).map(Number);
    let v0 = 0;
    let v3 = 0;
    let v4 = 0;
    let v7 = 0;
    let v9 = 0;
    let v10 = 0;
    let v11 = 0;
    let v16 = 0;
    let v17 = 0;
    let v18 = 0;
    let v19 = 0;
    let v21 = 0;
    let v22 = 0;
    const v2 = Array(8).fill(0);
    const v8 = Array(8).fill(0);
    const v1 = Array(64).fill(0);
    const v20 = Array(8).fill(0);
    const v13 = Array(8).fill(0);
    const v14 = Array(8).fill(0);
    const v12 = Array(8).fill(0);
    v10 = v23[0];
    v4 = v23[4];
    v0 = 5;
    for (v9 = 0; v9 < v10; v9++) {
        v2[v9] = v23[v0];
        v8[v9] = v23[(v0 + 3)];
        v0 += 4;
    }
    for (v3 = 0; v3 < v4; v3++) {
        v1[((v23[v0] * 8) + v23[(v0 + 1)])] = 1;
        v0 += 2;
    }
    v22 = 0;
    v11 = 0;
    for (v21 = 0; v21 < v10; v21++) {
        for (v17 = 0; v17 < v10; v17++) {
            for (v9 = 0; v9 < v10; v9++) {
                if (v20[v9] == 0) {
                    for (v16 = 0; v16 < v10; v16++) {
                        if ((v1[((v16 * 8) + v9)] == 1) && (v20[v16] >= 3)) {
                            v20[v9] = 4;
                        }
                    }
                }
            }
        }
        v19 = (-1);
        for (v9 = 0; v9 < v10; v9++) {
            if (v20[v9] == 0) {
                v18 = 1;
                for (v16 = 0; v16 < v10; v16++) {
                    if ((v1[((v16 * 8) + v9)] == 1) && (v20[v16] != 2)) {
                        v18 = 0;
                    }
                }
                if ((v18 == 1) && (v19 == (-1))) {
                    v19 = v9;
                }
            }
        }
        if (v19 == (-1)) {
            break;
        }
        v13[v11] = v19;
        v14[v11] = v22;
        v22 += v2[v19];
        v12[v11] = v22;
        v11 += 1;
        if (v8[v19] > 0) {
            v20[v19] = 3;
        }
        else {
            v20[v19] = 2;
        }
    }
    v15.push(String("L"));
    v15.push(String(v11));
    for (v7 = 0; v7 < v11; v7++) {
        v9 = v13[v7];
        v15.push(String(v9));
        v15.push(String(v14[v7]));
        v15.push(String(v12[v7]));
        if (v20[v9] == 2) {
            v15.push(String("S"));
        }
        else {
            v15.push(String("F"));
        }
    }
    v15.push(String("|"));
    v15.push(String(v22));
    v15.push(String("|"));
    for (v9 = 0; v9 < v10; v9++) {
        if (v20[v9] == 2) {
            v15.push(String("S"));
            v15.push(String(1));
        }
        else {
            if (v20[v9] == 3) {
                v15.push(String("F"));
                v15.push(String(1));
            }
            else {
                v15.push(String("B"));
                v15.push(String(0));
            }
        }
    }
    return v15.join(" ");
}
