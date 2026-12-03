export function solve(line) {
    const v12 = [];
    const v18 = line.trim().split(/\s+/).map(Number);
    let v1 = 0;
    let v6 = 0;
    let v7 = 0;
    let v8 = 0;
    let v9 = 0;
    let v10 = 0;
    let v11 = 0;
    let v13 = 0;
    let v14 = 0;
    let v15 = 0;
    let v16 = 0;
    let v17 = 0;
    let v19 = 0;
    const v0 = Array(32).fill(0);
    const v4 = Array(32).fill(0);
    const v5 = Array(32).fill(0);
    v10 = v18[2];
    v14 = 0;
    v1 = 3;
    for (v11 = 0; v11 < v10; v11++) {
        v8 = v18[v1];
        v16 = v18[(v1 + 1)];
        v6 = v18[(v1 + 2)];
        v7 = v18[(v1 + 3)];
        v19 = v18[(v1 + 5)];
        v1 += 6;
        v17 = ((v16 * 16) + v6);
        if ((v8 == 0) && (v0[v17] == 0)) {
            v0[v17] = 1;
            v4[v17] = v7;
            v5[v17] = v19;
        }
        else {
            if (v8 == 2) {
                v14 += 1;
                v13 = 0;
                for (v9 = 0; v9 < 16; v9++) {
                    for (v15 = 0; v15 < 16; v15++) {
                        if ((v0[v9] == 1) && (v0[(16 + v15)] == 1) && (v4[v9] == v4[(16 + v15)])) {
                            v13 += 1;
                        }
                    }
                }
                v12.push(String("Q"));
                v12.push(String(v13));
                for (v9 = 0; v9 < 16; v9++) {
                    for (v15 = 0; v15 < 16; v15++) {
                        if ((v0[v9] == 1) && (v0[(16 + v15)] == 1) && (v4[v9] == v4[(16 + v15)])) {
                            v12.push(String(v9));
                            v12.push(String(v15));
                            v12.push(String((v5[v9] + v5[(16 + v15)])));
                        }
                    }
                }
            }
        }
    }
    if (v14 == 0) {
        v12.push(String("EMPTY"));
    }
    return v12.join(" ");
}
