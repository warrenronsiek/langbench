export function solve(line) {
    const v67 = line.trim().split(/\s+/).map(Number);
    const v0 = [];
    let v1 = 0;
    let v2 = 0;
    let v3 = 0;
    let v5 = 0;
    let v7 = 0;
    let v8 = 0;
    let v9 = 0;
    let v10 = 0;
    let v11 = 0;
    let v13 = 0;
    let v14 = 0;
    let v15 = 0;
    let v23 = 0;
    let v24 = 0;
    let v32 = 0;
    let v55 = 0;
    let v56 = 0;
    let v61 = 0;
    let v66 = 0;
    const v60 = new Array(8).fill(0);
    const v58 = new Array(8).fill(0);
    const v47 = new Array(6).fill(0);
    const v45 = new Array(6).fill(0);
    const v48 = new Array(6).fill(0);
    const v65 = new Array(5).fill(0);
    const v63 = new Array(5).fill(0);
    const v4 = new Array(14).fill(0);
    const v39 = new Array(2048).fill(0);
    const v37 = new Array(2048).fill(0);
    const v36 = new Array(2).fill(0);
    const v17 = new Array(1024).fill(0);
    const v16 = new Array(1024).fill(0);
    v11 = v67[0];
    v61 = v67[1];
    v32 = v67[2];
    v8 = 3;
    v60.fill(0);
    v58.fill(0);
    v47.fill(0);
    v45.fill(0);
    v48.fill(0);
    v65.fill(0);
    v63.fill(0);
    v4.fill(0);
    v39.fill(0);
    v37.fill(0);
    v36.fill(0);
    v17.fill(0);
    v16.fill(0);
    for (let v59 = 0; v59 < v11; v59++) {
        v60[v59] = v67[v8];
        v58[v59] = v67[(v8 + 1)];
        v8 += 2;
    }
    v9 = 0;
    for (let v62 = 0; v62 < v61; v62++) {
        v7 = v67[v8];
        v8 += 1;
        if ((v62 == 0)) {
            v9 = v7;
        }
        for (let v46 = 0; v46 < v7; v46++) {
            if ((v62 == 0)) {
                v47[v46] = v67[v8];
                v45[v46] = v67[(v8 + 1)];
                v48[v46] = v67[(v8 + 2)];
            }
            v8 += 3;
        }
    }
    for (let v64 = 0; v64 < v32; v64++) {
        v65[v64] = v67[v8];
        v63[v64] = v67[(v8 + 1)];
        v8 += 2;
    }
    for (let v59 = 0; v59 < v11; v59++) {
        v13 = v60[v59];
        v10 = v58[v59];
        v5 = 2;
        v4[0] = v13;
        v4[1] = v10;
        for (let v46 = 0; v46 < v9; v46++) {
            if (((v13 < v47[v46]) && (v47[v46] < v10))) {
                v4[v5] = v47[v46];
                v5 += 1;
            }
            if (((v13 < v45[v46]) && (v45[v46] < v10))) {
                v4[v5] = v45[v46];
                v5 += 1;
            }
        }
        for (let v57 = 0; v57 < v5; v57++) {
            for (let v6 = 0; v6 < (v5 - 1); v6++) {
                if ((v4[v6] > v4[(v6 + 1)])) {
                    v66 = v4[v6];
                    v4[v6] = v4[(v6 + 1)];
                    v4[(v6 + 1)] = v66;
                }
            }
        }
        for (let v6 = 0; v6 < (v5 - 1); v6++) {
            v2 = v4[v6];
            v1 = v4[(v6 + 1)];
            if ((v2 < v1)) {
                v55 = 0;
                v14 = 0;
                for (let v46 = 0; v46 < v9; v46++) {
                    if ((!(v14 != 0) && (v47[v46] <= v2) && (v2 < v45[v46]))) {
                        v55 = v48[v46];
                        v14 = 1;
                    }
                }
                v56 = v36[0];
                v39[v56] = (v2 + v55);
                v37[v56] = (v1 + v55);
                v36[0] += 1;
                for (let v64 = 0; v64 < v32; v64++) {
                    v24 = Math.max(v2, (v65[v64] - v55));
                    v23 = Math.min(v1, (v63[v64] - v55));
                    if ((v24 < v23)) {
                        v56 = (1024 + v36[1]);
                        v39[v56] = v24;
                        v37[v56] = v23;
                        v36[1] += 1;
                    }
                }
            }
        }
    }
    for (let v31 = 0; v31 < 2; v31++) {
        v3 = (v31 * 1024);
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
