// Workspace index, legacy command protocol (one independent batch per line).
// First token: command count. Remaining records:
// 0 UPSERT path content; 1 REMOVE path; 2 LINK owner dependency; 3 UNLINK owner dependency;
// 4 ALIAS alias_id prefix; 5 LOOKUP path; 6 DIRTY; 7 BUILD path; 8 STATE; 9 RENAME from to.
// The implementation below is the definition of existing behavior and receipts.
// Paths are ASCII tokens. Directories are implicit; file IDs never recycle.
export function solve(line) {
    const v60 = [];
    const parts = line.trim().split(/\s+/);
    const v82 = parts.map(part => /^-?\d+$/.test(part) ? Number(part) : 0);
    const v81 = [], v80 = [], v15 = [];
    for (const part of parts) {
        v81.push(v15.length); v80.push(part.length);
        for (let byte = 0; byte < part.length; byte++) v15.push(part.charCodeAt(byte));
    }
    let v1 = 0;
    let v4 = 0;
    let v5 = 0;
    let v12 = 0;
    let v14 = 0;
    let v16 = 0;
    let v17 = 0;
    let v18 = 0;
    let v19 = 0;
    let v21 = 0;
    let v22 = 0;
    let v23 = 0;
    let v26 = 0;
    let v27 = 0;
    let v28 = 0;
    let v29 = 0;
    let v30 = 0;
    let v36 = 0;
    let v37 = 0;
    let v39 = 0;
    let v40 = 0;
    let v41 = 0;
    let v42 = 0;
    let v43 = 0;
    let v44 = 0;
    let v45 = 0;
    let v46 = 0;
    let v47 = 0;
    let v48 = 0;
    let v49 = 0;
    let v51 = 0;
    let v54 = 0;
    let v55 = 0;
    let v56 = 0;
    let v58 = 0;
    let v62 = 0;
    let v65 = 0;
    let v66 = 0;
    let v67 = 0;
    let v68 = 0;
    let v70 = 0;
    let v72 = 0;
    let v73 = 0;
    let v74 = 0;
    let v75 = 0;
    let v76 = 0;
    let v78 = 0;
    let v79 = 0;
    let v83 = 0;
    let v84 = 0;
    const v0 = Array(12).fill(0);
    const v64 = Array(960).fill(0);
    const v63 = Array(12).fill(0);
    const v25 = Array(12).fill(0);
    const v61 = Array(12).fill(0);
    const v31 = Array(12).fill(0);
    const v6 = Array(12).fill(0);
    const v11 = Array(12).fill(0);
    const v32 = Array(144).fill(0);
    const v3 = Array(320).fill(0);
    const v2 = Array(4).fill(0);
    const v10 = Array(320).fill(0);
    const v9 = Array(4).fill(0);
    const v8 = Array(4).fill(0);
    const v7 = Array(4).fill(0);
    const v13 = Array(12).fill(0);
    const v57 = Array(2).fill(0);
    const v52 = Array(160).fill(0);
    const v53 = Array(2).fill(0);
    const v71 = Array(2).fill(0);
    const v38 = Array(192).fill(0);
    const v50 = Array(192).fill(0);
    const v24 = Array(96).fill(0);
    const v69 = Array(12).fill(0);
    const v20 = Array(12).fill(0);
    const v59 = Array(12).fill(0);
    const v85 = Array(12).fill(0);
    v17 = v82[0];
    v27 = 1;
    v42 = 0;
    v5 = 0;
    v41 = 0;
    v47 = 0;
    for (v18 = 0; v18 < v17; v18++) {
        v45 = v82[v27];
        v27 += 1;
        v56 = 0;
        v4 = 0;
        if (v45 == 0) {
            v57[0] = v27;
            v4 = v82[(v27 + 1)];
            v56 = 1;
            v27 += 2;
        } else {
            if ((v45 == 1) || (v45 == 5) || (v45 == 7)) {
                v57[0] = v27;
                v56 = 1;
                v27 += 1;
            } else {
                if ((v45 == 2) || (v45 == 3) || (v45 == 9)) {
                    v57[0] = v27;
                    v57[1] = (v27 + 1);
                    v56 = 2;
                    v27 += 2;
                } else {
                    if (v45 == 4) {
                        v4 = v82[v27];
                        v57[0] = (v27 + 1);
                        v56 = 1;
                        v27 += 2;
                    }
                }
            }
        }
        v84 = 1;
        for (v55 = 0; v55 < v56; v55++) {
            v79 = v57[v55];
            v68 = v81[v79];
            v67 = v80[v79];
            v39 = 0;
            v66 = 0;
            if (v15[v68] == 64) {
                v1 = (v15[(v68 + 1)] - 48);
                if (v2[v1] == 0) {
                    v84 = 0;
                } else {
                    for (v14 = 0; v14 < v2[v1]; v14++) {
                        v38[v39] = v3[((v1 * 80) + v14)];
                        v39 += 1;
                    }
                }
                v66 = 2;
            }
            for (v14 = v66; v14 < v67; v14++) {
                v38[v39] = v15[(v68 + v14)];
                v39 += 1;
            }
            v51 = 1;
            v50[0] = 47;
            v21 = 0;
            v73 = 0;
            while (v73 < v39) {
                if (v38[v73] == 47) {
                    v73 += 1;
                    continue;
                }
                v23 = v73;
                while ((v73 < v39) && (v38[v73] != 47)) {
                    v73 += 1;
                }
                v22 = (v73 - v23);
                if ((v22 == 1) && (v38[v23] == 46)) {
                    continue;
                }
                if ((v22 == 2) && (v38[v23] == 46) && (v38[(v23 + 1)] == 46)) {
                    if (v21 > 0) {
                        v21 -= 1;
                        v51 = v24[v21];
                    }
                    continue;
                }
                v24[v21] = v51;
                v21 += 1;
                if (v51 > 1) {
                    v50[v51] = 47;
                    v51 += 1;
                }
                for (v14 = v23; v14 < (v23 + v22); v14++) {
                    v50[v51] = v38[v14];
                    v51 += 1;
                }
            }
            if (v51 > 64) {
                v84 = 0;
            } else {
                v53[v55] = v51;
                for (v14 = 0; v14 < v51; v14++) {
                    v52[((v55 * 80) + v14)] = v50[v14];
                }
            }
            v71[v55] = (-1);
            for (v40 = 0; v40 < v41; v40++) {
                v36 = 1;
                if ((v0[v40] == 0) || (v63[v40] != v51)) {
                    v36 = 0;
                } else {
                    for (v14 = 0; v14 < v51; v14++) {
                        if (v64[((v40 * 80) + v14)] != v50[v14]) {
                            v36 = 0;
                        }
                    }
                }
                if (v36 == 1) {
                    v71[v55] = v40;
                }
            }
        }
        for (v40 = 0; v40 < v41; v40++) {
            v13[v40] = 0;
        }
        v48 = 0;
        v49 = (v42 + 1);
        if (v84 == 0) {
            v60.push(String("ERR"));
            continue;
        }
        v44 = (-1);
        if (v56 > 0) {
            v44 = v71[0];
        }
        if (v45 == 0) {
            v16 = 0;
            if (v53[0] == 1) {
                v16 = 1;
            }
            if (v44 < 0) {
                for (v40 = 0; v40 < v41; v40++) {
                    if (v0[v40] == 1) {
                        v19 = Math.min(v53[0], v63[v40]);
                        v36 = 1;
                        for (v14 = 0; v14 < v19; v14++) {
                            if (v52[v14] != v64[((v40 * 80) + v14)]) {
                                v36 = 0;
                            }
                        }
                        if (v36 == 1) {
                            if ((v53[0] < v63[v40]) && (v64[((v40 * 80) + v19)] == 47)) {
                                v16 = 1;
                            }
                            if ((v63[v40] < v53[0]) && (v52[v19] == 47)) {
                                v16 = 1;
                            }
                        }
                    }
                }
            }
            if (v16 == 1) {
                v60.push(String("COLLISION"));
            } else {
                if ((v44 < 0) && (v41 == 12)) {
                    v60.push(String("FULL"));
                } else {
                    if ((v44 >= 0) && (v25[v44] == v4)) {
                        v60.push(String("NOOP"));
                        v60.push(String(v44));
                    } else {
                        if (v44 < 0) {
                            v44 = v41;
                            v41 += 1;
                            v0[v44] = 1;
                            v63[v44] = v53[0];
                            for (v14 = 0; v14 < v53[0]; v14++) {
                                v64[((v44 * 80) + v14)] = v52[v14];
                            }
                        }
                        v25[v44] = v4;
                        v61[v44] = v49;
                        v13[v44] = 1;
                        v48 = 1;
                        v60.push(String("PUT"));
                        v60.push(String(v44));
                    }
                }
            }
        } else {
            if (v45 == 1) {
                if (v44 < 0) {
                    v60.push(String("MISS"));
                } else {
                    v13[v44] = 1;
                    for (v40 = 0; v40 < v41; v40++) {
                        if (v32[((v40 * 12) + v44)] == 1) {
                            v13[v40] = 1;
                            v61[v40] = v49;
                        }
                        v32[((v40 * 12) + v44)] = 0;
                        v32[((v44 * 12) + v40)] = 0;
                    }
                    v0[v44] = 0;
                    v48 = 1;
                    v60.push(String("REMOVE"));
                    v60.push(String(v44));
                }
            } else {
                if ((v45 == 2) || (v45 == 3)) {
                    v29 = v71[1];
                    if ((v44 < 0) || (v29 < 0)) {
                        v60.push(String("MISS"));
                    } else {
                        v30 = 0;
                        if (v45 == 2) {
                            v30 = 1;
                        }
                        if (v32[((v44 * 12) + v29)] == v30) {
                            v60.push(String("NOOP"));
                        } else {
                            v32[((v44 * 12) + v29)] = v30;
                            v61[v44] = v49;
                            v13[v44] = 1;
                            v48 = 1;
                            v60.push(String("EDGE"));
                        }
                        v60.push(String(v44));
                        v60.push(String(v29));
                    }
                } else {
                    if (v45 == 4) {
                        v36 = 1;
                        if (v2[v4] != v53[0]) {
                            v36 = 0;
                        } else {
                            for (v14 = 0; v14 < v53[0]; v14++) {
                                if (v3[((v4 * 80) + v14)] != v52[v14]) {
                                    v36 = 0;
                                }
                            }
                        }
                        if (v36 == 1) {
                            v60.push(String("NOOP"));
                        } else {
                            v2[v4] = v53[0];
                            for (v14 = 0; v14 < v53[0]; v14++) {
                                v3[((v4 * 80) + v14)] = v52[v14];
                            }
                            v48 = 1;
                            v60.push(String("ALIAS"));
                        }
                        v60.push(String(v4));
                    } else {
                        if (v45 == 5) {
                            v43 = (-1);
                            for (v76 = 0; v76 < 4; v76++) {
                                v36 = 1;
                                if (v9[v76] != v53[0]) {
                                    v36 = 0;
                                } else {
                                    for (v14 = 0; v14 < v53[0]; v14++) {
                                        if (v10[((v76 * 80) + v14)] != v52[v14]) {
                                            v36 = 0;
                                        }
                                    }
                                }
                                if (v36 == 1) {
                                    v43 = v76;
                                }
                            }
                            v47 += 1;
                            v60.push(String("LOOK"));
                            if (v43 >= 0) {
                                v60.push(String(v8[v43]));
                                v60.push(String("HIT"));
                            } else {
                                v60.push(String(v44));
                                v60.push(String("MISS"));
                                for (v76 = 0; v76 < 4; v76++) {
                                    if ((v9[v76] == 0) && (v43 < 0)) {
                                        v43 = v76;
                                    }
                                }
                                if (v43 < 0) {
                                    v43 = 0;
                                    for (v76 = 0; v76 < 4; v76++) {
                                        if (v7[v76] < v7[v43]) {
                                            v43 = v76;
                                        }
                                    }
                                }
                                v9[v43] = v53[0];
                                v8[v43] = v44;
                                for (v14 = 0; v14 < v53[0]; v14++) {
                                    v10[((v43 * 80) + v14)] = v52[v14];
                                }
                            }
                            v7[v43] = v47;
                        } else {
                            if (v45 == 6) {
                                v26 = 0;
                                for (v40 = 0; v40 < v41; v40++) {
                                    v85[v40] = 0;
                                    if ((v0[v40] == 1) && (v31[v40] > 0)) {
                                        v26 += 1;
                                    }
                                }
                                v60.push(String("DIRTY"));
                                v60.push(String(v26));
                                for (v78 = 0; v78 < v26; v78++) {
                                    v74 = (-1);
                                    for (v12 = 0; v12 < v41; v12++) {
                                        if ((v0[v12] == 1) && (v31[v12] > 0) && (v85[v12] == 0)) {
                                            if (v74 < 0) {
                                                v74 = v12;
                                            } else {
                                                v46 = 0;
                                                v37 = 1;
                                                v19 = Math.min(v63[v12], v63[v74]);
                                                for (v14 = 0; v14 < v19; v14++) {
                                                    if ((v37 == 1) && (v64[((v12 * 80) + v14)] != v64[((v74 * 80) + v14)])) {
                                                        if (v64[((v12 * 80) + v14)] < v64[((v74 * 80) + v14)]) {
                                                            v46 = 1;
                                                        }
                                                        v37 = 0;
                                                    }
                                                }
                                                if ((v37 == 1) && (v63[v12] < v63[v74])) {
                                                    v46 = 1;
                                                }
                                                if ((v31[v12] < v31[v74]) || ((v31[v12] == v31[v74]) && (v46 == 1))) {
                                                    v74 = v12;
                                                }
                                            }
                                        }
                                    }
                                    v85[v74] = 1;
                                    v60.push(String(v74));
                                    v60.push(String(v31[v74]));
                                    v60.push(String(v61[v74]));
                                    v60.push("");
                                    for (v14 = 0; v14 < v63[v74]; v14++) {
                                        v60[v60.length - 1] += String.fromCharCode(v64[((v74 * 80) + v14)]);
                                    }
                                }
                            } else {
                                if (v45 == 7) {
                                    if (v44 < 0) {
                                        v60.push(String("MISS"));
                                    } else {
                                        for (v40 = 0; v40 < v41; v40++) {
                                            v69[v40] = 0;
                                            v20[v40] = 0;
                                        }
                                        v69[v44] = 1;
                                        for (v65 = 0; v65 < v41; v65++) {
                                            for (v62 = 0; v62 < v41; v62++) {
                                                for (v29 = 0; v29 < v41; v29++) {
                                                    if ((v69[v62] == 1) && (v32[((v62 * 12) + v29)] == 1)) {
                                                        v69[v29] = 1;
                                                    }
                                                }
                                            }
                                        }
                                        v26 = 0;
                                        for (v40 = 0; v40 < v41; v40++) {
                                            v26 += v69[v40];
                                        }
                                        v28 = 0;
                                        v58 = 0;
                                        for (v78 = 0; v78 < v26; v78++) {
                                            v74 = (-1);
                                            for (v12 = 0; v12 < v41; v12++) {
                                                if ((v69[v12] == 1) && (v20[v12] == 0)) {
                                                    v70 = 1;
                                                    for (v29 = 0; v29 < v41; v29++) {
                                                        if ((v32[((v12 * 12) + v29)] == 1) && (v20[v29] == 0)) {
                                                            v70 = 0;
                                                        }
                                                    }
                                                    if (v70 == 1) {
                                                        if (v74 < 0) {
                                                            v74 = v12;
                                                        } else {
                                                            v46 = 0;
                                                            v37 = 1;
                                                            v19 = Math.min(v63[v12], v63[v74]);
                                                            for (v14 = 0; v14 < v19; v14++) {
                                                                if ((v37 == 1) && (v64[((v12 * 80) + v14)] != v64[((v74 * 80) + v14)])) {
                                                                    if (v64[((v12 * 80) + v14)] < v64[((v74 * 80) + v14)]) {
                                                                        v46 = 1;
                                                                    }
                                                                    v37 = 0;
                                                                }
                                                            }
                                                            if ((v37 == 1) && (v63[v12] < v63[v74])) {
                                                                v46 = 1;
                                                            }
                                                            if (v46 == 1) {
                                                                v74 = v12;
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                            if (v74 < 0) {
                                                v28 = 1;
                                                break;
                                            }
                                            v59[v58] = v74;
                                            v58 += 1;
                                            v20[v74] = 1;
                                        }
                                        if (v28 == 1) {
                                            v60.push(String("CYCLE"));
                                        } else {
                                            v26 = 0;
                                            for (v78 = 0; v78 < v58; v78++) {
                                                if (v31[v59[v78]] > 0) {
                                                    v26 += 1;
                                                }
                                            }
                                            v60.push(String("BUILD"));
                                            v60.push(String(v26));
                                            for (v78 = 0; v78 < v58; v78++) {
                                                v40 = v59[v78];
                                                if (v31[v40] > 0) {
                                                    for (v29 = 0; v29 < v41; v29++) {
                                                        v69[v29] = 0;
                                                    }
                                                    v69[v40] = 1;
                                                    for (v65 = 0; v65 < v41; v65++) {
                                                        for (v62 = 0; v62 < v41; v62++) {
                                                            for (v29 = 0; v29 < v41; v29++) {
                                                                if ((v69[v62] == 1) && (v32[((v62 * 12) + v29)] == 1)) {
                                                                    v69[v29] = 1;
                                                                }
                                                            }
                                                        }
                                                    }
                                                    v83 = 0;
                                                    for (v29 = 0; v29 < v41; v29++) {
                                                        if (v69[v29] == 1) {
                                                            v83 += v25[v29];
                                                        }
                                                    }
                                                    v5 += 1;
                                                    v6[v40] = v5;
                                                    v11[v40] = v83;
                                                    v31[v40] = 0;
                                                    v60.push(String(v40));
                                                    v60.push(String(v5));
                                                    v60.push(String(v83));
                                                }
                                            }
                                            v60.push(String("TOTAL"));
                                            v60.push(String(v11[v44]));
                                        }
                                    }
                                } else {
                                    if (v45 == 8) {
                                        v26 = 0;
                                        for (v40 = 0; v40 < v41; v40++) {
                                            if (v0[v40] == 1) {
                                                v26 += 1;
                                            }
                                        }
                                        v60.push(String("STATE"));
                                        v60.push(String(v42));
                                        v60.push(String(v5));
                                        v60.push(String(v26));
                                        for (v40 = 0; v40 < v41; v40++) {
                                            if (v0[v40] == 1) {
                                                v60.push(String(v40));
                                                v60.push("");
                                                for (v14 = 0; v14 < v63[v40]; v14++) {
                                                    v60[v60.length - 1] += String.fromCharCode(v64[((v40 * 80) + v14)]);
                                                }
                                                v60.push(String(v25[v40]));
                                                v60.push(String(v61[v40]));
                                                v60.push(String(v31[v40]));
                                                v60.push(String(v6[v40]));
                                                v60.push(String(v11[v40]));
                                                v26 = 0;
                                                for (v29 = 0; v29 < v41; v29++) {
                                                    v26 += v32[((v40 * 12) + v29)];
                                                }
                                                v60.push(String(v26));
                                                for (v29 = 0; v29 < v41; v29++) {
                                                    if (v32[((v40 * 12) + v29)] == 1) {
                                                        v60.push(String(v29));
                                                    }
                                                }
                                            }
                                        }
                                        v26 = 0;
                                        for (v1 = 0; v1 < 4; v1++) {
                                            if (v2[v1] > 0) {
                                                v26 += 1;
                                            }
                                        }
                                        v60.push(String("ALIASES"));
                                        v60.push(String(v26));
                                        for (v1 = 0; v1 < 4; v1++) {
                                            if (v2[v1] > 0) {
                                                v60.push(String(v1));
                                                v60.push("");
                                                for (v14 = 0; v14 < v2[v1]; v14++) {
                                                    v60[v60.length - 1] += String.fromCharCode(v3[((v1 * 80) + v14)]);
                                                }
                                            }
                                        }
                                        v26 = 0;
                                        for (v76 = 0; v76 < 4; v76++) {
                                            if (v9[v76] > 0) {
                                                v26 += 1;
                                            }
                                        }
                                        v60.push(String("CACHE"));
                                        v60.push(String(v26));
                                        v54 = 0;
                                        for (v78 = 0; v78 < v26; v78++) {
                                            v75 = (-1);
                                            for (v76 = 0; v76 < 4; v76++) {
                                                if ((v9[v76] > 0) && (v7[v76] > v54)) {
                                                    if ((v75 < 0) || (v7[v76] < v7[v75])) {
                                                        v75 = v76;
                                                    }
                                                }
                                            }
                                            v54 = v7[v75];
                                            v60.push("");
                                            for (v14 = 0; v14 < v9[v75]; v14++) {
                                                v60[v60.length - 1] += String.fromCharCode(v10[((v75 * 80) + v14)]);
                                            }
                                            v60.push(String(v8[v75]));
                                        }
                                    } else {
                                        if (v45 == 9) {
                                            if (v44 < 0) {
                                                v60.push(String("MISS"));
                                            } else {
                                                v72 = 1;
                                                if (v53[0] != v53[1]) {
                                                    v72 = 0;
                                                } else {
                                                    for (v14 = 0; v14 < v53[0]; v14++) {
                                                        if (v52[v14] != v52[(80 + v14)]) {
                                                            v72 = 0;
                                                        }
                                                    }
                                                }
                                                v16 = 0;
                                                if (v53[1] == 1) {
                                                    v16 = 1;
                                                }
                                                for (v40 = 0; v40 < v41; v40++) {
                                                    if ((v0[v40] == 1) && (v40 != v44)) {
                                                        v19 = Math.min(v53[1], v63[v40]);
                                                        v36 = 1;
                                                        for (v14 = 0; v14 < v19; v14++) {
                                                            if (v52[(80 + v14)] != v64[((v40 * 80) + v14)]) {
                                                                v36 = 0;
                                                            }
                                                        }
                                                        if (v36 == 1) {
                                                            if (v53[1] == v63[v40]) {
                                                                v16 = 1;
                                                            } else {
                                                                if (v53[1] < v63[v40]) {
                                                                    if (v64[((v40 * 80) + v19)] == 47) {
                                                                        v16 = 1;
                                                                    }
                                                                } else {
                                                                    if (v52[(80 + v19)] == 47) {
                                                                        v16 = 1;
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                                if (v72 == 1) {
                                                    v60.push(String("NOOP"));
                                                    v60.push(String(v44));
                                                } else {
                                                    if (v16 == 1) {
                                                        v60.push(String("COLLISION"));
                                                    } else {
                                                        v63[v44] = v53[1];
                                                        for (v14 = 0; v14 < v53[1]; v14++) {
                                                            v64[((v44 * 80) + v14)] = v52[(80 + v14)];
                                                        }
                                                        v61[v44] = v49;
                                                        v13[v44] = 1;
                                                        v48 = 1;
                                                        v60.push(String("RENAMED"));
                                                        v60.push(String(v44));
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
        if (v48 == 1) {
            v42 = v49;
            for (v65 = 0; v65 < v41; v65++) {
                for (v62 = 0; v62 < v41; v62++) {
                    for (v29 = 0; v29 < v41; v29++) {
                        if ((v32[((v62 * 12) + v29)] == 1) && (v13[v29] == 1)) {
                            v13[v62] = 1;
                        }
                    }
                }
            }
            for (v40 = 0; v40 < v41; v40++) {
                if ((v0[v40] == 1) && (v13[v40] == 1) && (v31[v40] == 0)) {
                    v31[v40] = v42;
                }
            }
            for (v76 = 0; v76 < 4; v76++) {
                v9[v76] = 0;
            }
        }
    }
    return v60.join(" ");
}
