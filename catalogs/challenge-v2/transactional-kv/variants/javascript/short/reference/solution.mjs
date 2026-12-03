export function solve(line) {
    const v18 = [];
    const v28 = line.trim().split(/\s+/).map(Number);
    let v0 = 0;
    let v2 = 0;
    let v4 = 0;
    let v5 = 0;
    let v6 = 0;
    let v7 = 0;
    let v10 = 0;
    let v11 = 0;
    let v12 = 0;
    let v13 = 0;
    let v14 = 0;
    let v15 = 0;
    let v16 = 0;
    let v17 = 0;
    let v19 = 0;
    let v26 = 0;
    let v27 = 0;
    let v29 = 0;
    const v3 = Array(8).fill(0);
    const v30 = Array(8).fill(0);
    const v1 = Array(8).fill(0);
    const v31 = Array(32).fill(0);
    const v20 = Array(32).fill(0);
    const v32 = Array(32).fill(0);
    const v24 = Array(128).fill(0);
    const v23 = Array(128).fill(0);
    const v25 = Array(128).fill(0);
    const v22 = Array(16).fill(0);
    const v21 = Array(4).fill(0);
    v12 = v28[0];
    v15 = v28[1];
    for (v11 = 0; v11 < v12; v11++) {
        v3[v11] = v28[(2 + v11)];
    }
    v6 = 0;
    v5 = (2 + v12);
    for (v16 = 0; v16 < v15; v16++) {
        v13 = v28[v5];
        v0 = v28[(v5 + 1)];
        v29 = v28[(v5 + 2)];
        v5 += 3;
        v10 = (v6 - 1);
        if (v13 == 0) {
            v18.push(String("G"));
            if (v6 == 0) {
                v18.push(String(v3[v0]));
            }
            else {
                v20[((v10 * 8) + v0)] = 1;
                v18.push(String(v31[((v10 * 8) + v0)]));
            }
        }
        else {
            if (v13 == 1) {
                if (v6 == 0) {
                    v3[v0] = v29;
                    v30[v0] += 1;
                }
                else {
                    v31[((v10 * 8) + v0)] = v29;
                    v32[((v10 * 8) + v0)] = 1;
                }
                v18.push(String("W"));
            }
            else {
                if (v13 == 2) {
                    if (v6 == 4) {
                        v18.push(String("LIMIT"));
                    }
                    else {
                        for (v11 = 0; v11 < v12; v11++) {
                            v7 = ((v6 * 8) + v11);
                            if (v6 == 0) {
                                v31[v7] = v3[v11];
                                v1[v11] = v30[v11];
                            }
                            else {
                                v31[v7] = v31[((v10 * 8) + v11)];
                            }
                            v20[v7] = 0;
                            v32[v7] = 0;
                        }
                        for (v14 = 0; v14 < 4; v14++) {
                            v22[((v6 * 4) + v14)] = 0;
                        }
                        v21[v6] = 0;
                        v6 += 1;
                        v18.push(String("B"));
                    }
                }
                else {
                    if (v13 == 3) {
                        if (v6 == 0) {
                            v18.push(String("NONE"));
                        }
                        else {
                            if (v6 > 1) {
                                for (v11 = 0; v11 < v12; v11++) {
                                    v2 = ((v10 * 8) + v11);
                                    v19 = (((v10 - 1) * 8) + v11);
                                    v31[v19] = v31[v2];
                                    v20[v19] = Math.max(v20[v19], v20[v2]);
                                    v32[v19] = Math.max(v32[v19], v32[v2]);
                                }
                                v6 -= 1;
                                v18.push(String("C"));
                            }
                            else {
                                v4 = 0;
                                for (v11 = 0; v11 < v12; v11++) {
                                    if (((v20[v11] + v32[v11]) > 0) && (v30[v11] != v1[v11])) {
                                        v4 = 1;
                                    }
                                }
                                if (v4 == 1) {
                                    v18.push(String("CONFLICT"));
                                }
                                else {
                                    for (v11 = 0; v11 < v12; v11++) {
                                        if (v32[v11] == 1) {
                                            v3[v11] = v31[v11];
                                            v30[v11] += 1;
                                        }
                                    }
                                    v18.push(String("C"));
                                }
                                v6 = 0;
                            }
                        }
                    }
                    else {
                        if (v13 == 4) {
                            if (v6 == 0) {
                                v18.push(String("NONE"));
                            }
                            else {
                                v6 -= 1;
                                v18.push(String("R"));
                            }
                        }
                        else {
                            if (v13 == 5) {
                                if (v6 == 0) {
                                    v18.push(String("NONE"));
                                }
                                else {
                                    v26 = ((v10 * 4) + v0);
                                    v21[v10] += 1;
                                    v22[v26] = v21[v10];
                                    for (v11 = 0; v11 < v12; v11++) {
                                        v7 = ((v26 * 8) + v11);
                                        v27 = ((v10 * 8) + v11);
                                        v24[v7] = v31[v27];
                                        v23[v7] = v20[v27];
                                        v25[v7] = v32[v27];
                                    }
                                    v18.push(String("S"));
                                }
                            }
                            else {
                                if (v13 == 6) {
                                    if (v6 == 0) {
                                        v18.push(String("NONE"));
                                    }
                                    else {
                                        v26 = ((v10 * 4) + v0);
                                        if (v22[v26] == 0) {
                                            v18.push(String("MISS"));
                                        }
                                        else {
                                            v17 = v22[v26];
                                            for (v11 = 0; v11 < v12; v11++) {
                                                v7 = ((v10 * 8) + v11);
                                                v27 = ((v26 * 8) + v11);
                                                v31[v7] = v24[v27];
                                                v20[v7] = v23[v27];
                                                v32[v7] = v25[v27];
                                            }
                                            for (v14 = 0; v14 < 4; v14++) {
                                                if (v22[((v10 * 4) + v14)] > v17) {
                                                    v22[((v10 * 4) + v14)] = 0;
                                                }
                                            }
                                            v18.push(String("R"));
                                        }
                                    }
                                }
                                else {
                                    if (v13 == 7) {
                                        v3[v0] = v29;
                                        v30[v0] += 1;
                                        v18.push(String("W"));
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    v18.push(String("|"));
    for (v11 = 0; v11 < v12; v11++) {
        v18.push(String(v3[v11]));
    }
    return v18.join(" ");
}
