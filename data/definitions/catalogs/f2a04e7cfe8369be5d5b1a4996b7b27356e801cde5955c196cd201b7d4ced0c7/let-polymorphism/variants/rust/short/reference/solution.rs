pub fn solve(line: &str) -> String {
    let mut v59: Vec<String> = Vec::new();
    let v75: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v0: i64 = 0;
    let mut v1: i64 = 0;
    let mut v3: i64 = 0;
    let mut v4: i64 = 0;
    let mut v5: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v12: i64 = 0;
    let mut v13: i64 = 0;
    let mut v14: i64 = 0;
    let mut v15: i64 = 0;
    let mut v16: i64 = 0;
    let mut v17: i64 = 0;
    let mut v21: i64 = 0;
    let mut v22: i64 = 0;
    let mut v23: i64 = 0;
    let mut v24: i64 = 0;
    let mut v25: i64 = 0;
    let mut v28: i64 = 0;
    let mut v30: i64 = 0;
    let mut v32: i64 = 0;
    let mut v33: i64 = 0;
    let mut v34: i64 = 0;
    let mut v35: i64 = 0;
    let mut v36: i64 = 0;
    let mut v37: i64 = 0;
    let mut v44: i64 = 0;
    let mut v45: i64 = 0;
    let mut v46: i64 = 0;
    let mut v47: i64 = 0;
    let mut v48: i64 = 0;
    let mut v49: i64 = 0;
    let mut v50: i64 = 0;
    let mut v52: i64 = 0;
    let mut v60: i64 = 0;
    let mut v61: i64 = 0;
    let mut v62: i64 = 0;
    let mut v63: i64 = 0;
    let mut v64: i64 = 0;
    let mut v65: i64 = 0;
    let mut v66: i64 = 0;
    let mut v67: i64 = 0;
    let mut v68: i64 = 0;
    let mut v70: i64 = 0;
    let mut v71: i64 = 0;
    let mut v72: i64 = 0;
    let mut v73: i64 = 0;
    let mut v74: i64 = 0;
    let mut v76: i64 = 0;
    let mut v77: i64 = 0;
    let mut v83: i64 = 0;
    let mut v85: i64 = 0;
    let mut v53: Vec<i64> = vec![0; 48];
    let mut v55: Vec<i64> = vec![0; 48];
    let mut v54: Vec<i64> = vec![0; 48];
    let mut v56: Vec<i64> = vec![0; 48];
    let mut v51: Vec<i64> = vec![0; 48];
    let mut v58: Vec<i64> = vec![0; 48];
    let mut v57: Vec<i64> = vec![0; 48];
    let mut v78: Vec<i64> = vec![0; 131072];
    let mut v79: Vec<i64> = vec![0; 131072];
    let mut v82: Vec<i64> = vec![0; 131072];
    let mut v81: Vec<i64> = vec![0; 131072];
    let mut v80: Vec<i64> = vec![0; 131072];
    let mut v84: Vec<i64> = vec![0; 131072];
    let mut v18: Vec<i64> = vec![0; 131072];
    let mut v86: Vec<i64> = vec![0; 131072];
    let mut v87: Vec<i64> = vec![0; 131072];
    let mut v69: Vec<i64> = vec![0; 131072];
    let mut v19: Vec<i64> = vec![0; 131072];
    let mut v20: Vec<i64> = vec![0; 131072];
    let mut v40: Vec<i64> = vec![0; 64];
    let mut v41: Vec<i64> = vec![0; 64];
    let mut v39: Vec<i64> = vec![0; 64];
    let mut v42: Vec<i64> = vec![0; 64];
    let mut v38: Vec<i64> = vec![0; 64];
    let mut v43: Vec<i64> = vec![0; 64];
    let mut v29: Vec<i64> = vec![0; 128];
    let mut v31: Vec<i64> = vec![0; 128];
    let mut v6: Vec<i64> = vec![0; 131072];
    let mut v7: Vec<i64> = vec![0; 131072];
    let mut v9: Vec<i64> = vec![0; 131072];
    let mut v8: Vec<i64> = vec![0; 131072];
    let mut v2: Vec<i64> = vec![0; 32768];
    v50 = v75[(0) as usize];
    for v52 in 0..v50 {
        v53[(v52) as usize] = v75[((1 + (v52 * 5))) as usize];
        v55[(v52) as usize] = v75[((2 + (v52 * 5))) as usize];
        v54[(v52) as usize] = v75[((3 + (v52 * 5))) as usize];
        v56[(v52) as usize] = v75[((4 + (v52 * 5))) as usize];
        v51[(v52) as usize] = v75[((5 + (v52 * 5))) as usize];
        v58[(v52) as usize] = 0;
        if ((v53[(v52) as usize] < 5) || (v53[(v52) as usize] == 18)) {
            v58[(v52) as usize] = 1;
        }
        else {
            if ((v53[(v52) as usize] == 6) || (v53[(v52) as usize] == 19)) {
                if ((v58[(v54[(v52) as usize]) as usize] == 1) && (v58[(v56[(v52) as usize]) as usize] == 1)) {
                    v58[(v52) as usize] = 1;
                }
            }
        }
    }
    for v77 in 0..3 {
        v78[(v77) as usize] = (v77 + 1);
        v81[(v77) as usize] = v77;
    }
    v76 = 3;
    v49 = 0;
    v28 = 0;
    v37 = 1;
    v40[(0) as usize] = (v50 - 1);
    v32 = 0;
    while ((v37 > 0) && (v32 == 0)) {
        v44 = (v37 - 1);
        v24 = v40[(v44) as usize];
        v22 = v53[(v24) as usize];
        v23 = v39[(v44) as usize];
        v62 = v41[(v44) as usize];
        v65 = 0;
        v33 = 0;
        v12 = (-1);
        v11 = v23;
        v85 = 0;
        if (v62 == 0) {
            v42[(v44) as usize] = v28;
            if (v22 < 3) {
                v65 = v22;
                v33 = 1;
            }
            else {
                if (v22 == 3) {
                    v73 = (-1);
                    for v30 in 0..v28 {
                        if (v29[(v30) as usize] == v55[(v24) as usize]) {
                            v73 = v31[(v30) as usize];
                        }
                    }
                    if (v73 == (-1)) {
                        v32 = 1;
                    }
                    else {
                        v49 += 1;
                        v17 = 1;
                        v19[(0) as usize] = v73;
                        v20[(0) as usize] = 0;
                        while (v17 > 0) {
                            v21 = (v17 - 1);
                            v15 = v19[(v21) as usize];
                            while (v81[(v15) as usize] != v15) {
                                v15 = v81[(v15) as usize];
                            }
                            v19[(v21) as usize] = v15;
                            if (v84[(v15) as usize] == v49) {
                                v17 -= 1;
                                continue;
                            }
                            v16 = v78[(v15) as usize];
                            if (v16 <= 3) {
                                v64 = v15;
                                if ((v16 == 0) && (v80[(v15) as usize] == (-1))) {
                                    v64 = v76;
                                    v76 += 1;
                                    v81[(v64) as usize] = v64;
                                    v80[(v64) as usize] = v23;
                                }
                                v18[(v15) as usize] = v64;
                                v84[(v15) as usize] = v49;
                                v17 -= 1;
                            }
                            else {
                                if (v20[(v21) as usize] == 0) {
                                    v20[(v21) as usize] = 1;
                                    v13 = v79[(v15) as usize];
                                    while (v81[(v13) as usize] != v13) {
                                        v13 = v81[(v13) as usize];
                                    }
                                    v19[(v17) as usize] = v13;
                                    v20[(v17) as usize] = 0;
                                    v17 += 1;
                                }
                                else {
                                    if ((v20[(v21) as usize] == 1) && ((v16 == 4) || (v16 == 5))) {
                                        v20[(v21) as usize] = 2;
                                        v13 = v82[(v15) as usize];
                                        while (v81[(v13) as usize] != v13) {
                                            v13 = v81[(v13) as usize];
                                        }
                                        v19[(v17) as usize] = v13;
                                        v20[(v17) as usize] = 0;
                                        v17 += 1;
                                    }
                                    else {
                                        v64 = v76;
                                        v76 += 1;
                                        v78[(v64) as usize] = v16;
                                        v81[(v64) as usize] = v64;
                                        v13 = v79[(v15) as usize];
                                        while (v81[(v13) as usize] != v13) {
                                            v13 = v81[(v13) as usize];
                                        }
                                        v79[(v64) as usize] = v18[(v13) as usize];
                                        if ((v16 == 4) || (v16 == 5)) {
                                            v13 = v82[(v15) as usize];
                                            while (v81[(v13) as usize] != v13) {
                                                v13 = v81[(v13) as usize];
                                            }
                                            v82[(v64) as usize] = v18[(v13) as usize];
                                        }
                                        v18[(v15) as usize] = v64;
                                        v84[(v15) as usize] = v49;
                                        v17 -= 1;
                                    }
                                }
                            }
                        }
                        while (v81[(v73) as usize] != v73) {
                            v73 = v81[(v73) as usize];
                        }
                        v65 = v18[(v73) as usize];
                    }
                    v33 = 1;
                }
                else {
                    if (v22 == 18) {
                        v25 = v76;
                        v76 += 1;
                        v81[(v25) as usize] = v25;
                        v80[(v25) as usize] = v23;
                        v65 = v76;
                        v76 += 1;
                        v81[(v65) as usize] = v65;
                        v78[(v65) as usize] = 7;
                        v79[(v65) as usize] = v25;
                        v33 = 1;
                    }
                    else {
                        if ((v22 == 14) || (v22 == 15)) {
                            v41[(v44) as usize] = 1;
                            v12 = v54[(v24) as usize];
                            v11 = (v23 + 1);
                            if (v22 == 15) {
                                v35 = v76;
                                v76 += 1;
                                v81[(v35) as usize] = v35;
                                v80[(v35) as usize] = v11;
                                v71 = v76;
                                v76 += 1;
                                v81[(v71) as usize] = v71;
                                v80[(v71) as usize] = v11;
                                v38[(v44) as usize] = v35;
                                v43[(v44) as usize] = v71;
                                v29[(v28) as usize] = (v55[(v24) as usize] % 8);
                                v31[(v28) as usize] = v35;
                                v28 += 1;
                                v29[(v28) as usize] = (v55[(v24) as usize] / 8);
                                v31[(v28) as usize] = v71;
                                v28 += 1;
                            }
                        }
                        else {
                            v41[(v44) as usize] = 1;
                            v12 = v54[(v24) as usize];
                            if (v22 == 4) {
                                v61 = v76;
                                v76 += 1;
                                v81[(v61) as usize] = v61;
                                v80[(v61) as usize] = v23;
                                v38[(v44) as usize] = v61;
                                v29[(v28) as usize] = v55[(v24) as usize];
                                v31[(v28) as usize] = v61;
                                v28 += 1;
                            }
                        }
                    }
                }
            }
        }
        else {
            if (v62 == 1) {
                v47 = v57[(v54[(v24) as usize]) as usize];
                if (v22 == 4) {
                    v65 = v76;
                    v76 += 1;
                    v81[(v65) as usize] = v65;
                    v78[(v65) as usize] = 4;
                    v79[(v65) as usize] = v38[(v44) as usize];
                    v82[(v65) as usize] = v47;
                    v28 = v42[(v44) as usize];
                    v33 = 1;
                }
                else {
                    if ((v22 == 13) || (v22 == 14)) {
                        if (v22 == 14) {
                            v73 = v47;
                            v0 = v58[(v54[(v24) as usize]) as usize];
                            v68 = 1;
                            v69[(0) as usize] = v73;
                            v49 += 1;
                            while (v68 > 0) {
                                v68 -= 1;
                                v46 = v69[(v68) as usize];
                                while (v81[(v46) as usize] != v46) {
                                    v46 = v81[(v46) as usize];
                                }
                                if (v84[(v46) as usize] == v49) {
                                    continue;
                                }
                                v84[(v46) as usize] = v49;
                                if (v78[(v46) as usize] == 0) {
                                    if (v80[(v46) as usize] > v23) {
                                        if (v0 == 1) {
                                            v80[(v46) as usize] = (-1);
                                        }
                                        else {
                                            v80[(v46) as usize] = v23;
                                        }
                                    }
                                }
                                else {
                                    if (v78[(v46) as usize] >= 4) {
                                        v69[(v68) as usize] = v79[(v46) as usize];
                                        v68 += 1;
                                        if ((v78[(v46) as usize] == 4) || (v78[(v46) as usize] == 5)) {
                                            v69[(v68) as usize] = v82[(v46) as usize];
                                            v68 += 1;
                                        }
                                    }
                                }
                            }
                        }
                        v29[(v28) as usize] = v55[(v24) as usize];
                        v31[(v28) as usize] = v47;
                        v28 += 1;
                        v41[(v44) as usize] = 2;
                        v12 = v56[(v24) as usize];
                    }
                    else {
                        if (v22 == 15) {
                            v86[(0) as usize] = v38[(v44) as usize];
                            v87[(0) as usize] = v47;
                            v85 = 1;
                            v41[(v44) as usize] = 2;
                            v12 = v56[(v24) as usize];
                            v11 = (v23 + 1);
                        }
                        else {
                            if ((v22 == 7) || (v22 == 8)) {
                                v34 = v76;
                                v76 += 1;
                                v81[(v34) as usize] = v34;
                                v80[(v34) as usize] = v23;
                                v70 = v76;
                                v76 += 1;
                                v81[(v70) as usize] = v70;
                                v80[(v70) as usize] = v23;
                                v60 = v76;
                                v76 += 1;
                                v81[(v60) as usize] = v60;
                                v78[(v60) as usize] = 5;
                                v79[(v60) as usize] = v34;
                                v82[(v60) as usize] = v70;
                                v86[(0) as usize] = v47;
                                v87[(0) as usize] = v60;
                                v85 = 1;
                                v65 = v34;
                                if (v22 == 8) {
                                    v65 = v70;
                                }
                                v33 = 1;
                            }
                            else {
                                if (v22 == 10) {
                                    v65 = v76;
                                    v76 += 1;
                                    v81[(v65) as usize] = v65;
                                    v78[(v65) as usize] = 6;
                                    v79[(v65) as usize] = v47;
                                    v33 = 1;
                                }
                                else {
                                    if ((v22 == 11) || (v22 == 20)) {
                                        v65 = v76;
                                        v76 += 1;
                                        v81[(v65) as usize] = v65;
                                        v80[(v65) as usize] = v23;
                                        v14 = v76;
                                        v76 += 1;
                                        v81[(v14) as usize] = v14;
                                        v78[(v14) as usize] = 6;
                                        if (v22 == 20) {
                                            v78[(v14) as usize] = 7;
                                        }
                                        v79[(v14) as usize] = v65;
                                        v86[(0) as usize] = v47;
                                        v87[(0) as usize] = v14;
                                        v85 = 1;
                                        v33 = 1;
                                    }
                                    else {
                                        v38[(v44) as usize] = v47;
                                        v41[(v44) as usize] = 2;
                                        v12 = v56[(v24) as usize];
                                        if (v22 == 9) {
                                            v86[(0) as usize] = v47;
                                            v87[(0) as usize] = 1;
                                            v85 = 1;
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
            else {
                if (v62 == 2) {
                    v47 = v38[(v44) as usize];
                    v66 = v57[(v56[(v24) as usize]) as usize];
                    if ((v22 == 13) || (v22 == 14)) {
                        v65 = v66;
                        v28 = v42[(v44) as usize];
                        v33 = 1;
                    }
                    else {
                        if (v22 == 15) {
                            v86[(0) as usize] = v43[(v44) as usize];
                            v87[(0) as usize] = v66;
                            v85 = 1;
                            v41[(v44) as usize] = 3;
                        }
                        else {
                            if (v22 == 9) {
                                v43[(v44) as usize] = v66;
                                v41[(v44) as usize] = 3;
                                v12 = v51[(v24) as usize];
                            }
                            else {
                                if (v22 == 5) {
                                    v65 = v76;
                                    v76 += 1;
                                    v81[(v65) as usize] = v65;
                                    v80[(v65) as usize] = v23;
                                    v45 = v76;
                                    v76 += 1;
                                    v81[(v45) as usize] = v45;
                                    v78[(v45) as usize] = 4;
                                    v79[(v45) as usize] = v66;
                                    v82[(v45) as usize] = v65;
                                    v86[(0) as usize] = v47;
                                    v87[(0) as usize] = v45;
                                    v85 = 1;
                                    v33 = 1;
                                }
                                else {
                                    if (v22 == 6) {
                                        v65 = v76;
                                        v76 += 1;
                                        v81[(v65) as usize] = v65;
                                        v78[(v65) as usize] = 5;
                                        v79[(v65) as usize] = v47;
                                        v82[(v65) as usize] = v66;
                                        v33 = 1;
                                    }
                                    else {
                                        if (v22 == 12) {
                                            v63 = v76;
                                            v76 += 1;
                                            v81[(v63) as usize] = v63;
                                            v78[(v63) as usize] = 6;
                                            v79[(v63) as usize] = v66;
                                            v86[(0) as usize] = v47;
                                            v87[(0) as usize] = v63;
                                            v85 = 1;
                                            v65 = 2;
                                            v33 = 1;
                                        }
                                        else {
                                            if ((v22 == 16) || (v22 == 17)) {
                                                v86[(0) as usize] = v47;
                                                v87[(0) as usize] = 0;
                                                v86[(1) as usize] = v66;
                                                v87[(1) as usize] = 0;
                                                v85 = 2;
                                                v65 = 0;
                                                if (v22 == 17) {
                                                    v65 = 1;
                                                }
                                                v33 = 1;
                                            }
                                            else {
                                                if (v22 == 19) {
                                                    v48 = v76;
                                                    v76 += 1;
                                                    v81[(v48) as usize] = v48;
                                                    v78[(v48) as usize] = 7;
                                                    v79[(v48) as usize] = v47;
                                                    v86[(0) as usize] = v66;
                                                    v87[(0) as usize] = v48;
                                                    v85 = 1;
                                                    v65 = v66;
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
                    if (v62 == 3) {
                        if (v22 == 15) {
                            v0 = 1;
                            v73 = v38[(v44) as usize];
                            v68 = 1;
                            v69[(0) as usize] = v73;
                            v49 += 1;
                            while (v68 > 0) {
                                v68 -= 1;
                                v46 = v69[(v68) as usize];
                                while (v81[(v46) as usize] != v46) {
                                    v46 = v81[(v46) as usize];
                                }
                                if (v84[(v46) as usize] == v49) {
                                    continue;
                                }
                                v84[(v46) as usize] = v49;
                                if (v78[(v46) as usize] == 0) {
                                    if (v80[(v46) as usize] > v23) {
                                        if (v0 == 1) {
                                            v80[(v46) as usize] = (-1);
                                        }
                                        else {
                                            v80[(v46) as usize] = v23;
                                        }
                                    }
                                }
                                else {
                                    if (v78[(v46) as usize] >= 4) {
                                        v69[(v68) as usize] = v79[(v46) as usize];
                                        v68 += 1;
                                        if ((v78[(v46) as usize] == 4) || (v78[(v46) as usize] == 5)) {
                                            v69[(v68) as usize] = v82[(v46) as usize];
                                            v68 += 1;
                                        }
                                    }
                                }
                            }
                            v73 = v43[(v44) as usize];
                            v68 = 1;
                            v69[(0) as usize] = v73;
                            v49 += 1;
                            while (v68 > 0) {
                                v68 -= 1;
                                v46 = v69[(v68) as usize];
                                while (v81[(v46) as usize] != v46) {
                                    v46 = v81[(v46) as usize];
                                }
                                if (v84[(v46) as usize] == v49) {
                                    continue;
                                }
                                v84[(v46) as usize] = v49;
                                if (v78[(v46) as usize] == 0) {
                                    if (v80[(v46) as usize] > v23) {
                                        if (v0 == 1) {
                                            v80[(v46) as usize] = (-1);
                                        }
                                        else {
                                            v80[(v46) as usize] = v23;
                                        }
                                    }
                                }
                                else {
                                    if (v78[(v46) as usize] >= 4) {
                                        v69[(v68) as usize] = v79[(v46) as usize];
                                        v68 += 1;
                                        if ((v78[(v46) as usize] == 4) || (v78[(v46) as usize] == 5)) {
                                            v69[(v68) as usize] = v82[(v46) as usize];
                                            v68 += 1;
                                        }
                                    }
                                }
                            }
                            v12 = v51[(v24) as usize];
                            v41[(v44) as usize] = 4;
                        }
                        else {
                            v65 = v57[(v51[(v24) as usize]) as usize];
                            v86[(0) as usize] = v43[(v44) as usize];
                            v87[(0) as usize] = v65;
                            v85 = 1;
                            v33 = 1;
                        }
                    }
                    else {
                        if (v62 == 4) {
                            v65 = v57[(v51[(v24) as usize]) as usize];
                            v28 = v42[(v44) as usize];
                            v33 = 1;
                        }
                    }
                }
            }
        }
        while ((v85 > 0) && (v32 == 0)) {
            v85 -= 1;
            v36 = v86[(v85) as usize];
            v72 = v87[(v85) as usize];
            while (v81[(v36) as usize] != v36) {
                v36 = v81[(v36) as usize];
            }
            while (v81[(v72) as usize] != v72) {
                v72 = v81[(v72) as usize];
            }
            if (v36 == v72) {
                continue;
            }
            if ((v78[(v36) as usize] != 0) && (v78[(v72) as usize] == 0)) {
                v74 = v36;
                v36 = v72;
                v72 = v74;
            }
            if (v78[(v36) as usize] == 0) {
                v68 = 1;
                v69[(0) as usize] = v72;
                v49 += 1;
                while ((v68 > 0) && (v32 == 0)) {
                    v68 -= 1;
                    v46 = v69[(v68) as usize];
                    while (v81[(v46) as usize] != v46) {
                        v46 = v81[(v46) as usize];
                    }
                    if (v46 == v36) {
                        v32 = 1;
                    }
                    else {
                        if (v84[(v46) as usize] != v49) {
                            v84[(v46) as usize] = v49;
                            if (v78[(v46) as usize] == 0) {
                                v80[(v46) as usize] = (v80[(v46) as usize]).min(v80[(v36) as usize]);
                            }
                            else {
                                if (v78[(v46) as usize] >= 4) {
                                    v69[(v68) as usize] = v79[(v46) as usize];
                                    v68 += 1;
                                    if ((v78[(v46) as usize] == 4) || (v78[(v46) as usize] == 5)) {
                                        v69[(v68) as usize] = v82[(v46) as usize];
                                        v68 += 1;
                                    }
                                }
                            }
                        }
                    }
                }
                if (v32 == 0) {
                    v81[(v36) as usize] = v72;
                }
            }
            else {
                if (v78[(v36) as usize] != v78[(v72) as usize]) {
                    v32 = 1;
                }
                else {
                    if (v78[(v36) as usize] >= 4) {
                        v86[(v85) as usize] = v79[(v36) as usize];
                        v87[(v85) as usize] = v79[(v72) as usize];
                        v85 += 1;
                        if ((v78[(v36) as usize] == 4) || (v78[(v36) as usize] == 5)) {
                            v86[(v85) as usize] = v82[(v36) as usize];
                            v87[(v85) as usize] = v82[(v72) as usize];
                            v85 += 1;
                        }
                    }
                }
            }
        }
        if (v33 == 1) {
            v57[(v24) as usize] = v65;
            v37 -= 1;
        }
        else {
            if (v12 != (-1)) {
                v40[(v37) as usize] = v12;
                v41[(v37) as usize] = 0;
                v39[(v37) as usize] = v11;
                v37 += 1;
            }
        }
    }
    if (v32 == 1) {
        v59.push(("E").to_string());
    }
    else {
        v3 = 0;
        v83 = 0;
        v49 += 1;
        v17 = 1;
        v19[(0) as usize] = v57[((v50 - 1)) as usize];
        v20[(0) as usize] = 0;
        while (v17 > 0) {
            v21 = (v17 - 1);
            v15 = v19[(v21) as usize];
            while (v81[(v15) as usize] != v15) {
                v15 = v81[(v15) as usize];
            }
            v19[(v21) as usize] = v15;
            v16 = v78[(v15) as usize];
            if (v84[(v15) as usize] == v49) {
                v17 -= 1;
                continue;
            }
            if ((v16 >= 4) && (v20[(v21) as usize] == 0)) {
                v20[(v21) as usize] = 1;
                v19[(v17) as usize] = v79[(v15) as usize];
                v20[(v17) as usize] = 0;
                v17 += 1;
            }
            else {
                if (((v16 == 4) || (v16 == 5)) && (v20[(v21) as usize] == 1)) {
                    v20[(v21) as usize] = 2;
                    v19[(v17) as usize] = v82[(v15) as usize];
                    v20[(v17) as usize] = 0;
                    v17 += 1;
                }
                else {
                    v4 = (-1);
                    v10 = (-1);
                    if (v16 == 0) {
                        v4 = v83;
                        v83 += 1;
                    }
                    else {
                        if (v16 >= 4) {
                            v13 = v79[(v15) as usize];
                            while (v81[(v13) as usize] != v13) {
                                v13 = v81[(v13) as usize];
                            }
                            v4 = v18[(v13) as usize];
                            if ((v16 == 4) || (v16 == 5)) {
                                v13 = v82[(v15) as usize];
                                while (v81[(v13) as usize] != v13) {
                                    v13 = v81[(v13) as usize];
                                }
                                v10 = v18[(v13) as usize];
                            }
                        }
                    }
                    v1 = ((((v16 * 1000003) + ((v4 + 2) * 9176)) + ((v10 + 2) * 131)) % 32768);
                    v5 = (v2[(v1) as usize] - 1);
                    while (v5 != (-1)) {
                        if ((v6[(v5) as usize] == v16) && (v7[(v5) as usize] == v4) && (v9[(v5) as usize] == v10)) {
                            break;
                        }
                        v5 = (v8[(v5) as usize] - 1);
                    }
                    if (v5 == (-1)) {
                        v5 = v3;
                        v3 += 1;
                        v6[(v5) as usize] = v16;
                        v7[(v5) as usize] = v4;
                        v9[(v5) as usize] = v10;
                        v8[(v5) as usize] = v2[(v1) as usize];
                        v2[(v1) as usize] = (v5 + 1);
                    }
                    v18[(v15) as usize] = v5;
                    v84[(v15) as usize] = v49;
                    v17 -= 1;
                }
            }
        }
        v67 = v57[((v50 - 1)) as usize];
        while (v81[(v67) as usize] != v67) {
            v67 = v81[(v67) as usize];
        }
        v59.push(("T").to_string());
        v59.push((v3).to_string());
        v59.push((v18[(v67) as usize]).to_string());
        for v5 in 0..v3 {
            v59.push((v6[(v5) as usize]).to_string());
            v59.push((v7[(v5) as usize]).to_string());
            v59.push((v9[(v5) as usize]).to_string());
        }
    }
    v59.join(" ")
}
