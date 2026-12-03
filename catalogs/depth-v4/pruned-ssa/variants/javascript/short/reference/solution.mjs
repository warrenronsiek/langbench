export function solve(line) {
    const v43 = [];
    const v62 = line.trim().split(/\s+/).map(Number);
    let v0 = 0;
    let v1 = 0;
    let v2 = 0;
    let v3 = 0;
    let v4 = 0;
    let v5 = 0;
    let v7 = 0;
    let v9 = 0;
    let v10 = 0;
    let v11 = 0;
    let v12 = 0;
    let v18 = 0;
    let v21 = 0;
    let v22 = 0;
    let v23 = 0;
    let v24 = 0;
    let v27 = 0;
    let v29 = 0;
    let v30 = 0;
    let v31 = 0;
    let v36 = 0;
    let v37 = 0;
    let v38 = 0;
    let v39 = 0;
    let v40 = 0;
    let v41 = 0;
    let v42 = 0;
    let v44 = 0;
    let v46 = 0;
    let v48 = 0;
    let v49 = 0;
    let v51 = 0;
    let v52 = 0;
    let v54 = 0;
    let v56 = 0;
    let v57 = 0;
    let v60 = 0;
    let v61 = 0;
    let v63 = 0;
    let v64 = 0;
    let v66 = 0;
    let v67 = 0;
    let v68 = 0;
    let v69 = 0;
    const v58 = Array(8).fill(0);
    const v59 = Array(16).fill(0);
    const v25 = Array(8).fill(0);
    const v13 = Array(24).fill(0);
    const v65 = Array(24).fill(0);
    const v50 = Array(8).fill(0);
    const v14 = Array(8).fill(0);
    const v19 = Array(8).fill(0);
    const v20 = Array(8).fill(0);
    const v35 = Array(8).fill(0);
    const v34 = Array(8).fill(0);
    const v32 = Array(8).fill(0);
    const v33 = Array(8).fill(0);
    const v47 = Array(32).fill(0);
    const v45 = Array(32).fill(0);
    const v17 = Array(32).fill(0);
    const v8 = Array(4).fill(0);
    const v26 = Array(24).fill(0);
    const v53 = Array(96).fill(0);
    const v70 = Array(8).fill(0);
    const v55 = Array(512).fill(0);
    const v28 = Array(512).fill(0);
    const v6 = Array(1024).fill(0);
    v38 = v62[0];
    v2 = v62[1];
    v68 = v62[2];
    v9 = 3;
    for (v1 = 0; v1 < v2; v1++) {
        v58[v1] = v62[v9];
        v9 += 1;
        for (v57 = 0; v57 < v58[v1]; v57++) {
            v59[((v1 * 2) + v57)] = v62[v9];
            v9 += 1;
        }
        v25[v1] = v62[v9];
        v9 += 1;
        for (v22 = 0; v22 < v25[v1]; v22++) {
            v11 = v62[v9];
            v64 = v62[(v9 + 1)];
            v9 += 2;
            v13[((v1 * 3) + v22)] = v11;
            v65[((v1 * 3) + v22)] = v64;
            v35[v1] = (v35[v1] | (v64 & (~v34[v1])));
            if (v11 >= 0) {
                v34[v1] = (v34[v1] | (1 << v11));
            }
        }
    }
    v50[0] = 1;
    for (v29 = 0; v29 < v2; v29++) {
        for (v1 = 0; v1 < v2; v1++) {
            if (v50[v1] == 1) {
                for (v57 = 0; v57 < v58[v1]; v57++) {
                    v50[v59[((v1 * 2) + v57)]] = 1;
                }
            }
        }
    }
    v51 = 0;
    for (v1 = 0; v1 < v2; v1++) {
        if (v50[v1] == 1) {
            v51 = (v51 | (1 << v1));
        }
    }
    for (v1 = 0; v1 < v2; v1++) {
        v14[v1] = v51;
        if (v50[v1] == 0) {
            v14[v1] = 0;
        }
    }
    v14[0] = 1;
    v4 = 1;
    while (v4 == 1) {
        v4 = 0;
        for (v1 = 1; v1 < v2; v1++) {
            if (v50[v1] == 1) {
                v27 = v51;
                for (v48 = 0; v48 < v2; v48++) {
                    if (v50[v48] == 1) {
                        for (v57 = 0; v57 < v58[v48]; v57++) {
                            if (v59[((v48 * 2) + v57)] == v1) {
                                v27 = (v27 & v14[v48]);
                            }
                        }
                    }
                }
                v63 = (v27 | (1 << v1));
                if (v63 != v14[v1]) {
                    v14[v1] = v63;
                    v4 = 1;
                }
            }
        }
    }
    for (v1 = 0; v1 < v2; v1++) {
        v20[v1] = (-2);
        if (v50[v1] == 1) {
            v20[v1] = (-1);
            for (v3 = 0; v3 < v2; v3++) {
                if ((v3 != v1) && ((v14[v1] & (1 << v3)) != 0)) {
                    v10 = 1;
                    for (v40 = 0; v40 < v2; v40++) {
                        if ((v40 != v1) && (v40 != v3) && ((v14[v1] & (1 << v40)) != 0) && ((v14[v40] & (1 << v3)) != 0)) {
                            v10 = 0;
                        }
                    }
                    if (v10 == 1) {
                        v20[v1] = v3;
                    }
                }
            }
            for (v61 = 0; v61 < v2; v61++) {
                if ((v50[v61] == 1) && ((v61 == v1) || ((v14[v61] & (1 << v1)) == 0))) {
                    for (v48 = 0; v48 < v2; v48++) {
                        if ((v50[v48] == 1) && ((v14[v48] & (1 << v1)) != 0)) {
                            for (v57 = 0; v57 < v58[v48]; v57++) {
                                if (v59[((v48 * 2) + v57)] == v61) {
                                    v19[v1] = (v19[v1] | (1 << v61));
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    v4 = 1;
    while (v4 == 1) {
        v4 = 0;
        for (v1 = 0; v1 < v2; v1++) {
            if (v50[v1] == 1) {
                v42 = 0;
                for (v57 = 0; v57 < v58[v1]; v57++) {
                    v42 = (v42 | v32[v59[((v1 * 2) + v57)]]);
                }
                v21 = (v35[v1] | (v42 & (~v34[v1])));
                if ((v21 != v32[v1]) || (v42 != v33[v1])) {
                    v4 = 1;
                    v32[v1] = v21;
                    v33[v1] = v42;
                }
            }
        }
    }
    v43.push(String(v2));
    v43.push(String(v51));
    for (v1 = 0; v1 < v2; v1++) {
        v43.push(String(v1));
        v43.push(String(v20[v1]));
        v43.push(String(v14[v1]));
        v43.push(String(v19[v1]));
        v43.push(String(v32[v1]));
        v43.push(String(v33[v1]));
    }
    if (v38 == 0) {
        return v43.join(" ");
    }
    for (v54 = 0; v54 < 512; v54++) {
        v55[v54] = v54;
    }
    for (v67 = 0; v67 < v68; v67++) {
        v12 = 1;
        for (v1 = 0; v1 < v2; v1++) {
            if ((v50[v1] == 1) && ((v34[v1] & (1 << v67)) != 0)) {
                v12 = (v12 | (1 << v1));
            }
        }
        v4 = 1;
        while (v4 == 1) {
            v4 = 0;
            for (v1 = 0; v1 < v2; v1++) {
                if ((v12 & (1 << v1)) != 0) {
                    for (v61 = 0; v61 < v2; v61++) {
                        v0 = ((v61 * 4) + v67);
                        if (((v19[v1] & (1 << v61)) != 0) && ((v32[v61] & (1 << v67)) != 0) && (v47[v0] == 0)) {
                            v47[v0] = 1;
                            v12 = (v12 | (1 << v61));
                            v4 = 1;
                        }
                    }
                }
            }
        }
    }
    v1 = 0;
    while (v1 >= 0) {
        if (v70[v1] == 0) {
            v70[v1] = 1;
            for (v67 = 0; v67 < v68; v67++) {
                v0 = ((v1 * 4) + v67);
                v66 = (v67 * 128);
                if (v20[v1] >= 0) {
                    v66 = v17[((v20[v1] * 4) + v67)];
                }
                if (v47[v0] == 1) {
                    v8[v67] += 1;
                    v66 = ((v67 * 128) + v8[v67]);
                    v45[v0] = v66;
                    v28[v66] = 1;
                }
                v17[v0] = v66;
            }
            for (v22 = 0; v22 < v25[v1]; v22++) {
                v24 = ((v1 * 3) + v22);
                for (v67 = 0; v67 < v68; v67++) {
                    v53[((v24 * 4) + v67)] = v17[((v1 * 4) + v67)];
                }
                v11 = v13[v24];
                v26[v24] = (-1);
                if (v11 >= 0) {
                    v8[v11] += 1;
                    v66 = ((v11 * 128) + v8[v11]);
                    v26[v24] = v66;
                    v17[((v1 * 4) + v11)] = v66;
                }
            }
        }
        v5 = (-1);
        for (v3 = 0; v3 < v2; v3++) {
            if ((v20[v3] == v1) && (v70[v3] == 0) && (v5 == (-1))) {
                v5 = v3;
            }
        }
        if (v5 >= 0) {
            v1 = v5;
        }
        else {
            v1 = v20[v1];
        }
    }
    v7 = 0;
    for (v1 = 0; v1 < v2; v1++) {
        if (v50[v1] == 1) {
            for (v22 = 0; v22 < v25[v1]; v22++) {
                v24 = ((v1 * 3) + v22);
                v11 = v13[v24];
                if (v11 >= 0) {
                    if (v65[v24] == (1 << v11)) {
                        v7 += 1;
                        v55[v26[v24]] = v53[((v24 * 4) + v11)];
                    }
                }
            }
        }
    }
    for (v29 = 0; v29 < 32; v29++) {
        for (v54 = 0; v54 < 512; v54++) {
            v55[v54] = v55[v55[v54]];
        }
    }
    v4 = 1;
    while (v4 == 1) {
        v4 = 0;
        for (v0 = 0; v0 < 1024; v0++) {
            v6[v0] = 0;
        }
        for (v1 = 0; v1 < v2; v1++) {
            for (v67 = 0; v67 < v68; v67++) {
                v0 = ((v1 * 4) + v67);
                v69 = v45[v0];
                if ((v47[v0] == 1) && (v55[v69] == v69)) {
                    v6[((v0 * 32) + v0)] = 1;
                    for (v48 = 0; v48 < v2; v48++) {
                        if (v50[v48] == 1) {
                            for (v57 = 0; v57 < v58[v48]; v57++) {
                                if (v59[((v48 * 2) + v57)] == v1) {
                                    v66 = v17[((v48 * 4) + v67)];
                                    v66 = v55[v66];
                                    for (v40 = 0; v40 < v2; v40++) {
                                        v41 = ((v40 * 4) + v67);
                                        if ((v47[v41] == 1) && (v45[v41] == v66) && (v55[v66] == v66)) {
                                            v6[((v0 * 32) + v41)] = 1;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        for (v46 = 0; v46 < 32; v46++) {
            for (v31 = 0; v31 < 32; v31++) {
                if (v6[((v31 * 32) + v46)] == 1) {
                    for (v56 = 0; v56 < 32; v56++) {
                        if (v6[((v46 * 32) + v56)] == 1) {
                            v6[((v31 * 32) + v56)] = 1;
                        }
                    }
                }
            }
        }
        for (v1 = 0; v1 < v2; v1++) {
            for (v67 = 0; v67 < v68; v67++) {
                v0 = ((v1 * 4) + v67);
                v69 = v45[v0];
                if ((v47[v0] == 1) && (v55[v69] == v69)) {
                    v18 = (-1);
                    v39 = 0;
                    for (v36 = 0; v36 < v2; v36++) {
                        v37 = ((v36 * 4) + v67);
                        if ((v6[((v0 * 32) + v37)] == 1) && (v6[((v37 * 32) + v0)] == 1)) {
                            for (v48 = 0; v48 < v2; v48++) {
                                if (v50[v48] == 1) {
                                    for (v57 = 0; v57 < v58[v48]; v57++) {
                                        if (v59[((v48 * 2) + v57)] == v36) {
                                            v66 = v55[v17[((v48 * 4) + v67)]];
                                            v23 = 0;
                                            for (v40 = 0; v40 < v2; v40++) {
                                                v41 = ((v40 * 4) + v67);
                                                if ((v47[v41] == 1) && (v45[v41] == v66) && (v6[((v0 * 32) + v41)] == 1) && (v6[((v41 * 32) + v0)] == 1)) {
                                                    v23 = 1;
                                                }
                                            }
                                            if (v23 == 0) {
                                                if (v18 == (-1)) {
                                                    v18 = v66;
                                                }
                                                else {
                                                    if (v18 != v66) {
                                                        v39 = 1;
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                    if ((v18 >= 0) && (v39 == 0)) {
                        for (v36 = 0; v36 < v2; v36++) {
                            v37 = ((v36 * 4) + v67);
                            if ((v6[((v0 * 32) + v37)] == 1) && (v6[((v37 * 32) + v0)] == 1)) {
                                v55[v45[v37]] = v18;
                            }
                        }
                        v4 = 1;
                    }
                }
            }
        }
        for (v29 = 0; v29 < 32; v29++) {
            for (v54 = 0; v54 < 512; v54++) {
                v55[v54] = v55[v55[v54]];
            }
        }
    }
    v44 = 0;
    v60 = 0;
    for (v0 = 0; v0 < 32; v0++) {
        if (v47[v0] == 1) {
            v44 += 1;
            if (v55[v45[v0]] == v45[v0]) {
                v60 += 1;
            }
        }
    }
    v43.push(String(777));
    v43.push(String(v44));
    for (v1 = 0; v1 < v2; v1++) {
        for (v67 = 0; v67 < v68; v67++) {
            v0 = ((v1 * 4) + v67);
            if (v47[v0] == 1) {
                v43.push(String(v1));
                v43.push(String(v67));
                v43.push(String(v45[v0]));
                v43.push(String(v55[v45[v0]]));
            }
        }
    }
    v43.push(String(v7));
    for (v1 = 0; v1 < v2; v1++) {
        if (v50[v1] == 1) {
            for (v22 = 0; v22 < v25[v1]; v22++) {
                v24 = ((v1 * 3) + v22);
                v11 = v13[v24];
                if (v11 >= 0) {
                    if (v65[v24] == (1 << v11)) {
                        v43.push(String(v1));
                        v43.push(String(v22));
                        v43.push(String(v26[v24]));
                        v43.push(String(v55[v26[v24]]));
                    }
                }
            }
        }
    }
    v43.push(String(v60));
    for (v1 = 0; v1 < v2; v1++) {
        for (v67 = 0; v67 < v68; v67++) {
            v0 = ((v1 * 4) + v67);
            v69 = v45[v0];
            if ((v47[v0] == 1) && (v55[v69] == v69)) {
                v49 = 0;
                for (v48 = 0; v48 < v2; v48++) {
                    if (v50[v48] == 1) {
                        for (v57 = 0; v57 < v58[v48]; v57++) {
                            if (v59[((v48 * 2) + v57)] == v1) {
                                v49 += 1;
                            }
                        }
                    }
                }
                v43.push(String(v1));
                v43.push(String(v67));
                v43.push(String(v69));
                v43.push(String(v49));
                for (v48 = 0; v48 < v2; v48++) {
                    if (v50[v48] == 1) {
                        for (v57 = 0; v57 < v58[v48]; v57++) {
                            if (v59[((v48 * 2) + v57)] == v1) {
                                v43.push(String(v48));
                                v43.push(String(v57));
                                v43.push(String(v55[v17[((v48 * 4) + v67)]]));
                            }
                        }
                    }
                }
            }
        }
    }
    v30 = 0;
    for (v1 = 0; v1 < v2; v1++) {
        if (v50[v1] == 1) {
            v30 += v25[v1];
        }
    }
    v43.push(String(v30));
    for (v1 = 0; v1 < v2; v1++) {
        if (v50[v1] == 1) {
            for (v22 = 0; v22 < v25[v1]; v22++) {
                v24 = ((v1 * 3) + v22);
                v52 = 0;
                for (v67 = 0; v67 < v68; v67++) {
                    if ((v65[v24] & (1 << v67)) != 0) {
                        v52 += 1;
                    }
                }
                v43.push(String(v1));
                v43.push(String(v22));
                v43.push(String(v26[v24]));
                v43.push(String(v52));
                for (v67 = 0; v67 < v68; v67++) {
                    if ((v65[v24] & (1 << v67)) != 0) {
                        v43.push(String(v67));
                        v43.push(String(v55[v53[((v24 * 4) + v67)]]));
                    }
                }
            }
        }
    }
    v43.push(String(888));
    for (v67 = 0; v67 < v68; v67++) {
        v43.push(String(v8[v67]));
    }
    return v43.join(" ");
}
