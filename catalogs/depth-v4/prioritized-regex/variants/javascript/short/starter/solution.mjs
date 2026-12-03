// Public legacy regex engine. One input line encodes independent match input.
// Legacy AST kinds are EMPTY0, LITERAL1, ANY2, CONCAT3, ALT4, GREEDY-REPEAT5,
// BEGIN9 and END10. Existing code compiles child-first AST nodes to relative
// bytecode and uses ordered backtracking. Search tries starts left to right;
// mode1 accepts only a full-string match. Existing match spans are observable.
// The new request adds capture kinds6/7/8 and repeat's lazy priority0; legacy
// unknown operators fail. No external regular-expression package is used.
export function solve(line) {
    const v62 = [];
    const v80 = line.trim().split(/\s+/).map(Number);
    let v0 = 0;
    let v3 = 0;
    let v4 = 0;
    let v5 = 0;
    let v7 = 0;
    let v14 = 0;
    let v15 = 0;
    let v16 = 0;
    let v17 = 0;
    let v18 = 0;
    let v19 = 0;
    let v23 = 0;
    let v24 = 0;
    let v25 = 0;
    let v34 = 0;
    let v38 = 0;
    let v45 = 0;
    let v46 = 0;
    let v47 = 0;
    let v48 = 0;
    let v49 = 0;
    let v50 = 0;
    let v51 = 0;
    let v52 = 0;
    let v53 = 0;
    let v56 = 0;
    let v60 = 0;
    let v61 = 0;
    let v63 = 0;
    let v65 = 0;
    let v70 = 0;
    let v71 = 0;
    let v72 = 0;
    let v73 = 0;
    let v74 = 0;
    let v77 = 0;
    let v78 = 0;
    let v81 = 0;
    const v79 = Array(16).fill(0);
    const v57 = Array(32).fill(0);
    const v58 = Array(32).fill(0);
    const v59 = Array(32).fill(0);
    const v55 = Array(32).fill(0);
    const v54 = Array(32).fill(0);
    const v9 = Array(16416).fill(0);
    const v11 = Array(16416).fill(0);
    const v12 = Array(16416).fill(0);
    const v10 = Array(32).fill(0);
    const v29 = Array(3).fill(0);
    const v30 = Array(3).fill(0);
    const v27 = Array(3).fill(0);
    const v26 = Array(18).fill(0);
    const v32 = Array(3).fill(0);
    const v69 = Array(768).fill(0);
    const v67 = Array(768).fill(0);
    const v66 = Array(4608).fill(0);
    const v1 = Array(6).fill(0);
    v52 = v80[0];
    v78 = v80[1];
    for (v77 = 0; v77 < v78; v77++) {
        v79[v77] = v80[(2 + v77)];
    }
    v53 = v80[(2 + v78)];
    for (v56 = 0; v56 < v53; v56++) {
        v45 = ((3 + v78) + (5 * v56));
        v57[v56] = v80[v45];
        v58[v56] = v80[(v45 + 1)];
        v59[v56] = v80[(v45 + 2)];
        v55[v56] = v80[(v45 + 3)];
        v54[v56] = v80[(v45 + 4)];
        v47 = v57[v56];
        v48 = v58[v56];
        v65 = v59[v56];
        v34 = v55[v56];
        v4 = (513 * v56);
        v81 = 0;
        v16 = (-1);
        v14 = 0;
        if (v47 == 3) {
            v14 = 2;
        }
        if (v47 == 4) {
            v9[v4] = 3;
            v11[v4] = 1;
            v12[v4] = (v10[v48] + 2);
            v81 = 1;
            v14 = 2;
        }
        if (v47 == 5) {
            v14 = v34;
        }
        for (v15 = 0; v15 < v14; v15++) {
            v16 = v48;
            if ((v47 == 3) || (v47 == 4)) {
                if (v15 == 1) {
                    v16 = v65;
                }
            }
            if (v47 == 5) {
                if (v15 >= v65) {
                    v9[(v4 + v81)] = 3;
                    v11[(v4 + v81)] = (v81 + 1);
                    v12[(v4 + v81)] = (((v10[v48] * v34) + v34) - v65);
                    v81 += 1;
                }
            }
            v73 = (513 * v16);
            v17 = v81;
            for (v46 = 0; v46 < v10[v16]; v46++) {
                v72 = (v73 + v46);
                v19 = (v4 + v81);
                v9[v19] = v9[v72];
                v11[v19] = v11[v72];
                v12[v19] = v12[v72];
                if ((v9[v72] == 3) || (v9[v72] == 4)) {
                    v11[v19] += v17;
                }
                if (v9[v72] == 3) {
                    v12[v19] += v17;
                }
                v81 += 1;
            }
            if (v47 == 4) {
                if (v15 == 0) {
                    v9[(v4 + v81)] = 4;
                    v11[(v4 + v81)] = ((v10[v48] + v10[v65]) + 2);
                    v81 += 1;
                }
            }
        }
        if ((v47 == 1) || (v47 == 2) || (v47 == 9) || (v47 == 10)) {
            v9[v4] = v47;
            v11[v4] = v48;
            v81 = 1;
        }
        if ((v47 == 6) || (v47 == 7) || (v47 == 8)) {
            v9[v4] = 12;
            v81 = 1;
        }
        v10[v56] = v81;
        v9[(v4 + v81)] = 0;
    }
    v24 = 0;
    v51 = (-1);
    v50 = (-1);
    for (v70 = 0; v70 < (v78 + 1); v70++) {
        if ((v52 == 1) && (v70 > 0)) {
            break;
        }
        v25 = 0;
        v29[0] = (v53 - 1);
        v30[0] = 0;
        v27[0] = v70;
        v32[0] = 0;
        for (v7 = 0; v7 < 6; v7++) {
            v26[v7] = (-1);
        }
        v61 = 0;
        while (v61 == 0) {
            v0 = v29[v25];
            v63 = v30[v25];
            v18 = v27[v25];
            v49 = ((513 * v0) + v63);
            v60 = v9[v49];
            v3 = v11[v49];
            v5 = v12[v49];
            v23 = 0;
            v74 = 0;
            if (v60 == 0) {
                if ((v25 == 0) && (v52 == 1) && (v18 != v78)) {
                    v23 = 1;
                }
                else {
                    v74 = 1;
                }
            }
            else {
                if (v60 == 1) {
                    if (v18 >= v78) {
                        v23 = 1;
                    }
                    else {
                        if (v79[v18] != v3) {
                            v23 = 1;
                        }
                        else {
                            v27[v25] += 1;
                            v30[v25] += 1;
                        }
                    }
                }
                else {
                    if (v60 == 2) {
                        if (v18 >= v78) {
                            v23 = 1;
                        }
                        else {
                            v27[v25] += 1;
                            v30[v25] += 1;
                        }
                    }
                    else {
                        if (v60 == 3) {
                            v71 = ((256 * v25) + v32[v25]);
                            v69[v71] = v5;
                            v67[v71] = v18;
                            for (v7 = 0; v7 < 6; v7++) {
                                v66[((v71 * 6) + v7)] = v26[((v25 * 6) + v7)];
                            }
                            v32[v25] += 1;
                            v30[v25] = v3;
                        }
                        else {
                            if (v60 == 4) {
                                v30[v25] = v3;
                            }
                            else {
                                if (v60 == 9) {
                                    if (v18 == 0) {
                                        v30[v25] += 1;
                                    }
                                    else {
                                        v23 = 1;
                                    }
                                }
                                else {
                                    if (v60 == 10) {
                                        if (v18 == v78) {
                                            v30[v25] += 1;
                                        }
                                        else {
                                            v23 = 1;
                                        }
                                    }
                                    else {
                                        v23 = 1;
                                    }
                                }
                            }
                        }
                    }
                }
            }
            if (v74 == 1) {
                v24 = 1;
                v51 = v70;
                v50 = v18;
                for (v7 = 0; v7 < 6; v7++) {
                    v1[v7] = v26[v7];
                }
                v61 = 1;
            }
            if (v23 == 1) {
                if (v32[v25] > 0) {
                    v32[v25] -= 1;
                    v71 = ((256 * v25) + v32[v25]);
                    v30[v25] = v69[v71];
                    v27[v25] = v67[v71];
                    for (v7 = 0; v7 < 6; v7++) {
                        v26[((v25 * 6) + v7)] = v66[((v71 * 6) + v7)];
                    }
                }
                else {
                    v61 = 2;
                }
            }
        }
        if (v24 == 1) {
            break;
        }
    }
    if (v24 == 0) {
        v62.push(String(0));
    }
    else {
        v62.push(String(1));
        v62.push(String(v51));
        v62.push(String(v50));
        for (v7 = 0; v7 < 6; v7++) {
            v62.push(String(v1[v7]));
        }
        for (v38 = 0; v38 < 3; v38++) {
            v62.push(String(0));
        }
    }
    return v62.join(" ");
}
