export function solve(line) {
    const v32 = [];
    const v53 = line.trim().split(/\s+/).map(Number);
    let v0 = 0;
    let v1 = 0;
    let v2 = 0;
    let v3 = 0;
    let v7 = 0;
    let v8 = 0;
    let v10 = 0;
    let v11 = 0;
    let v17 = 0;
    let v18 = 0;
    let v22 = 0;
    let v23 = 0;
    let v24 = 0;
    let v26 = 0;
    let v27 = 0;
    let v28 = 0;
    let v29 = 0;
    let v30 = 0;
    let v31 = 0;
    let v33 = 0;
    let v34 = 0;
    let v35 = 0;
    let v36 = 0;
    let v37 = 0;
    let v38 = 0;
    let v39 = 0;
    let v40 = 0;
    let v41 = 0;
    let v42 = 0;
    let v47 = 0;
    let v48 = 0;
    let v51 = 0;
    let v52 = 0;
    let v54 = 0;
    let v55 = 0;
    let v56 = 0;
    let v57 = 0;
    let v58 = 0;
    const v9 = Array(6).fill(0);
    const v25 = Array(6).fill(0);
    const v19 = Array(6).fill(0);
    const v20 = Array(96).fill(0);
    const v21 = Array(6).fill(0);
    const v5 = Array(6).fill(0);
    const v6 = Array(6).fill(0);
    const v4 = Array(6).fill(0);
    const v12 = Array(6).fill(0);
    const v16 = Array(6).fill(0);
    const v15 = Array(6).fill(0);
    const v50 = Array(32).fill(0);
    const v49 = Array(32).fill(0);
    const v45 = Array(6).fill(0);
    const v46 = Array(6).fill(0);
    const v44 = Array(6).fill(0);
    const v43 = Array(96).fill(0);
    v8 = v53[0];
    v30 = v53[1];
    for (v7 = 0; v7 < v8; v7++) {
        v25[v7] = v53[(2 + v7)];
    }
    v11 = (2 + v8);
    for (v31 = 0; v31 < v30; v31++) {
        v41 = v53[v11];
        v36 = v53[(v11 + 1)];
        v37 = (v11 + 2);
        v11 = (v37 + v36);
        v10 = 0;
        if (v41 == 0) {
            v7 = v53[v37];
            v9[v7] = 0;
            v25[v7] = v53[(v37 + 1)];
            v19[v7] = 0;
            v21[v7] += 1;
            v10 = (1 << v7);
            v32.push(String("W"));
            v32.push(String(v7));
            v32.push(String(v21[v7]));
        }
        else {
            if (v41 == 1) {
                v7 = v53[v37];
                v9[v7] = 1;
                v19[v7] = v53[(v37 + 1)];
                for (v52 = 0; v52 < v19[v7]; v52++) {
                    v20[((v7 * 16) + v52)] = v53[((v37 + 2) + v52)];
                }
                v21[v7] += 1;
                v10 = (1 << v7);
                v32.push(String("W"));
                v32.push(String(v7));
                v32.push(String(v21[v7]));
            }
            else {
                if (v41 == 2) {
                    v39 = v53[v37];
                }
                else {
                    if ((v41 == 3) || (v41 == 5)) {
                        v10 = 0;
                    }
                    else {
                        if (v41 == 4) {
                            v7 = v53[v37];
                            v32.push(String("C"));
                            if (v21[v7] == v53[(v37 + 1)]) {
                                v9[v7] = 0;
                                v25[v7] = v53[(v37 + 2)];
                                v19[v7] = 0;
                                v21[v7] += 1;
                                v10 = (1 << v7);
                                v32.push(String(1));
                            }
                            else {
                                v32.push(String(0));
                            }
                            v32.push(String(v21[v7]));
                        }
                        else {
                            if (v41 == 8) {
                                v35 = 0;
                                v22 = (-1);
                                for (v7 = 0; v7 < v8; v7++) {
                                    v45[v7] = v9[v7];
                                    v46[v7] = v25[v7];
                                    v44[v7] = v19[v7];
                                }
                                for (v47 = 0; v47 < 96; v47++) {
                                    v43[v47] = v20[v47];
                                }
                                v33 = v53[v37];
                                v34 = (v37 + 1);
                                for (v54 = 0; v54 < v33; v54++) {
                                    v55 = v53[v34];
                                    v7 = v53[(v34 + 1)];
                                    v18 = v53[(v34 + 2)];
                                    v56 = v53[(v34 + 3)];
                                    if ((v18 != (-1)) && (v18 != v21[v7])) {
                                        if (v22 == (-1)) {
                                            v22 = v54;
                                        }
                                    }
                                    v9[v7] = v55;
                                    if (v55 == 0) {
                                        v25[v7] = v53[(v34 + 4)];
                                        v19[v7] = 0;
                                    }
                                    else {
                                        v19[v7] = v56;
                                        for (v52 = 0; v52 < v56; v52++) {
                                            v20[((v7 * 16) + v52)] = v53[((v34 + 4) + v52)];
                                        }
                                    }
                                    v10 |= (1 << v7);
                                    v34 += (4 + v56);
                                }
                            }
                            else {
                                v32.push(String("U"));
                                v32.push(String(v41));
                            }
                        }
                    }
                }
            }
        }
        for (v7 = 0; v7 < v8; v7++) {
            v12[v7] = (1 << v7);
            if (v9[v7] == 1) {
                for (v52 = 0; v52 < v19[v7]; v52++) {
                    v51 = v20[((v7 * 16) + v52)];
                    if ((v51 >= 100) && (v51 < (100 + v8))) {
                        v12[v7] |= (1 << (v51 - 100));
                    }
                }
            }
        }
        for (v38 = 0; v38 < v8; v38++) {
            for (v7 = 0; v7 < v8; v7++) {
                if ((v12[v7] & (1 << v38)) != 0) {
                    v12[v7] |= v12[v38];
                }
            }
        }
        if ((v41 == 2) || (v41 == 8)) {
            for (v7 = 0; v7 < v8; v7++) {
                v15[v7] = 0;
                v16[v7] = 0;
                if (v9[v7] == 0) {
                    v15[v7] = 1;
                    v16[v7] = v25[v7];
                }
            }
            for (v17 = 0; v17 < v8; v17++) {
                for (v7 = 0; v7 < v8; v7++) {
                    if (v15[v7] != 0) {
                        continue;
                    }
                    v40 = 1;
                    for (v52 = 0; v52 < v19[v7]; v52++) {
                        v51 = v20[((v7 * 16) + v52)];
                        if ((v51 >= 100) && (v51 < (100 + v8))) {
                            if (v15[(v51 - 100)] == 0) {
                                v40 = 0;
                            }
                        }
                    }
                    if (v40 == 0) {
                        continue;
                    }
                    v48 = 0;
                    v27 = 0;
                    for (v52 = 0; v52 < v19[v7]; v52++) {
                        v51 = v20[((v7 * 16) + v52)];
                        if (v27 != 0) {
                            continue;
                        }
                        if (v51 < 100) {
                            v50[v48] = v51;
                            v49[v48] = 1;
                            v48 += 1;
                        }
                        else {
                            if (v51 < 200) {
                                v50[v48] = v16[(v51 - 100)];
                                v49[v48] = v15[(v51 - 100)];
                                v48 += 1;
                            }
                            else {
                                v2 = 2;
                                if ((v51 == 206) || (v51 == 210)) {
                                    v2 = 3;
                                }
                                if (v51 == 209) {
                                    v2 = 1;
                                }
                                if (v48 < v2) {
                                    v27 = 1;
                                    continue;
                                }
                                v24 = (v48 - v2);
                                v23 = v50[v24];
                                v42 = v50[((v24 + v2) - 1)];
                                v0 = 1;
                                for (v29 = 0; v29 < v2; v29++) {
                                    if ((v0 == 1) && (v49[(v24 + v29)] != 1)) {
                                        v0 = v49[(v24 + v29)];
                                    }
                                }
                                v1 = 0;
                                if (v0 == 1) {
                                    if (v51 == 200) {
                                        v1 = (v23 + v42);
                                    }
                                    else {
                                        if (v51 == 201) {
                                            v1 = (v23 - v42);
                                        }
                                        else {
                                            if (v51 == 202) {
                                                v1 = (v23 * v42);
                                            }
                                            else {
                                                if (v51 == 203) {
                                                    if (v42 == 0) {
                                                        v0 = 2;
                                                    }
                                                    else {
                                                        v1 = Math.trunc(v23 / v42);
                                                    }
                                                }
                                                else {
                                                    if (v51 == 204) {
                                                        v1 = Math.min(v23, v42);
                                                    }
                                                    else {
                                                        if (v51 == 205) {
                                                            v1 = Math.max(v23, v42);
                                                        }
                                                        else {
                                                            if (v51 == 206) {
                                                                if (v23 != 0) {
                                                                    v1 = v50[(v24 + 1)];
                                                                }
                                                                else {
                                                                    v1 = v42;
                                                                }
                                                            }
                                                            else {
                                                                if (v51 == 207) {
                                                                    if (v23 == v42) {
                                                                        v1 = 1;
                                                                    }
                                                                }
                                                                else {
                                                                    if (v51 == 208) {
                                                                        if (v23 < v42) {
                                                                            v1 = 1;
                                                                        }
                                                                    }
                                                                    else {
                                                                        if (v51 == 209) {
                                                                            v1 = v23;
                                                                            if (v23 < 0) {
                                                                                v1 = (-v23);
                                                                            }
                                                                        }
                                                                        else {
                                                                            if (v51 == 210) {
                                                                                v26 = Math.min(v50[(v24 + 1)], v42);
                                                                                v57 = Math.max(v50[(v24 + 1)], v42);
                                                                                v1 = Math.max(v26, Math.min(v57, v23));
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
                                    v1 = Math.max((-1000), Math.min(1000, v1));
                                }
                                v48 = (v24 + 1);
                                v50[v24] = v1;
                                v49[v24] = v0;
                            }
                        }
                    }
                    if ((v27 != 0) || (v48 != 1)) {
                        v15[v7] = 3;
                    }
                    else {
                        v15[v7] = v49[0];
                        v16[v7] = v50[0];
                    }
                }
            }
            for (v7 = 0; v7 < v8; v7++) {
                if (v15[v7] == 0) {
                    v15[v7] = 4;
                }
            }
        }
        if (v41 == 8) {
            v3 = (-1);
            for (v7 = 0; v7 < v8; v7++) {
                if (((v10 & (1 << v7)) != 0) && (v15[v7] != 1)) {
                    if (v3 == (-1)) {
                        v3 = v7;
                    }
                }
            }
            v32.push(String("P"));
            if (v22 != (-1)) {
                v35 = 1;
                v32.push(String(0));
                v32.push(String(1));
                v32.push(String(v22));
                v32.push(String(0));
            }
            else {
                if (v3 != (-1)) {
                    v35 = 1;
                    v32.push(String(0));
                    v32.push(String(2));
                    v32.push(String(v3));
                    v32.push(String(v15[v3]));
                }
                else {
                    v32.push(String(1));
                    v32.push(String(0));
                    v32.push(String(v10));
                    v32.push(String(0));
                    for (v7 = 0; v7 < v8; v7++) {
                        if ((v10 & (1 << v7)) != 0) {
                            v21[v7] += 1;
                        }
                    }
                }
            }
            if (v35 == 1) {
                for (v7 = 0; v7 < v8; v7++) {
                    v9[v7] = v45[v7];
                    v25[v7] = v46[v7];
                    v19[v7] = v44[v7];
                }
                for (v47 = 0; v47 < 96; v47++) {
                    v20[v47] = v43[v47];
                }
                v10 = 0;
            }
        }
        for (v7 = 0; v7 < v8; v7++) {
            v12[v7] = (1 << v7);
            if (v9[v7] == 1) {
                for (v52 = 0; v52 < v19[v7]; v52++) {
                    v51 = v20[((v7 * 16) + v52)];
                    if ((v51 >= 100) && (v51 < (100 + v8))) {
                        v12[v7] |= (1 << (v51 - 100));
                    }
                }
            }
        }
        for (v38 = 0; v38 < v8; v38++) {
            for (v7 = 0; v7 < v8; v7++) {
                if ((v12[v7] & (1 << v38)) != 0) {
                    v12[v7] |= v12[v38];
                }
            }
        }
        for (v7 = 0; v7 < v8; v7++) {
            if ((v12[v7] & v10) != 0) {
                v5[v7] = 0;
            }
        }
        if (v41 == 2) {
            v58 = v5[v39];
            v28 = 0;
            if (v58 == 0) {
                for (v7 = 0; v7 < v8; v7++) {
                    if ((v12[v39] & (1 << v7)) != 0) {
                        if (v5[v7] == 0) {
                            v28 += 1;
                            v5[v7] = 1;
                            v4[v7] = v15[v7];
                            v6[v7] = v16[v7];
                        }
                    }
                }
            }
            v32.push(String("E"));
            v32.push(String(v39));
            v32.push(String(v4[v39]));
            v32.push(String(v6[v39]));
            v32.push(String(v58));
            v32.push(String(v28));
        }
        else {
            if (v41 == 3) {
                v32.push(String("S"));
                v32.push(String(v8));
                for (v7 = 0; v7 < v8; v7++) {
                    v32.push(String(v21[v7]));
                    v32.push(String(v5[v7]));
                    if (v5[v7] != 0) {
                        v32.push(String(v4[v7]));
                        v32.push(String(v6[v7]));
                    }
                    else {
                        v32.push(String(0));
                        v32.push(String(0));
                    }
                }
            }
            else {
                if (v41 == 5) {
                    v32.push(String("A"));
                    v32.push(String(v8));
                    for (v7 = 0; v7 < v8; v7++) {
                        v32.push(String(v12[v7]));
                    }
                }
            }
        }
    }
    v32.push(String("F"));
    v32.push(String(v8));
    for (v7 = 0; v7 < v8; v7++) {
        v32.push(String(v9[v7]));
        v32.push(String(v19[v7]));
        v32.push(String(v21[v7]));
        v32.push(String(v5[v7]));
        if (v5[v7] != 0) {
            v32.push(String(v4[v7]));
            v32.push(String(v6[v7]));
        }
        else {
            v32.push(String(0));
            v32.push(String(0));
        }
        if (v9[v7] == 0) {
            v32.push(String(v25[v7]));
        }
        else {
            for (v52 = 0; v52 < v19[v7]; v52++) {
                v32.push(String(v20[((v7 * 16) + v52)]));
            }
        }
    }
    return v32.join(" ");
}
