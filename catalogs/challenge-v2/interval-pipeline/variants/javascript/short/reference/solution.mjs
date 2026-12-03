export function solve(line) {
    const v67 = line.trim().split(/\s+/).map(Number);
    const v0 = [];
    let v3 = 0;
    let v7 = 0;
    let v8 = 0;
    let v10 = 0;
    let v11 = 0;
    let v13 = 0;
    let v15 = 0;
    let v18 = 0;
    let v22 = 0;
    let v23 = 0;
    let v24 = 0;
    let v25 = 0;
    let v26 = 0;
    let v27 = 0;
    let v32 = 0;
    let v40 = 0;
    let v50 = 0;
    let v55 = 0;
    let v56 = 0;
    let v61 = 0;
    let v66 = 0;
    const v54 = new Array(2048).fill(0);
    const v51 = new Array(2048).fill(0);
    const v53 = new Array(2048).fill(0);
    const v21 = new Array(2048).fill(0);
    const v19 = new Array(2048).fill(0);
    const v20 = new Array(2048).fill(0);
    const v30 = new Array(2048).fill(0);
    const v28 = new Array(2048).fill(0);
    const v42 = new Array(2048).fill(0);
    const v41 = new Array(2048).fill(0);
    const v43 = new Array(4).fill(0);
    const v49 = new Array(24).fill(0);
    const v44 = new Array(24).fill(0);
    const v48 = new Array(24).fill(0);
    const v35 = new Array(5).fill(0);
    const v33 = new Array(5).fill(0);
    const v39 = new Array(16384).fill(0);
    const v37 = new Array(16384).fill(0);
    const v36 = new Array(2).fill(0);
    const v17 = new Array(8192).fill(0);
    const v16 = new Array(8192).fill(0);
    v11 = v67[0];
    v61 = v67[1];
    v32 = v67[2];
    v8 = 3;
    v54.fill(0);
    v51.fill(0);
    v53.fill(0);
    v21.fill(0);
    v19.fill(0);
    v20.fill(0);
    v30.fill(0);
    v28.fill(0);
    v42.fill(0);
    v41.fill(0);
    v43.fill(0);
    v49.fill(0);
    v44.fill(0);
    v48.fill(0);
    v35.fill(0);
    v33.fill(0);
    v39.fill(0);
    v37.fill(0);
    v36.fill(0);
    v17.fill(0);
    v16.fill(0);
    v50 = 0;
    for (let v12 = 0; v12 < v11; v12++) {
        v13 = v67[v8];
        v10 = v67[(v8 + 1)];
        v8 += 2;
        if ((v13 < v10)) {
            v54[v50] = v13;
            v51[v50] = v10;
            v50 += 1;
        }
    }
    for (let v62 = 0; v62 < v61; v62++) {
        v43[v62] = v67[v8];
        v8 += 1;
        for (let v46 = 0; v46 < v43[v62]; v46++) {
            v56 = ((v62 * 6) + v46);
            v49[v56] = v67[v8];
            v44[v56] = v67[(v8 + 1)];
            v48[v56] = v67[(v8 + 2)];
            v8 += 3;
        }
    }
    for (let v34 = 0; v34 < v32; v34++) {
        v35[v34] = v67[v8];
        v33[v34] = v67[(v8 + 1)];
        v8 += 2;
    }
    for (let v62 = 0; v62 < v61; v62++) {
        v18 = 0;
        for (let v52 = 0; v52 < v50; v52++) {
            v22 = v53[v52];
            v30[0] = v54[v52];
            v28[0] = v51[v52];
            v27 = 1;
            for (let v46 = 0; v46 < v43[v62]; v46++) {
                v56 = ((v62 * 6) + v46);
                v40 = 0;
                for (let v29 = 0; v29 < v27; v29++) {
                    v13 = v30[v29];
                    v10 = v28[v29];
                    v26 = Math.max(v13, (v49[v56] - v22));
                    v25 = Math.min(v10, (v44[v56] - v22));
                    if ((v26 < v25)) {
                        v21[v18] = v26;
                        v19[v18] = v25;
                        v20[v18] = (v22 + v48[v56]);
                        v18 += 1;
                        if ((v13 < v26)) {
                            v42[v40] = v13;
                            v41[v40] = v26;
                            v40 += 1;
                        }
                        if ((v25 < v10)) {
                            v42[v40] = v25;
                            v41[v40] = v10;
                            v40 += 1;
                        }
                    }
                    else {
                        v42[v40] = v13;
                        v41[v40] = v10;
                        v40 += 1;
                    }
                }
                v27 = v40;
                for (let v29 = 0; v29 < v27; v29++) {
                    v30[v29] = v42[v29];
                    v28[v29] = v41[v29];
                }
            }
            for (let v29 = 0; v29 < v27; v29++) {
                v21[v18] = v30[v29];
                v19[v18] = v28[v29];
                v20[v18] = v22;
                v18 += 1;
            }
        }
        v50 = v18;
        for (let v52 = 0; v52 < v50; v52++) {
            v54[v52] = v21[v52];
            v51[v52] = v19[v52];
            v53[v52] = v20[v52];
        }
    }
    for (let v52 = 0; v52 < v50; v52++) {
        v13 = v54[v52];
        v10 = v51[v52];
        v55 = v53[v52];
        v56 = v36[0];
        v39[v56] = (v13 + v55);
        v37[v56] = (v10 + v55);
        v36[0] += 1;
        for (let v34 = 0; v34 < v32; v34++) {
            v24 = Math.max(v13, (v35[v34] - v55));
            v23 = Math.min(v10, (v33[v34] - v55));
            if ((v24 < v23)) {
                v56 = (8192 + v36[1]);
                v39[v56] = v24;
                v37[v56] = v23;
                v36[1] += 1;
            }
        }
    }
    for (let v31 = 0; v31 < 2; v31++) {
        v3 = (v31 * 8192);
        v7 = v36[v31];
        for (let v57 = 0; v57 < v7; v57++) {
            for (let v38 = 0; v38 < (v7 - 1); v38++) {
                v56 = (v3 + v38);
                if (((v39[v56] > v39[(v56 + 1)]) || ((v39[v56] == v39[(v56 + 1)]) && (v37[v56] > v37[(v56 + 1)])))) {
                    v66 = v39[v56];
                    v39[v56] = v39[(v56 + 1)];
                    v39[(v56 + 1)] = v66;
                    v66 = v37[v56];
                    v37[v56] = v37[(v56 + 1)];
                    v37[(v56 + 1)] = v66;
                }
            }
        }
        v15 = 0;
        if ((v7 > 0)) {
            v13 = v39[v3];
            v10 = v37[v3];
            for (let v38 = 1; v38 < v7; v38++) {
                v56 = (v3 + v38);
                if ((v39[v56] <= v10)) {
                    v10 = Math.max(v10, v37[v56]);
                }
                else {
                    v17[v15] = v13;
                    v16[v15] = v10;
                    v15 += 1;
                    v13 = v39[v56];
                    v10 = v37[v56];
                }
            }
            v17[v15] = v13;
            v16[v15] = v10;
            v15 += 1;
        }
        v0.push(v15);
        for (let v38 = 0; v38 < v15; v38++) {
            v0.push(v17[v38]);
            v0.push(v16[v38]);
        }
    }
    return v0.join(' ');
}
