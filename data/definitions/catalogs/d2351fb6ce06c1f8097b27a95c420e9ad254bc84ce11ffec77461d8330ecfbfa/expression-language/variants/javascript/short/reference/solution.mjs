export function solve(line) {
    const v22 = [];
    const symbols = {"+": 1, "-": 2, "*": 3, "/": 4, "%": 5, "<": 6, "<=": 7, ">": 8, ">=": 9, "==": 10, "!=": 11, "&&": 12, "||": 13, "!": 14, "(": 15, ")": 16, "x": 1001, "y": 1002, "z": 1003};
    const v32 = line.trim().split(/\s+/).map((part, index) => index < 3 ? Number(part) : /^\d+$/.test(part) ? 10000 + Number(part) : (symbols[part] ?? 999));
    let v3 = 0;
    let v6 = 0;
    let v7 = 0;
    let v8 = 0;
    let v9 = 0;
    let v10 = 0;
    let v11 = 0;
    let v12 = 0;
    let v17 = 0;
    let v19 = 0;
    let v20 = 0;
    let v23 = 0;
    let v24 = 0;
    let v25 = 0;
    let v27 = 0;
    let v28 = 0;
    let v29 = 0;
    let v30 = 0;
    let v31 = 0;
    const v26 = Array(40).fill(0);
    const v21 = Array(512).fill(0);
    const v18 = Array(512).fill(0);
    const v13 = Array(512).fill(0);
    const v14 = Array(512).fill(0);
    const v15 = Array(512).fill(0);
    const v16 = Array(512).fill(0);
    const v4 = Array(512).fill(0);
    const v5 = Array(512).fill(0);
    const v2 = Array(512).fill(0);
    v26[13] = 1;
    v26[12] = 2;
    v26[10] = 3;
    v26[11] = 3;
    for (v19 = 6; v19 < 10; v19++) {
        v26[v19] = 4;
    }
    v26[1] = 5;
    v26[2] = 5;
    for (v19 = 3; v19 < 6; v19++) {
        v26[v19] = 6;
    }
    v26[21] = 7;
    v26[22] = 7;
    v26[34] = 7;
    v20 = 0;
    v17 = 0;
    v12 = 0;
    v6 = 1;
    v23 = 0;
    for (v31 = 3; v31 < (v32.length + 1); v31++) {
        v30 = 0;
        if (v31 < v32.length) {
            v30 = v32[v31];
        }
        if ((v30 >= 10000) || ((v30 >= 1001) && (v30 <= 1003))) {
            if (v6 == 0) {
                v23 = 1;
                break;
            }
            v13[v12] = 0;
            if (v30 >= 10000) {
                v16[v12] = (v30 - 10000);
            }
            else {
                v16[v12] = v32[(v30 - 1001)];
            }
            v18[v17] = v12;
            v17 += 1;
            v12 += 1;
            v6 = 0;
            continue;
        }
        if (v30 == 15) {
            if (v6 == 0) {
                v23 = 1;
                break;
            }
            v21[v20] = 15;
            v20 += 1;
            continue;
        }
        if ((v30 >= 1) && (v30 <= 14) && (v6 == 1)) {
            if ((v30 == 1) || (v30 == 2) || (v30 == 14)) {
                v21[v20] = (v30 + 20);
                v20 += 1;
                continue;
            }
            v23 = 1;
            break;
        }
        v9 = 0;
        if (v30 == 0) {
            v9 = 3;
        }
        else {
            if (v30 == 16) {
                v9 = 2;
            }
            else {
                if ((v30 >= 1) && (v30 <= 13)) {
                    v9 = 1;
                }
                else {
                    v23 = 1;
                    break;
                }
            }
        }
        if (v6 == 1) {
            v23 = 1;
            break;
        }
        v8 = 0;
        while (v20 > 0) {
            v19 = v21[(v20 - 1)];
            if (v19 == 15) {
                if (v9 == 2) {
                    v20 -= 1;
                    v8 = 1;
                }
                else {
                    if (v9 == 3) {
                        v23 = 1;
                    }
                }
                break;
            }
            if ((v9 == 1) && (v26[v19] < v26[v30])) {
                break;
            }
            v20 -= 1;
            v10 = 2;
            if (v19 >= 20) {
                v10 = 1;
            }
            if (v17 < v10) {
                v23 = 1;
                break;
            }
            v13[v12] = v19;
            if (v10 == 1) {
                v17 -= 1;
                v14[v12] = v18[v17];
            }
            else {
                v17 -= 1;
                v15[v12] = v18[v17];
                v17 -= 1;
                v14[v12] = v18[v17];
            }
            v18[v17] = v12;
            v17 += 1;
            v12 += 1;
        }
        if (v23 == 1) {
            break;
        }
        if ((v9 == 2) && (v8 == 0)) {
            v23 = 1;
            break;
        }
        if (v9 == 1) {
            v21[v20] = v30;
            v20 += 1;
            v6 = 1;
        }
        else {
            if (v9 == 2) {
                v6 = 0;
            }
        }
    }
    if ((v23 == 1) || (v17 != 1) || (v20 != 0)) {
        v22.push(String("PARSE"));
        return v22.join(" ");
    }
    v4[0] = v18[0];
    v3 = 1;
    v29 = 0;
    while ((v3 > 0) && (v29 == 0)) {
        v25 = (v3 - 1);
        v11 = v4[v25];
        v19 = v13[v11];
        v24 = v5[v25];
        if (v19 == 0) {
            v2[v11] = v16[v11];
            v3 -= 1;
            continue;
        }
        if (v24 == 0) {
            v5[v25] = 1;
            v4[v3] = v14[v11];
            v5[v3] = 0;
            v3 += 1;
            continue;
        }
        v7 = v2[v14[v11]];
        if (v19 >= 20) {
            if (v19 == 21) {
                v2[v11] = v7;
            }
            else {
                if (v19 == 22) {
                    v2[v11] = (-v7);
                }
                else {
                    if (v7 == 0) {
                        v2[v11] = 1;
                    }
                    else {
                        v2[v11] = 0;
                    }
                }
            }
            v3 -= 1;
            continue;
        }
        if (v24 == 1) {
            if ((v19 == 12) && (v7 == 0)) {
                v2[v11] = 0;
                v3 -= 1;
                continue;
            }
            if ((v19 == 13) && (v7 != 0)) {
                v2[v11] = 1;
                v3 -= 1;
                continue;
            }
            v5[v25] = 2;
            v4[v3] = v15[v11];
            v5[v3] = 0;
            v3 += 1;
            continue;
        }
        v28 = v2[v15[v11]];
        v27 = 0;
        if (v19 == 1) {
            v27 = (v7 + v28);
        }
        else {
            if (v19 == 2) {
                v27 = (v7 - v28);
            }
            else {
                if (v19 == 3) {
                    v27 = (v7 * v28);
                }
                else {
                    if ((v19 == 4) || (v19 == 5)) {
                        if (v28 == 0) {
                            v29 = 1;
                        }
                        else {
                            if (v19 == 4) {
                                v27 = Math.trunc(v7 / v28);
                            }
                            else {
                                v27 = (v7 - (Math.trunc(v7 / v28) * v28));
                            }
                        }
                    }
                    else {
                        if (v19 == 6) {
                            if (v7 < v28) {
                                v27 = 1;
                            }
                        }
                        else {
                            if (v19 == 7) {
                                if (v7 <= v28) {
                                    v27 = 1;
                                }
                            }
                            else {
                                if (v19 == 8) {
                                    if (v7 > v28) {
                                        v27 = 1;
                                    }
                                }
                                else {
                                    if (v19 == 9) {
                                        if (v7 >= v28) {
                                            v27 = 1;
                                        }
                                    }
                                    else {
                                        if (v19 == 10) {
                                            if (v7 == v28) {
                                                v27 = 1;
                                            }
                                        }
                                        else {
                                            if (v19 == 11) {
                                                if (v7 != v28) {
                                                    v27 = 1;
                                                }
                                            }
                                            else {
                                                if ((v19 == 12) || (v19 == 13)) {
                                                    if (v28 != 0) {
                                                        v27 = 1;
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        v2[v11] = v27;
        v3 -= 1;
    }
    if (v29 == 1) {
        v22.push(String("DIV0"));
    }
    else {
        v22.push(String(v2[v18[0]]));
    }
    return v22.join(" ");
}
