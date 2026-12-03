export function solve(line) {
    const v23 = [];
    const v42 = line.trim().split(/\s+/).map(Number);
    let v1 = 0;
    let v2 = 0;
    let v3 = 0;
    let v4 = 0;
    let v5 = 0;
    let v6 = 0;
    let v7 = 0;
    let v8 = 0;
    let v9 = 0;
    let v10 = 0;
    let v11 = 0;
    let v14 = 0;
    let v16 = 0;
    let v17 = 0;
    let v18 = 0;
    let v19 = 0;
    let v20 = 0;
    let v21 = 0;
    let v22 = 0;
    let v24 = 0;
    let v25 = 0;
    let v26 = 0;
    let v27 = 0;
    let v28 = 0;
    let v29 = 0;
    let v30 = 0;
    let v34 = 0;
    let v36 = 0;
    let v37 = 0;
    let v38 = 0;
    let v39 = 0;
    let v41 = 0;
    const v15 = Array(14).fill(0);
    const v0 = Array(14).fill(0);
    const v43 = Array(36).fill(0);
    const v32 = Array(216).fill(0);
    const v33 = Array(216).fill(0);
    const v31 = Array(216).fill(0);
    const v35 = Array(216).fill(0);
    const v44 = Array(3).fill(0);
    const v40 = Array(9).fill(0);
    v9 = v42[0];
    v25 = v42[1];
    v39 = v42[2];
    v30 = v42[3];
    v7 = v42[4];
    v2 = ((v25 * v9) * v9);
    v8 = 5;
    for (v38 = 0; v38 < v39; v38++) {
        v24 = v42[v8];
        v22 = v42[(v8 + 1)];
        v28 = v42[(v8 + 2)];
        v8 += 3;
        if (v24 >= 0) {
            v0[v38] = 1;
            v15[v38] = ((((v24 * v9) + v22) * v9) + v28);
        }
    }
    v17 = 0;
    for (v29 = 0; v29 < v30; v29++) {
        v19 = v42[v8];
        v18 = v42[(v8 + 1)];
        v20 = v42[(v8 + 2)];
        v4 = v42[(v8 + 3)];
        v8 += 4;
        for (v34 = 0; v34 < (v4 * 3); v34++) {
            v40[v34] = v42[(v8 + v34)];
        }
        v8 += (v4 * 3);
        for (v16 = 0; v16 < v9; v16++) {
            v44[0] = v16;
            for (v37 = 0; v37 < v9; v37++) {
                v44[1] = v37;
                for (v41 = 0; v41 < v9; v41++) {
                    v44[2] = v41;
                    v22 = v18;
                    v28 = v20;
                    if (v22 < 0) {
                        v22 = v44[((-v22) - 1)];
                    }
                    if (v28 < 0) {
                        v28 = v44[((-v28) - 1)];
                    }
                    v32[v17] = ((((v19 * v9) + v22) * v9) + v28);
                    v33[v17] = v4;
                    for (v34 = 0; v34 < v4; v34++) {
                        v24 = v40[(v34 * 3)];
                        v22 = v40[((v34 * 3) + 1)];
                        v28 = v40[((v34 * 3) + 2)];
                        if (v22 < 0) {
                            v22 = v44[((-v22) - 1)];
                        }
                        if (v28 < 0) {
                            v28 = v44[((-v28) - 1)];
                        }
                        v3 = ((((v24 * v9) + v22) * v9) + v28);
                        if (v34 == 0) {
                            v31[v17] = v3;
                        }
                        else {
                            v35[v17] = v3;
                        }
                    }
                    v10 = 0;
                    for (v11 = 0; v11 < v17; v11++) {
                        v14 = 1;
                        if (v32[v11] != v32[v17]) {
                            v14 = 0;
                        }
                        if (v33[v11] != v33[v17]) {
                            v14 = 0;
                        }
                        if ((v4 >= 1) && (v31[v11] != v31[v17])) {
                            v14 = 0;
                        }
                        if ((v4 == 2) && (v35[v11] != v35[v17])) {
                            v14 = 0;
                        }
                        if (v14 != 0) {
                            v10 = 1;
                        }
                    }
                    if (v10 == 0) {
                        v17 += 1;
                    }
                }
            }
        }
    }
    for (v6 = 0; v6 < v7; v6++) {
        v21 = v42[v8];
        v8 += 1;
        if (v21 == 0) {
            v38 = v42[v8];
            v24 = v42[(v8 + 1)];
            v22 = v42[(v8 + 2)];
            v28 = v42[(v8 + 3)];
            v8 += 4;
            v0[v38] = 1;
            v15[v38] = ((((v24 * v9) + v22) * v9) + v28);
            v23.push(String("W"));
            v23.push(String(v38));
        }
        else {
            if (v21 == 1) {
                v38 = v42[v8];
                v8 += 1;
                v0[v38] = 0;
                v23.push(String("D"));
                v23.push(String(v38));
            }
            else {
                for (v1 = 0; v1 < v2; v1++) {
                    v43[v1] = 0;
                }
                for (v38 = 0; v38 < v39; v38++) {
                    if (v0[v38] != 0) {
                        v43[v15[v38]] = 1;
                    }
                }
                v5 = 1;
                while (v5 != 0) {
                    v5 = 0;
                    for (v29 = 0; v29 < v17; v29++) {
                        v36 = 1;
                        if ((v33[v29] >= 1) && (v43[v31[v29]] == 0)) {
                            v36 = 0;
                        }
                        if ((v33[v29] == 2) && (v43[v35[v29]] == 0)) {
                            v36 = 0;
                        }
                        if ((v36 != 0) && (v43[v32[v29]] == 0)) {
                            v43[v32[v29]] = 1;
                            v5 = 1;
                        }
                    }
                }
                if (v21 == 3) {
                    v23.push(String("S"));
                    v27 = 0;
                    for (v1 = 0; v1 < v2; v1++) {
                        v27 += v43[v1];
                    }
                    v23.push(String(v27));
                    for (v1 = 0; v1 < v2; v1++) {
                        if (v43[v1] != 0) {
                            v23.push(String(v1));
                        }
                    }
                }
                else {
                    v24 = v42[v8];
                    v22 = v42[(v8 + 1)];
                    v28 = v42[(v8 + 2)];
                    v8 += 3;
                    v26 = ((((v24 * v9) + v22) * v9) + v28);
                    if (v21 == 2) {
                        v23.push(String("A"));
                        v23.push(String(v43[v26]));
                    }
                    else {
                        v23.push(String("U"));
                        v23.push(String(v21));
                    }
                }
            }
        }
    }
    for (v1 = 0; v1 < v2; v1++) {
        v43[v1] = 0;
    }
    for (v38 = 0; v38 < v39; v38++) {
        if (v0[v38] != 0) {
            v43[v15[v38]] = 1;
        }
    }
    v5 = 1;
    while (v5 != 0) {
        v5 = 0;
        for (v29 = 0; v29 < v17; v29++) {
            v36 = 1;
            if ((v33[v29] >= 1) && (v43[v31[v29]] == 0)) {
                v36 = 0;
            }
            if ((v33[v29] == 2) && (v43[v35[v29]] == 0)) {
                v36 = 0;
            }
            if ((v36 != 0) && (v43[v32[v29]] == 0)) {
                v43[v32[v29]] = 1;
                v5 = 1;
            }
        }
    }
    v23.push(String("F"));
    v27 = 0;
    for (v1 = 0; v1 < v2; v1++) {
        v27 += v43[v1];
    }
    v23.push(String(v27));
    for (v1 = 0; v1 < v2; v1++) {
        if (v43[v1] != 0) {
            v23.push(String(v1));
        }
    }
    return v23.join(" ");
}
