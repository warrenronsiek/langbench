export function solve(line) {
    const v13 = [];
    const v18 = line.trim().split(/\s+/).map(Number);
    let v2 = 0;
    let v4 = 0;
    let v5 = 0;
    let v7 = 0;
    let v11 = 0;
    let v12 = 0;
    let v14 = 0;
    let v16 = 0;
    let v17 = 0;
    let v20 = 0;
    let v21 = 0;
    const v3 = Array(3).fill(0);
    const v15 = Array(8).fill(0);
    const v8 = Array(8).fill(0);
    const v0 = Array(8).fill(0);
    const v6 = Array(24).fill(0);
    const v19 = Array(3).fill(0);
    const v1 = Array(8).fill(0);
    v12 = v18[0];
    v21 = v18[1];
    v2 = v18[2];
    for (v20 = 0; v20 < v21; v20++) {
        v3[v20] = v18[(3 + v20)];
    }
    v7 = (3 + v21);
    for (v11 = 0; v11 < v12; v11++) {
        v15[v11] = v18[v7];
        v8[v11] = v18[(v7 + 1)];
        v0[v11] = v18[(v7 + 2)];
        v7 += 3;
        for (v20 = 0; v20 < v21; v20++) {
            v6[((v11 * 3) + v20)] = v18[v7];
            v7 += 1;
        }
    }
    v14 = 0;
    v5 = 0;
    for (v11 = 0; v11 < v12; v11++) {
        v16 = v21;
        v17 = 10000;
        for (v20 = 0; v20 < v21; v20++) {
            if (((v0[v11] & (1 << v20)) != 0) && ((v19[v20] + v8[v11]) <= v3[v20])) {
                v4 = v6[((v11 * 3) + v20)];
                if (((v5 + v4) <= v2) && (v4 < v17)) {
                    v16 = v20;
                    v17 = v4;
                }
            }
        }
        v1[v11] = v16;
        if (v16 < v21) {
            v19[v16] += v8[v11];
            v14 += v15[v11];
            v5 += v17;
        }
    }
    v13.push(String(v14));
    v13.push(String(v5));
    v13.push(String("|"));
    for (v11 = 0; v11 < v12; v11++) {
        if (v1[v11] == v21) {
            v13.push(String("-"));
        }
        else {
            v13.push(String(v1[v11]));
        }
    }
    return v13.join(" ");
}
