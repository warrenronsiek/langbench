export function solve(line) {
    const v17 = [];
    const v22 = line.trim().split(/\s+/).map(Number);
    let v3 = 0;
    let v4 = 0;
    let v5 = 0;
    let v6 = 0;
    let v8 = 0;
    let v9 = 0;
    let v11 = 0;
    let v15 = 0;
    let v16 = 0;
    let v18 = 0;
    let v19 = 0;
    let v20 = 0;
    let v24 = 0;
    let v25 = 0;
    let v26 = 0;
    const v7 = Array(3).fill(0);
    const v21 = Array(8).fill(0);
    const v12 = Array(8).fill(0);
    const v0 = Array(8).fill(0);
    const v10 = Array(24).fill(0);
    const v23 = Array(3).fill(0);
    const v1 = Array(8).fill(0);
    const v2 = Array(8).fill(0);
    v16 = v22[0];
    v26 = v22[1];
    v5 = v22[2];
    for (v25 = 0; v25 < v26; v25++) {
        v7[v25] = v22[(3 + v25)];
    }
    v11 = (3 + v26);
    for (v15 = 0; v15 < v16; v15++) {
        v21[v15] = v22[v11];
        v12[v15] = v22[(v11 + 1)];
        v0[v15] = v22[(v11 + 2)];
        v11 += 3;
        for (v25 = 0; v25 < v26; v25++) {
            v10[((v15 * 3) + v25)] = v22[v11];
            v11 += 1;
        }
    }
    v6 = 1;
    for (v15 = 0; v15 < v16; v15++) {
        v6 *= (v26 + 1);
    }
    v4 = (-1);
    v3 = 0;
    for (v8 = 0; v8 < v6; v8++) {
        v18 = v8;
        for (v19 = 0; v19 < v16; v19++) {
            v15 = ((v16 - v19) - 1);
            v1[v15] = (v18 % (v26 + 1));
            v18 = Math.trunc(v18 / (v26 + 1));
        }
        for (v25 = 0; v25 < v26; v25++) {
            v23[v25] = 0;
        }
        v24 = 1;
        v20 = 0;
        v9 = 0;
        for (v15 = 0; v15 < v16; v15++) {
            v25 = v1[v15];
            if (v25 < v26) {
                if ((v0[v15] & (1 << v25)) == 0) {
                    v24 = 0;
                }
                v23[v25] += v12[v15];
                if (v23[v25] > v7[v25]) {
                    v24 = 0;
                }
                v20 += v21[v15];
                v9 += v10[((v15 * 3) + v25)];
            }
        }
        if (v9 > v5) {
            v24 = 0;
        }
        if (v24 == 1) {
            if ((v20 > v4) || ((v20 == v4) && (v9 < v3))) {
                v4 = v20;
                v3 = v9;
                for (v15 = 0; v15 < v16; v15++) {
                    v2[v15] = v1[v15];
                }
            }
        }
    }
    v17.push(String(v4));
    v17.push(String(v3));
    v17.push(String("|"));
    for (v15 = 0; v15 < v16; v15++) {
        if (v2[v15] == v26) {
            v17.push(String("-"));
        }
        else {
            v17.push(String(v2[v15]));
        }
    }
    return v17.join(" ");
}
