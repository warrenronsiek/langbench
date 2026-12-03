// Workspace index, legacy command protocol (one independent batch per line).
// First token: command count. Remaining records:
// 0 UPSERT path content; 1 REMOVE path; 2 LINK owner dependency; 3 UNLINK owner dependency;
// 4 ALIAS alias_id prefix; 5 LOOKUP path; 6 DIRTY; 7 BUILD path; 8 STATE; 9 RENAME from to.
// The implementation below is the definition of existing behavior and receipts.
// Paths are ASCII tokens. Directories are implicit; file IDs never recycle.
export function solve(line) {
    const v69 = [];
    const parts = line.trim().split(/\s+/);
    const v91 = parts.map(part => /^-?\d+$/.test(part) ? Number(part) : 0);
    const v90 = [], v89 = [], v19 = [];
    for (const part of parts) {
        v90.push(v19.length); v89.push(part.length);
        for (let byte = 0; byte < part.length; byte++) v19.push(part.charCodeAt(byte));
    }
    let v1 = 0;
    let v4 = 0;
    let v5 = 0;
    let v12 = 0;
    let v18 = 0;
    let v20 = 0;
    let v21 = 0;
    let v22 = 0;
    let v23 = 0;
    let v25 = 0;
    let v26 = 0;
    let v27 = 0;
    let v30 = 0;
    let v31 = 0;
    let v32 = 0;
    let v33 = 0;
    let v34 = 0;
    let v35 = 0;
    let v41 = 0;
    let v42 = 0;
    let v44 = 0;
    let v45 = 0;
    let v46 = 0;
    let v47 = 0;
    let v48 = 0;
    let v49 = 0;
    let v50 = 0;
    let v51 = 0;
    let v52 = 0;
    let v53 = 0;
    let v54 = 0;
    let v56 = 0;
    let v57 = 0;
    let v59 = 0;
    let v62 = 0;
    let v63 = 0;
    let v64 = 0;
    let v66 = 0;
    let v68 = 0;
    let v71 = 0;
    let v74 = 0;
    let v75 = 0;
    let v76 = 0;
    let v77 = 0;
    let v79 = 0;
    let v81 = 0;
    let v82 = 0;
    let v83 = 0;
    let v84 = 0;
    let v85 = 0;
    let v87 = 0;
    let v88 = 0;
    let v92 = 0;
    let v93 = 0;
    let v94 = 0;
    const v0 = Array(12).fill(0);
    const v73 = Array(960).fill(0);
    const v72 = Array(12).fill(0);
    const v29 = Array(12).fill(0);
    const v70 = Array(12).fill(0);
    const v36 = Array(12).fill(0);
    const v6 = Array(12).fill(0);
    const v11 = Array(12).fill(0);
    const v37 = Array(144).fill(0);
    const v3 = Array(320).fill(0);
    const v2 = Array(4).fill(0);
    const v10 = Array(320).fill(0);
    const v9 = Array(4).fill(0);
    const v8 = Array(4).fill(0);
    const v7 = Array(4).fill(0);
    const v17 = Array(12).fill(0);
    const v65 = Array(2).fill(0);
    const v60 = Array(160).fill(0);
    const v61 = Array(2).fill(0);
    const v80 = Array(2).fill(0);
    const v43 = Array(192).fill(0);
    const v58 = Array(192).fill(0);
    const v28 = Array(96).fill(0);
    const v78 = Array(12).fill(0);
    const v24 = Array(12).fill(0);
    const v67 = Array(12).fill(0);
    const v95 = Array(12).fill(0);
    const v16 = Array(960).fill(0);
    const v15 = Array(12).fill(0);
    const v55 = Array(12).fill(0);
    const v14 = Array(320).fill(0);
    const v13 = Array(4).fill(0);
    v21 = v91[0];
    v31 = 1;
    v47 = 0;
    v5 = 0;
    v46 = 0;
    v53 = 0;
    for (v22 = 0; v22 < v21; v22++) {
        v51 = v91[v31];
        v31 += 1;
        v64 = 0;
        v4 = 0;
        if (v51 == 0) {
            v65[0] = v31;
            v4 = v91[(v31 + 1)];
            v64 = 1;
            v31 += 2;
        } else {
            if ((v51 == 1) || (v51 == 5) || (v51 == 7)) {
                v65[0] = v31;
                v64 = 1;
                v31 += 1;
            } else {
                if ((v51 == 2) || (v51 == 3) || (v51 == 9)) {
                    v65[0] = v31;
                    v65[1] = (v31 + 1);
                    v64 = 2;
                    v31 += 2;
                } else {
                    if (v51 == 4) {
                        v4 = v91[v31];
                        v65[0] = (v31 + 1);
                        v64 = 1;
                        v31 += 2;
                    }
                }
            }
        }
        v94 = 1;
        for (v63 = 0; v63 < v64; v63++) {
            v88 = v65[v63];
            v77 = v90[v88];
            v76 = v89[v88];
            v44 = 0;
            v75 = 0;
            if (v19[v77] == 64) {
                v1 = (v19[(v77 + 1)] - 48);
                if (v2[v1] == 0) {
                    v94 = 0;
                } else {
                    for (v18 = 0; v18 < v2[v1]; v18++) {
                        v43[v44] = v3[((v1 * 80) + v18)];
                        v44 += 1;
                    }
                }
                v75 = 2;
            }
            for (v18 = v75; v18 < v76; v18++) {
                v43[v44] = v19[(v77 + v18)];
                v44 += 1;
            }
            v59 = 1;
            v58[0] = 47;
            v25 = 0;
            v82 = 0;
            while (v82 < v44) {
                if (v43[v82] == 47) {
                    v82 += 1;
                    continue;
                }
                v27 = v82;
                while ((v82 < v44) && (v43[v82] != 47)) {
                    v82 += 1;
                }
                v26 = (v82 - v27);
                if ((v26 == 1) && (v43[v27] == 46)) {
                    continue;
                }
                if ((v26 == 2) && (v43[v27] == 46) && (v43[(v27 + 1)] == 46)) {
                    if (v25 > 0) {
                        v25 -= 1;
                        v59 = v28[v25];
                    }
                    continue;
                }
                v28[v25] = v59;
                v25 += 1;
                if (v59 > 1) {
                    v58[v59] = 47;
                    v59 += 1;
                }
                for (v18 = v27; v18 < (v27 + v26); v18++) {
                    v58[v59] = v43[v18];
                    v59 += 1;
                }
            }
            if (v59 > 64) {
                v94 = 0;
            } else {
                v61[v63] = v59;
                for (v18 = 0; v18 < v59; v18++) {
                    v60[((v63 * 80) + v18)] = v58[v18];
                }
            }
            v80[v63] = (-1);
            for (v45 = 0; v45 < v46; v45++) {
                v41 = 1;
                if ((v0[v45] == 0) || (v72[v45] != v59)) {
                    v41 = 0;
                } else {
                    for (v18 = 0; v18 < v59; v18++) {
                        if (v73[((v45 * 80) + v18)] != v58[v18]) {
                            v41 = 0;
                        }
                    }
                }
                if (v41 == 1) {
                    v80[v63] = v45;
                }
            }
        }
        for (v45 = 0; v45 < v46; v45++) {
            v17[v45] = 0;
        }
        v56 = 0;
        v57 = (v47 + 1);
        if (v94 == 0) {
            v69.push(String("ERR"));
            continue;
        }
        v49 = (-1);
        if (v64 > 0) {
            v49 = v80[0];
        }
        if (v51 == 0) {
            v20 = 0;
            if (v61[0] == 1) {
                v20 = 1;
            }
            if (v49 < 0) {
                for (v45 = 0; v45 < v46; v45++) {
                    if (v0[v45] == 1) {
                        v23 = Math.min(v61[0], v72[v45]);
                        v41 = 1;
                        for (v18 = 0; v18 < v23; v18++) {
                            if (v60[v18] != v73[((v45 * 80) + v18)]) {
                                v41 = 0;
                            }
                        }
                        if (v41 == 1) {
                            if ((v61[0] < v72[v45]) && (v73[((v45 * 80) + v23)] == 47)) {
                                v20 = 1;
                            }
                            if ((v72[v45] < v61[0]) && (v60[v23] == 47)) {
                                v20 = 1;
                            }
                        }
                    }
                }
            }
            if (v20 == 1) {
                v69.push(String("COLLISION"));
            } else {
                if ((v49 < 0) && (v46 == 12)) {
                    v69.push(String("FULL"));
                } else {
                    if ((v49 >= 0) && (v29[v49] == v4)) {
                        v69.push(String("NOOP"));
                        v69.push(String(v49));
                    } else {
                        if (v49 < 0) {
                            v49 = v46;
                            v46 += 1;
                            v0[v49] = 1;
                            v72[v49] = v61[0];
                            for (v18 = 0; v18 < v61[0]; v18++) {
                                v73[((v49 * 80) + v18)] = v60[v18];
                            }
                        }
                        v29[v49] = v4;
                        v70[v49] = v57;
                        v17[v49] = 1;
                        v56 = 1;
                        v69.push(String("PUT"));
                        v69.push(String(v49));
                    }
                }
            }
        } else {
            if (v51 == 1) {
                if (v49 < 0) {
                    v69.push(String("MISS"));
                } else {
                    v17[v49] = 1;
                    for (v45 = 0; v45 < v46; v45++) {
                        if (v37[((v45 * 12) + v49)] == 1) {
                            v17[v45] = 1;
                            v70[v45] = v57;
                        }
                        v37[((v45 * 12) + v49)] = 0;
                        v37[((v49 * 12) + v45)] = 0;
                    }
                    v0[v49] = 0;
                    v56 = 1;
                    v69.push(String("REMOVE"));
                    v69.push(String(v49));
                }
            } else {
                if ((v51 == 2) || (v51 == 3)) {
                    v33 = v80[1];
                    if ((v49 < 0) || (v33 < 0)) {
                        v69.push(String("MISS"));
                    } else {
                        v35 = 0;
                        if (v51 == 2) {
                            v35 = 1;
                        }
                        if (v37[((v49 * 12) + v33)] == v35) {
                            v69.push(String("NOOP"));
                        } else {
                            v37[((v49 * 12) + v33)] = v35;
                            v70[v49] = v57;
                            v17[v49] = 1;
                            v56 = 1;
                            v69.push(String("EDGE"));
                        }
                        v69.push(String(v49));
                        v69.push(String(v33));
                    }
                } else {
                    if (v51 == 4) {
                        v41 = 1;
                        if (v2[v4] != v61[0]) {
                            v41 = 0;
                        } else {
                            for (v18 = 0; v18 < v61[0]; v18++) {
                                if (v3[((v4 * 80) + v18)] != v60[v18]) {
                                    v41 = 0;
                                }
                            }
                        }
                        if (v41 == 1) {
                            v69.push(String("NOOP"));
                        } else {
                            v2[v4] = v61[0];
                            for (v18 = 0; v18 < v61[0]; v18++) {
                                v3[((v4 * 80) + v18)] = v60[v18];
                            }
                            v56 = 1;
                            v69.push(String("ALIAS"));
                        }
                        v69.push(String(v4));
                    } else {
                        if (v51 == 5) {
                            v48 = (-1);
                            for (v85 = 0; v85 < 4; v85++) {
                                v41 = 1;
                                if (v9[v85] != v61[0]) {
                                    v41 = 0;
                                } else {
                                    for (v18 = 0; v18 < v61[0]; v18++) {
                                        if (v10[((v85 * 80) + v18)] != v60[v18]) {
                                            v41 = 0;
                                        }
                                    }
                                }
                                if (v41 == 1) {
                                    v48 = v85;
                                }
                            }
                            v53 += 1;
                            v69.push(String("LOOK"));
                            if (v48 >= 0) {
                                v69.push(String(v8[v48]));
                                v69.push(String("HIT"));
                            } else {
                                v69.push(String(v49));
                                v69.push(String("MISS"));
                                for (v85 = 0; v85 < 4; v85++) {
                                    if ((v9[v85] == 0) && (v48 < 0)) {
                                        v48 = v85;
                                    }
                                }
                                if (v48 < 0) {
                                    v48 = 0;
                                    for (v85 = 0; v85 < 4; v85++) {
                                        if (v7[v85] < v7[v48]) {
                                            v48 = v85;
                                        }
                                    }
                                }
                                v9[v48] = v61[0];
                                v8[v48] = v49;
                                for (v18 = 0; v18 < v61[0]; v18++) {
                                    v10[((v48 * 80) + v18)] = v60[v18];
                                }
                            }
                            v7[v48] = v53;
                        } else {
                            if (v51 == 6) {
                                v30 = 0;
                                for (v45 = 0; v45 < v46; v45++) {
                                    v95[v45] = 0;
                                    if ((v0[v45] == 1) && (v36[v45] > 0)) {
                                        v30 += 1;
                                    }
                                }
                                v69.push(String("DIRTY"));
                                v69.push(String(v30));
                                for (v87 = 0; v87 < v30; v87++) {
                                    v83 = (-1);
                                    for (v12 = 0; v12 < v46; v12++) {
                                        if ((v0[v12] == 1) && (v36[v12] > 0) && (v95[v12] == 0)) {
                                            if (v83 < 0) {
                                                v83 = v12;
                                            } else {
                                                v52 = 0;
                                                v42 = 1;
                                                v23 = Math.min(v72[v12], v72[v83]);
                                                for (v18 = 0; v18 < v23; v18++) {
                                                    if ((v42 == 1) && (v73[((v12 * 80) + v18)] != v73[((v83 * 80) + v18)])) {
                                                        if (v73[((v12 * 80) + v18)] < v73[((v83 * 80) + v18)]) {
                                                            v52 = 1;
                                                        }
                                                        v42 = 0;
                                                    }
                                                }
                                                if ((v42 == 1) && (v72[v12] < v72[v83])) {
                                                    v52 = 1;
                                                }
                                                if ((v36[v12] < v36[v83]) || ((v36[v12] == v36[v83]) && (v52 == 1))) {
                                                    v83 = v12;
                                                }
                                            }
                                        }
                                    }
                                    v95[v83] = 1;
                                    v69.push(String(v83));
                                    v69.push(String(v36[v83]));
                                    v69.push(String(v70[v83]));
                                    v69.push("");
                                    for (v18 = 0; v18 < v72[v83]; v18++) {
                                        v69[v69.length - 1] += String.fromCharCode(v73[((v83 * 80) + v18)]);
                                    }
                                }
                            } else {
                                if (v51 == 7) {
                                    if (v49 < 0) {
                                        v69.push(String("MISS"));
                                    } else {
                                        for (v45 = 0; v45 < v46; v45++) {
                                            v78[v45] = 0;
                                            v24[v45] = 0;
                                        }
                                        v78[v49] = 1;
                                        for (v74 = 0; v74 < v46; v74++) {
                                            for (v71 = 0; v71 < v46; v71++) {
                                                for (v33 = 0; v33 < v46; v33++) {
                                                    if ((v78[v71] == 1) && (v37[((v71 * 12) + v33)] == 1)) {
                                                        v78[v33] = 1;
                                                    }
                                                }
                                            }
                                        }
                                        v30 = 0;
                                        for (v45 = 0; v45 < v46; v45++) {
                                            v30 += v78[v45];
                                        }
                                        v32 = 0;
                                        v66 = 0;
                                        for (v87 = 0; v87 < v30; v87++) {
                                            v83 = (-1);
                                            for (v12 = 0; v12 < v46; v12++) {
                                                if ((v78[v12] == 1) && (v24[v12] == 0)) {
                                                    v79 = 1;
                                                    for (v33 = 0; v33 < v46; v33++) {
                                                        if ((v37[((v12 * 12) + v33)] == 1) && (v24[v33] == 0)) {
                                                            v79 = 0;
                                                        }
                                                    }
                                                    if (v79 == 1) {
                                                        if (v83 < 0) {
                                                            v83 = v12;
                                                        } else {
                                                            v52 = 0;
                                                            v42 = 1;
                                                            v23 = Math.min(v72[v12], v72[v83]);
                                                            for (v18 = 0; v18 < v23; v18++) {
                                                                if ((v42 == 1) && (v73[((v12 * 80) + v18)] != v73[((v83 * 80) + v18)])) {
                                                                    if (v73[((v12 * 80) + v18)] < v73[((v83 * 80) + v18)]) {
                                                                        v52 = 1;
                                                                    }
                                                                    v42 = 0;
                                                                }
                                                            }
                                                            if ((v42 == 1) && (v72[v12] < v72[v83])) {
                                                                v52 = 1;
                                                            }
                                                            if (v52 == 1) {
                                                                v83 = v12;
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                            if (v83 < 0) {
                                                v32 = 1;
                                                break;
                                            }
                                            v67[v66] = v83;
                                            v66 += 1;
                                            v24[v83] = 1;
                                        }
                                        if (v32 == 1) {
                                            v69.push(String("CYCLE"));
                                        } else {
                                            v30 = 0;
                                            for (v87 = 0; v87 < v66; v87++) {
                                                if (v36[v67[v87]] > 0) {
                                                    v30 += 1;
                                                }
                                            }
                                            v69.push(String("BUILD"));
                                            v69.push(String(v30));
                                            for (v87 = 0; v87 < v66; v87++) {
                                                v45 = v67[v87];
                                                if (v36[v45] > 0) {
                                                    for (v33 = 0; v33 < v46; v33++) {
                                                        v78[v33] = 0;
                                                    }
                                                    v78[v45] = 1;
                                                    for (v74 = 0; v74 < v46; v74++) {
                                                        for (v71 = 0; v71 < v46; v71++) {
                                                            for (v33 = 0; v33 < v46; v33++) {
                                                                if ((v78[v71] == 1) && (v37[((v71 * 12) + v33)] == 1)) {
                                                                    v78[v33] = 1;
                                                                }
                                                            }
                                                        }
                                                    }
                                                    v93 = 0;
                                                    for (v33 = 0; v33 < v46; v33++) {
                                                        if (v78[v33] == 1) {
                                                            v93 += v29[v33];
                                                        }
                                                    }
                                                    v5 += 1;
                                                    v6[v45] = v5;
                                                    v11[v45] = v93;
                                                    v36[v45] = 0;
                                                    v69.push(String(v45));
                                                    v69.push(String(v5));
                                                    v69.push(String(v93));
                                                }
                                            }
                                            v69.push(String("TOTAL"));
                                            v69.push(String(v11[v49]));
                                        }
                                    }
                                } else {
                                    if (v51 == 8) {
                                        v30 = 0;
                                        for (v45 = 0; v45 < v46; v45++) {
                                            if (v0[v45] == 1) {
                                                v30 += 1;
                                            }
                                        }
                                        v69.push(String("STATE"));
                                        v69.push(String(v47));
                                        v69.push(String(v5));
                                        v69.push(String(v30));
                                        for (v45 = 0; v45 < v46; v45++) {
                                            if (v0[v45] == 1) {
                                                v69.push(String(v45));
                                                v69.push("");
                                                for (v18 = 0; v18 < v72[v45]; v18++) {
                                                    v69[v69.length - 1] += String.fromCharCode(v73[((v45 * 80) + v18)]);
                                                }
                                                v69.push(String(v29[v45]));
                                                v69.push(String(v70[v45]));
                                                v69.push(String(v36[v45]));
                                                v69.push(String(v6[v45]));
                                                v69.push(String(v11[v45]));
                                                v30 = 0;
                                                for (v33 = 0; v33 < v46; v33++) {
                                                    v30 += v37[((v45 * 12) + v33)];
                                                }
                                                v69.push(String(v30));
                                                for (v33 = 0; v33 < v46; v33++) {
                                                    if (v37[((v45 * 12) + v33)] == 1) {
                                                        v69.push(String(v33));
                                                    }
                                                }
                                            }
                                        }
                                        v30 = 0;
                                        for (v1 = 0; v1 < 4; v1++) {
                                            if (v2[v1] > 0) {
                                                v30 += 1;
                                            }
                                        }
                                        v69.push(String("ALIASES"));
                                        v69.push(String(v30));
                                        for (v1 = 0; v1 < 4; v1++) {
                                            if (v2[v1] > 0) {
                                                v69.push(String(v1));
                                                v69.push("");
                                                for (v18 = 0; v18 < v2[v1]; v18++) {
                                                    v69[v69.length - 1] += String.fromCharCode(v3[((v1 * 80) + v18)]);
                                                }
                                            }
                                        }
                                        v30 = 0;
                                        for (v85 = 0; v85 < 4; v85++) {
                                            if (v9[v85] > 0) {
                                                v30 += 1;
                                            }
                                        }
                                        v69.push(String("CACHE"));
                                        v69.push(String(v30));
                                        v62 = 0;
                                        for (v87 = 0; v87 < v30; v87++) {
                                            v84 = (-1);
                                            for (v85 = 0; v85 < 4; v85++) {
                                                if ((v9[v85] > 0) && (v7[v85] > v62)) {
                                                    if ((v84 < 0) || (v7[v85] < v7[v84])) {
                                                        v84 = v85;
                                                    }
                                                }
                                            }
                                            v62 = v7[v84];
                                            v69.push("");
                                            for (v18 = 0; v18 < v9[v84]; v18++) {
                                                v69[v69.length - 1] += String.fromCharCode(v10[((v84 * 80) + v18)]);
                                            }
                                            v69.push(String(v8[v84]));
                                        }
                                    } else {
                                        if (v51 == 9) {
                                            if (v49 >= 0) {
                                                v81 = 1;
                                                if (v61[0] != v61[1]) {
                                                    v81 = 0;
                                                } else {
                                                    for (v18 = 0; v18 < v61[0]; v18++) {
                                                        if (v60[v18] != v60[(80 + v18)]) {
                                                            v81 = 0;
                                                        }
                                                    }
                                                }
                                                v20 = 0;
                                                if (v61[1] == 1) {
                                                    v20 = 1;
                                                }
                                                for (v45 = 0; v45 < v46; v45++) {
                                                    if ((v0[v45] == 1) && (v45 != v49)) {
                                                        v23 = Math.min(v61[1], v72[v45]);
                                                        v41 = 1;
                                                        for (v18 = 0; v18 < v23; v18++) {
                                                            if (v60[(80 + v18)] != v73[((v45 * 80) + v18)]) {
                                                                v41 = 0;
                                                            }
                                                        }
                                                        if (v41 == 1) {
                                                            if (v61[1] == v72[v45]) {
                                                                v20 = 1;
                                                            } else {
                                                                if (v61[1] < v72[v45]) {
                                                                    if (v73[((v45 * 80) + v23)] == 47) {
                                                                        v20 = 1;
                                                                    }
                                                                } else {
                                                                    if (v60[(80 + v23)] == 47) {
                                                                        v20 = 1;
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                                if (v81 == 1) {
                                                    v69.push(String("NOOP"));
                                                    v69.push(String(v49));
                                                } else {
                                                    if (v20 == 1) {
                                                        v69.push(String("COLLISION"));
                                                    } else {
                                                        v72[v49] = v61[1];
                                                        for (v18 = 0; v18 < v61[1]; v18++) {
                                                            v73[((v49 * 80) + v18)] = v60[(80 + v18)];
                                                        }
                                                        v70[v49] = v57;
                                                        v17[v49] = 1;
                                                        v56 = 1;
                                                        v69.push(String("RENAMED"));
                                                        v69.push(String(v49));
                                                    }
                                                }
                                            } else {
                                                v54 = 0;
                                                for (v45 = 0; v45 < v46; v45++) {
                                                    v55[v45] = 0;
                                                    if ((v0[v45] == 1) && (v72[v45] > v61[0])) {
                                                        v50 = 1;
                                                        for (v18 = 0; v18 < v61[0]; v18++) {
                                                            if (v73[((v45 * 80) + v18)] != v60[v18]) {
                                                                v50 = 0;
                                                            }
                                                        }
                                                        if (v73[((v45 * 80) + v61[0])] != 47) {
                                                            v50 = 0;
                                                        }
                                                        if (v50 == 1) {
                                                            v55[v45] = 1;
                                                            v54 += 1;
                                                        }
                                                    }
                                                }
                                                v81 = 1;
                                                v34 = 0;
                                                if (v61[0] != v61[1]) {
                                                    v81 = 0;
                                                }
                                                for (v18 = 0; v18 < Math.min(v61[0], v61[1]); v18++) {
                                                    if (v60[v18] != v60[(80 + v18)]) {
                                                        v81 = 0;
                                                    }
                                                }
                                                if (v61[1] > v61[0]) {
                                                    v34 = 1;
                                                    for (v18 = 0; v18 < v61[0]; v18++) {
                                                        if (v60[v18] != v60[(80 + v18)]) {
                                                            v34 = 0;
                                                        }
                                                    }
                                                    if (v60[(80 + v61[0])] != 47) {
                                                        v34 = 0;
                                                    }
                                                }
                                                if ((v61[0] == 1) || (v61[1] == 1)) {
                                                    v69.push(String("ROOT"));
                                                } else {
                                                    if (v54 == 0) {
                                                        v69.push(String("MISS"));
                                                    } else {
                                                        if (v81 == 1) {
                                                            v69.push(String("SAME"));
                                                        } else {
                                                            if (v34 == 1) {
                                                                v69.push(String("CYCLE"));
                                                            } else {
                                                                v92 = 0;
                                                                for (v45 = 0; v45 < v46; v45++) {
                                                                    v15[v45] = v72[v45];
                                                                    if (v55[v45] == 1) {
                                                                        v15[v45] = ((v61[1] + v72[v45]) - v61[0]);
                                                                    }
                                                                    if (v15[v45] > 64) {
                                                                        v92 = 1;
                                                                    } else {
                                                                        for (v18 = 0; v18 < v15[v45]; v18++) {
                                                                            if (v55[v45] == 0) {
                                                                                v16[((v45 * 80) + v18)] = v73[((v45 * 80) + v18)];
                                                                            } else {
                                                                                if (v18 < v61[1]) {
                                                                                    v16[((v45 * 80) + v18)] = v60[(80 + v18)];
                                                                                } else {
                                                                                    v16[((v45 * 80) + v18)] = v73[((((v45 * 80) + v18) - v61[1]) + v61[0])];
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                                for (v1 = 0; v1 < 4; v1++) {
                                                                    v50 = 1;
                                                                    if (v2[v1] < v61[0]) {
                                                                        v50 = 0;
                                                                    } else {
                                                                        for (v18 = 0; v18 < v61[0]; v18++) {
                                                                            if (v3[((v1 * 80) + v18)] != v60[v18]) {
                                                                                v50 = 0;
                                                                            }
                                                                        }
                                                                        if ((v2[v1] > v61[0]) && (v3[((v1 * 80) + v61[0])] != 47)) {
                                                                            v50 = 0;
                                                                        }
                                                                    }
                                                                    v13[v1] = v2[v1];
                                                                    if (v50 == 1) {
                                                                        v13[v1] = ((v61[1] + v2[v1]) - v61[0]);
                                                                    }
                                                                    if (v13[v1] > 64) {
                                                                        v92 = 1;
                                                                    } else {
                                                                        for (v18 = 0; v18 < v13[v1]; v18++) {
                                                                            if (v50 == 0) {
                                                                                v14[((v1 * 80) + v18)] = v3[((v1 * 80) + v18)];
                                                                            } else {
                                                                                if (v18 < v61[1]) {
                                                                                    v14[((v1 * 80) + v18)] = v60[(80 + v18)];
                                                                                } else {
                                                                                    v14[((v1 * 80) + v18)] = v3[((((v1 * 80) + v18) - v61[1]) + v61[0])];
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                                v20 = 0;
                                                                if (v92 == 0) {
                                                                    for (v45 = 0; v45 < v46; v45++) {
                                                                        if (v0[v45] == 1) {
                                                                            for (v68 = (v45 + 1); v68 < v46; v68++) {
                                                                                if (v0[v68] == 1) {
                                                                                    v23 = Math.min(v15[v45], v15[v68]);
                                                                                    v41 = 1;
                                                                                    for (v18 = 0; v18 < v23; v18++) {
                                                                                        if (v16[((v45 * 80) + v18)] != v16[((v68 * 80) + v18)]) {
                                                                                            v41 = 0;
                                                                                        }
                                                                                    }
                                                                                    if (v41 == 1) {
                                                                                        if (v15[v45] == v15[v68]) {
                                                                                            v20 = 1;
                                                                                        } else {
                                                                                            if (v15[v45] < v15[v68]) {
                                                                                                if (v16[((v68 * 80) + v23)] == 47) {
                                                                                                    v20 = 1;
                                                                                                }
                                                                                            } else {
                                                                                                if (v16[((v45 * 80) + v23)] == 47) {
                                                                                                    v20 = 1;
                                                                                                }
                                                                                            }
                                                                                        }
                                                                                    }
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                                if (v92 == 1) {
                                                                    v69.push(String("LONG"));
                                                                } else {
                                                                    if (v20 == 1) {
                                                                        v69.push(String("COLLISION"));
                                                                    } else {
                                                                        for (v45 = 0; v45 < v46; v45++) {
                                                                            if (v55[v45] == 1) {
                                                                                v72[v45] = v15[v45];
                                                                                for (v18 = 0; v18 < v72[v45]; v18++) {
                                                                                    v73[((v45 * 80) + v18)] = v16[((v45 * 80) + v18)];
                                                                                }
                                                                                v70[v45] = v57;
                                                                                v17[v45] = 1;
                                                                            }
                                                                        }
                                                                        for (v1 = 0; v1 < 4; v1++) {
                                                                            v2[v1] = v13[v1];
                                                                            for (v18 = 0; v18 < v2[v1]; v18++) {
                                                                                v3[((v1 * 80) + v18)] = v14[((v1 * 80) + v18)];
                                                                            }
                                                                        }
                                                                        v56 = 1;
                                                                        v69.push(String("MOVED"));
                                                                        v69.push(String(v54));
                                                                        for (v45 = 0; v45 < v46; v45++) {
                                                                            if (v55[v45] == 1) {
                                                                                v69.push(String(v45));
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
                            }
                        }
                    }
                }
            }
        }
        if (v56 == 1) {
            v47 = v57;
            for (v74 = 0; v74 < v46; v74++) {
                for (v71 = 0; v71 < v46; v71++) {
                    for (v33 = 0; v33 < v46; v33++) {
                        if ((v37[((v71 * 12) + v33)] == 1) && (v17[v33] == 1)) {
                            v17[v71] = 1;
                        }
                    }
                }
            }
            for (v45 = 0; v45 < v46; v45++) {
                if ((v0[v45] == 1) && (v17[v45] == 1) && (v36[v45] == 0)) {
                    v36[v45] = v47;
                }
            }
            for (v85 = 0; v85 < 4; v85++) {
                v9[v85] = 0;
            }
        }
    }
    return v69.join(" ");
}
