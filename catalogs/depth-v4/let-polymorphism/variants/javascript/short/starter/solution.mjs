export function solve(line) {
    const v58 = [];
    const v73 = line.trim().split(/\s+/).map(Number);
    let v0 = 0;
    let v1 = 0;
    let v3 = 0;
    let v4 = 0;
    let v5 = 0;
    let v10 = 0;
    let v11 = 0;
    let v12 = 0;
    let v13 = 0;
    let v14 = 0;
    let v15 = 0;
    let v16 = 0;
    let v17 = 0;
    let v21 = 0;
    let v22 = 0;
    let v23 = 0;
    let v24 = 0;
    let v25 = 0;
    let v28 = 0;
    let v30 = 0;
    let v32 = 0;
    let v33 = 0;
    let v34 = 0;
    let v35 = 0;
    let v36 = 0;
    let v43 = 0;
    let v44 = 0;
    let v45 = 0;
    let v46 = 0;
    let v47 = 0;
    let v48 = 0;
    let v49 = 0;
    let v51 = 0;
    let v59 = 0;
    let v60 = 0;
    let v61 = 0;
    let v62 = 0;
    let v63 = 0;
    let v64 = 0;
    let v65 = 0;
    let v66 = 0;
    let v67 = 0;
    let v69 = 0;
    let v70 = 0;
    let v71 = 0;
    let v72 = 0;
    let v74 = 0;
    let v75 = 0;
    let v81 = 0;
    let v83 = 0;
    const v52 = Array(48).fill(0);
    const v54 = Array(48).fill(0);
    const v53 = Array(48).fill(0);
    const v55 = Array(48).fill(0);
    const v50 = Array(48).fill(0);
    const v57 = Array(48).fill(0);
    const v56 = Array(48).fill(0);
    const v76 = Array(131072).fill(0);
    const v77 = Array(131072).fill(0);
    const v80 = Array(131072).fill(0);
    const v79 = Array(131072).fill(0);
    const v78 = Array(131072).fill(0);
    const v82 = Array(131072).fill(0);
    const v18 = Array(131072).fill(0);
    const v84 = Array(131072).fill(0);
    const v85 = Array(131072).fill(0);
    const v68 = Array(131072).fill(0);
    const v19 = Array(131072).fill(0);
    const v20 = Array(131072).fill(0);
    const v39 = Array(64).fill(0);
    const v40 = Array(64).fill(0);
    const v38 = Array(64).fill(0);
    const v41 = Array(64).fill(0);
    const v37 = Array(64).fill(0);
    const v42 = Array(64).fill(0);
    const v29 = Array(128).fill(0);
    const v31 = Array(128).fill(0);
    const v6 = Array(131072).fill(0);
    const v7 = Array(131072).fill(0);
    const v9 = Array(131072).fill(0);
    const v8 = Array(131072).fill(0);
    const v2 = Array(32768).fill(0);
    v49 = v73[0];
    for (v51 = 0; v51 < v49; v51++) {
        v52[v51] = v73[(1 + (v51 * 5))];
        v54[v51] = v73[(2 + (v51 * 5))];
        v53[v51] = v73[(3 + (v51 * 5))];
        v55[v51] = v73[(4 + (v51 * 5))];
        v50[v51] = v73[(5 + (v51 * 5))];
        v57[v51] = 0;
        if ((v52[v51] < 5) || (v52[v51] == 18)) {
            v57[v51] = 1;
        }
        else {
            if ((v52[v51] == 6) || (v52[v51] == 19)) {
                if ((v57[v53[v51]] == 1) && (v57[v55[v51]] == 1)) {
                    v57[v51] = 1;
                }
            }
        }
    }
    for (v75 = 0; v75 < 3; v75++) {
        v76[v75] = (v75 + 1);
        v79[v75] = v75;
    }
    v74 = 3;
    v48 = 0;
    v28 = 0;
    v36 = 1;
    v39[0] = (v49 - 1);
    v32 = 0;
    while ((v36 > 0) && (v32 == 0)) {
        v43 = (v36 - 1);
        v24 = v39[v43];
        v22 = v52[v24];
        v23 = v38[v43];
        v61 = v40[v43];
        v64 = 0;
        v33 = 0;
        v12 = (-1);
        v11 = v23;
        v83 = 0;
        if (v61 == 0) {
            v41[v43] = v28;
            if (v22 < 3) {
                v64 = v22;
                v33 = 1;
            }
            else {
                if (v22 == 3) {
                    v71 = (-1);
                    for (v30 = 0; v30 < v28; v30++) {
                        if (v29[v30] == v54[v24]) {
                            v71 = v31[v30];
                        }
                    }
                    if (v71 == (-1)) {
                        v32 = 1;
                    }
                    else {
                        v48 += 1;
                        v17 = 1;
                        v19[0] = v71;
                        v20[0] = 0;
                        while (v17 > 0) {
                            v21 = (v17 - 1);
                            v15 = v19[v21];
                            while (v79[v15] != v15) {
                                v15 = v79[v15];
                            }
                            v19[v21] = v15;
                            if (v82[v15] == v48) {
                                v17 -= 1;
                                continue;
                            }
                            v16 = v76[v15];
                            if (v16 <= 3) {
                                v63 = v15;
                                if ((v16 == 0) && (v78[v15] == (-1))) {
                                    v63 = v74;
                                    v74 += 1;
                                    v79[v63] = v63;
                                    v78[v63] = v23;
                                }
                                v18[v15] = v63;
                                v82[v15] = v48;
                                v17 -= 1;
                            }
                            else {
                                if (v20[v21] == 0) {
                                    v20[v21] = 1;
                                    v13 = v77[v15];
                                    while (v79[v13] != v13) {
                                        v13 = v79[v13];
                                    }
                                    v19[v17] = v13;
                                    v20[v17] = 0;
                                    v17 += 1;
                                }
                                else {
                                    if ((v20[v21] == 1) && ((v16 == 4) || (v16 == 5))) {
                                        v20[v21] = 2;
                                        v13 = v80[v15];
                                        while (v79[v13] != v13) {
                                            v13 = v79[v13];
                                        }
                                        v19[v17] = v13;
                                        v20[v17] = 0;
                                        v17 += 1;
                                    }
                                    else {
                                        v63 = v74;
                                        v74 += 1;
                                        v76[v63] = v16;
                                        v79[v63] = v63;
                                        v13 = v77[v15];
                                        while (v79[v13] != v13) {
                                            v13 = v79[v13];
                                        }
                                        v77[v63] = v18[v13];
                                        if ((v16 == 4) || (v16 == 5)) {
                                            v13 = v80[v15];
                                            while (v79[v13] != v13) {
                                                v13 = v79[v13];
                                            }
                                            v80[v63] = v18[v13];
                                        }
                                        v18[v15] = v63;
                                        v82[v15] = v48;
                                        v17 -= 1;
                                    }
                                }
                            }
                        }
                        while (v79[v71] != v71) {
                            v71 = v79[v71];
                        }
                        v64 = v18[v71];
                    }
                    v33 = 1;
                }
                else {
                    if (v22 == 18) {
                        v25 = v74;
                        v74 += 1;
                        v79[v25] = v25;
                        v78[v25] = v23;
                        v64 = v74;
                        v74 += 1;
                        v79[v64] = v64;
                        v76[v64] = 7;
                        v77[v64] = v25;
                        v33 = 1;
                    }
                    else {
                        if ((v22 == 14) || (v22 == 15)) {
                            v32 = 1;
                            v33 = 1;
                        }
                        else {
                            v40[v43] = 1;
                            v12 = v53[v24];
                            if (v22 == 4) {
                                v60 = v74;
                                v74 += 1;
                                v79[v60] = v60;
                                v78[v60] = v23;
                                v37[v43] = v60;
                                v29[v28] = v54[v24];
                                v31[v28] = v60;
                                v28 += 1;
                            }
                        }
                    }
                }
            }
        }
        else {
            if (v61 == 1) {
                v46 = v56[v53[v24]];
                if (v22 == 4) {
                    v64 = v74;
                    v74 += 1;
                    v79[v64] = v64;
                    v76[v64] = 4;
                    v77[v64] = v37[v43];
                    v80[v64] = v46;
                    v28 = v41[v43];
                    v33 = 1;
                }
                else {
                    if ((v22 == 13) || (v22 == 14)) {
                        if (v22 == 14) {
                            v0 = 0;
                        }
                        v29[v28] = v54[v24];
                        v31[v28] = v46;
                        v28 += 1;
                        v40[v43] = 2;
                        v12 = v55[v24];
                    }
                    else {
                        if (v22 == 15) {
                            v32 = 1;
                        }
                        else {
                            if ((v22 == 7) || (v22 == 8)) {
                                v34 = v74;
                                v74 += 1;
                                v79[v34] = v34;
                                v78[v34] = v23;
                                v69 = v74;
                                v74 += 1;
                                v79[v69] = v69;
                                v78[v69] = v23;
                                v59 = v74;
                                v74 += 1;
                                v79[v59] = v59;
                                v76[v59] = 5;
                                v77[v59] = v34;
                                v80[v59] = v69;
                                v84[0] = v46;
                                v85[0] = v59;
                                v83 = 1;
                                v64 = v34;
                                if (v22 == 8) {
                                    v64 = v69;
                                }
                                v33 = 1;
                            }
                            else {
                                if (v22 == 10) {
                                    v64 = v74;
                                    v74 += 1;
                                    v79[v64] = v64;
                                    v76[v64] = 6;
                                    v77[v64] = v46;
                                    v33 = 1;
                                }
                                else {
                                    if ((v22 == 11) || (v22 == 20)) {
                                        v64 = v74;
                                        v74 += 1;
                                        v79[v64] = v64;
                                        v78[v64] = v23;
                                        v14 = v74;
                                        v74 += 1;
                                        v79[v14] = v14;
                                        v76[v14] = 6;
                                        if (v22 == 20) {
                                            v76[v14] = 7;
                                        }
                                        v77[v14] = v64;
                                        v84[0] = v46;
                                        v85[0] = v14;
                                        v83 = 1;
                                        v33 = 1;
                                    }
                                    else {
                                        v37[v43] = v46;
                                        v40[v43] = 2;
                                        v12 = v55[v24];
                                        if (v22 == 9) {
                                            v84[0] = v46;
                                            v85[0] = 1;
                                            v83 = 1;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
            else {
                if (v61 == 2) {
                    v46 = v37[v43];
                    v65 = v56[v55[v24]];
                    if ((v22 == 13) || (v22 == 14)) {
                        v64 = v65;
                        v28 = v41[v43];
                        v33 = 1;
                    }
                    else {
                        if (v22 == 15) {
                            v32 = 1;
                        }
                        else {
                            if (v22 == 9) {
                                v42[v43] = v65;
                                v40[v43] = 3;
                                v12 = v50[v24];
                            }
                            else {
                                if (v22 == 5) {
                                    v64 = v74;
                                    v74 += 1;
                                    v79[v64] = v64;
                                    v78[v64] = v23;
                                    v44 = v74;
                                    v74 += 1;
                                    v79[v44] = v44;
                                    v76[v44] = 4;
                                    v77[v44] = v65;
                                    v80[v44] = v64;
                                    v84[0] = v46;
                                    v85[0] = v44;
                                    v83 = 1;
                                    v33 = 1;
                                }
                                else {
                                    if (v22 == 6) {
                                        v64 = v74;
                                        v74 += 1;
                                        v79[v64] = v64;
                                        v76[v64] = 5;
                                        v77[v64] = v46;
                                        v80[v64] = v65;
                                        v33 = 1;
                                    }
                                    else {
                                        if (v22 == 12) {
                                            v62 = v74;
                                            v74 += 1;
                                            v79[v62] = v62;
                                            v76[v62] = 6;
                                            v77[v62] = v65;
                                            v84[0] = v46;
                                            v85[0] = v62;
                                            v83 = 1;
                                            v64 = 2;
                                            v33 = 1;
                                        }
                                        else {
                                            if ((v22 == 16) || (v22 == 17)) {
                                                v84[0] = v46;
                                                v85[0] = 0;
                                                v84[1] = v65;
                                                v85[1] = 0;
                                                v83 = 2;
                                                v64 = 0;
                                                if (v22 == 17) {
                                                    v64 = 1;
                                                }
                                                v33 = 1;
                                            }
                                            else {
                                                if (v22 == 19) {
                                                    v47 = v74;
                                                    v74 += 1;
                                                    v79[v47] = v47;
                                                    v76[v47] = 7;
                                                    v77[v47] = v46;
                                                    v84[0] = v65;
                                                    v85[0] = v47;
                                                    v83 = 1;
                                                    v64 = v65;
                                                    v33 = 1;
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                else {
                    if (v61 == 3) {
                        if (v22 == 15) {
                            v32 = 1;
                        }
                        else {
                            v64 = v56[v50[v24]];
                            v84[0] = v42[v43];
                            v85[0] = v64;
                            v83 = 1;
                            v33 = 1;
                        }
                    }
                    else {
                        if (v61 == 4) {
                            v64 = v56[v50[v24]];
                            v28 = v41[v43];
                            v33 = 1;
                        }
                    }
                }
            }
        }
        while ((v83 > 0) && (v32 == 0)) {
            v83 -= 1;
            v35 = v84[v83];
            v70 = v85[v83];
            while (v79[v35] != v35) {
                v35 = v79[v35];
            }
            while (v79[v70] != v70) {
                v70 = v79[v70];
            }
            if (v35 == v70) {
                continue;
            }
            if ((v76[v35] != 0) && (v76[v70] == 0)) {
                v72 = v35;
                v35 = v70;
                v70 = v72;
            }
            if (v76[v35] == 0) {
                v67 = 1;
                v68[0] = v70;
                v48 += 1;
                while ((v67 > 0) && (v32 == 0)) {
                    v67 -= 1;
                    v45 = v68[v67];
                    while (v79[v45] != v45) {
                        v45 = v79[v45];
                    }
                    if (v45 == v35) {
                        v32 = 1;
                    }
                    else {
                        if (v82[v45] != v48) {
                            v82[v45] = v48;
                            if (v76[v45] == 0) {
                                v78[v45] = Math.min(v78[v45], v78[v35]);
                            }
                            else {
                                if (v76[v45] >= 4) {
                                    v68[v67] = v77[v45];
                                    v67 += 1;
                                    if ((v76[v45] == 4) || (v76[v45] == 5)) {
                                        v68[v67] = v80[v45];
                                        v67 += 1;
                                    }
                                }
                            }
                        }
                    }
                }
                if (v32 == 0) {
                    v79[v35] = v70;
                }
            }
            else {
                if (v76[v35] != v76[v70]) {
                    v32 = 1;
                }
                else {
                    if (v76[v35] >= 4) {
                        v84[v83] = v77[v35];
                        v85[v83] = v77[v70];
                        v83 += 1;
                        if ((v76[v35] == 4) || (v76[v35] == 5)) {
                            v84[v83] = v80[v35];
                            v85[v83] = v80[v70];
                            v83 += 1;
                        }
                    }
                }
            }
        }
        if (v33 == 1) {
            v56[v24] = v64;
            v36 -= 1;
        }
        else {
            if (v12 != (-1)) {
                v39[v36] = v12;
                v40[v36] = 0;
                v38[v36] = v11;
                v36 += 1;
            }
        }
    }
    if (v32 == 1) {
        v58.push(String("E"));
    }
    else {
        v3 = 0;
        v81 = 0;
        v48 += 1;
        v17 = 1;
        v19[0] = v56[(v49 - 1)];
        v20[0] = 0;
        while (v17 > 0) {
            v21 = (v17 - 1);
            v15 = v19[v21];
            while (v79[v15] != v15) {
                v15 = v79[v15];
            }
            v19[v21] = v15;
            v16 = v76[v15];
            if (v82[v15] == v48) {
                v17 -= 1;
                continue;
            }
            if ((v16 >= 4) && (v20[v21] == 0)) {
                v20[v21] = 1;
                v19[v17] = v77[v15];
                v20[v17] = 0;
                v17 += 1;
            }
            else {
                if (((v16 == 4) || (v16 == 5)) && (v20[v21] == 1)) {
                    v20[v21] = 2;
                    v19[v17] = v80[v15];
                    v20[v17] = 0;
                    v17 += 1;
                }
                else {
                    v4 = (-1);
                    v10 = (-1);
                    if (v16 == 0) {
                        v4 = v81;
                        v81 += 1;
                    }
                    else {
                        if (v16 >= 4) {
                            v13 = v77[v15];
                            while (v79[v13] != v13) {
                                v13 = v79[v13];
                            }
                            v4 = v18[v13];
                            if ((v16 == 4) || (v16 == 5)) {
                                v13 = v80[v15];
                                while (v79[v13] != v13) {
                                    v13 = v79[v13];
                                }
                                v10 = v18[v13];
                            }
                        }
                    }
                    v1 = ((((v16 * 1000003) + ((v4 + 2) * 9176)) + ((v10 + 2) * 131)) % 32768);
                    v5 = (v2[v1] - 1);
                    while (v5 != (-1)) {
                        if ((v6[v5] == v16) && (v7[v5] == v4) && (v9[v5] == v10)) {
                            break;
                        }
                        v5 = (v8[v5] - 1);
                    }
                    if (v5 == (-1)) {
                        v5 = v3;
                        v3 += 1;
                        v6[v5] = v16;
                        v7[v5] = v4;
                        v9[v5] = v10;
                        v8[v5] = v2[v1];
                        v2[v1] = (v5 + 1);
                    }
                    v18[v15] = v5;
                    v82[v15] = v48;
                    v17 -= 1;
                }
            }
        }
        v66 = v56[(v49 - 1)];
        while (v79[v66] != v66) {
            v66 = v79[v66];
        }
        v58.push(String("T"));
        v58.push(String(v3));
        v58.push(String(v18[v66]));
        for (v5 = 0; v5 < v3; v5++) {
            v58.push(String(v6[v5]));
            v58.push(String(v7[v5]));
            v58.push(String(v9[v5]));
        }
    }
    return v58.join(" ");
}
