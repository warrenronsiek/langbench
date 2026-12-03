pub fn solve(line: &str) -> String {
    let mut v58: Vec<String> = Vec::new();
    let v73: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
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
    let mut v43: i64 = 0;
    let mut v44: i64 = 0;
    let mut v45: i64 = 0;
    let mut v46: i64 = 0;
    let mut v47: i64 = 0;
    let mut v48: i64 = 0;
    let mut v49: i64 = 0;
    let mut v51: i64 = 0;
    let mut v59: i64 = 0;
    let mut v60: i64 = 0;
    let mut v61: i64 = 0;
    let mut v62: i64 = 0;
    let mut v63: i64 = 0;
    let mut v64: i64 = 0;
    let mut v65: i64 = 0;
    let mut v66: i64 = 0;
    let mut v67: i64 = 0;
    let mut v69: i64 = 0;
    let mut v70: i64 = 0;
    let mut v71: i64 = 0;
    let mut v72: i64 = 0;
    let mut v74: i64 = 0;
    let mut v75: i64 = 0;
    let mut v81: i64 = 0;
    let mut v83: i64 = 0;
    let mut v52: Vec<i64> = vec![0; 48];
    let mut v54: Vec<i64> = vec![0; 48];
    let mut v53: Vec<i64> = vec![0; 48];
    let mut v55: Vec<i64> = vec![0; 48];
    let mut v50: Vec<i64> = vec![0; 48];
    let mut v57: Vec<i64> = vec![0; 48];
    let mut v56: Vec<i64> = vec![0; 48];
    let mut v76: Vec<i64> = vec![0; 131072];
    let mut v77: Vec<i64> = vec![0; 131072];
    let mut v80: Vec<i64> = vec![0; 131072];
    let mut v79: Vec<i64> = vec![0; 131072];
    let mut v78: Vec<i64> = vec![0; 131072];
    let mut v82: Vec<i64> = vec![0; 131072];
    let mut v18: Vec<i64> = vec![0; 131072];
    let mut v84: Vec<i64> = vec![0; 131072];
    let mut v85: Vec<i64> = vec![0; 131072];
    let mut v68: Vec<i64> = vec![0; 131072];
    let mut v19: Vec<i64> = vec![0; 131072];
    let mut v20: Vec<i64> = vec![0; 131072];
    let mut v39: Vec<i64> = vec![0; 64];
    let mut v40: Vec<i64> = vec![0; 64];
    let mut v38: Vec<i64> = vec![0; 64];
    let mut v41: Vec<i64> = vec![0; 64];
    let mut v37: Vec<i64> = vec![0; 64];
    let mut v42: Vec<i64> = vec![0; 64];
    let mut v29: Vec<i64> = vec![0; 128];
    let mut v31: Vec<i64> = vec![0; 128];
    let mut v6: Vec<i64> = vec![0; 131072];
    let mut v7: Vec<i64> = vec![0; 131072];
    let mut v9: Vec<i64> = vec![0; 131072];
    let mut v8: Vec<i64> = vec![0; 131072];
    let mut v2: Vec<i64> = vec![0; 32768];
    v49 = v73[(0) as usize];
    for v51 in 0..v49 {
        v52[(v51) as usize] = v73[((1 + (v51 * 5))) as usize];
        v54[(v51) as usize] = v73[((2 + (v51 * 5))) as usize];
        v53[(v51) as usize] = v73[((3 + (v51 * 5))) as usize];
        v55[(v51) as usize] = v73[((4 + (v51 * 5))) as usize];
        v50[(v51) as usize] = v73[((5 + (v51 * 5))) as usize];
        v57[(v51) as usize] = 0;
        if ((v52[(v51) as usize] < 5) || (v52[(v51) as usize] == 18)) {
            v57[(v51) as usize] = 1;
        }
        else {
            if ((v52[(v51) as usize] == 6) || (v52[(v51) as usize] == 19)) {
                if ((v57[(v53[(v51) as usize]) as usize] == 1) && (v57[(v55[(v51) as usize]) as usize] == 1)) {
                    v57[(v51) as usize] = 1;
                }
            }
        }
    }
    for v75 in 0..3 {
        v76[(v75) as usize] = (v75 + 1);
        v79[(v75) as usize] = v75;
    }
    v74 = 3;
    v48 = 0;
    v28 = 0;
    v36 = 1;
    v39[(0) as usize] = (v49 - 1);
    v32 = 0;
    while ((v36 > 0) && (v32 == 0)) {
        v43 = (v36 - 1);
        v24 = v39[(v43) as usize];
        v22 = v52[(v24) as usize];
        v23 = v38[(v43) as usize];
        v61 = v40[(v43) as usize];
        v64 = 0;
        v33 = 0;
        v12 = (-1);
        v11 = v23;
        v83 = 0;
        if (v61 == 0) {
            v41[(v43) as usize] = v28;
            if (v22 < 3) {
                v64 = v22;
                v33 = 1;
            }
            else {
                if (v22 == 3) {
                    v71 = (-1);
                    for v30 in 0..v28 {
                        if (v29[(v30) as usize] == v54[(v24) as usize]) {
                            v71 = v31[(v30) as usize];
                        }
                    }
                    if (v71 == (-1)) {
                        v32 = 1;
                    }
                    else {
                        v48 += 1;
                        v17 = 1;
                        v19[(0) as usize] = v71;
                        v20[(0) as usize] = 0;
                        while (v17 > 0) {
                            v21 = (v17 - 1);
                            v15 = v19[(v21) as usize];
                            while (v79[(v15) as usize] != v15) {
                                v15 = v79[(v15) as usize];
                            }
                            v19[(v21) as usize] = v15;
                            if (v82[(v15) as usize] == v48) {
                                v17 -= 1;
                                continue;
                            }
                            v16 = v76[(v15) as usize];
                            if (v16 <= 3) {
                                v63 = v15;
                                if ((v16 == 0) && (v78[(v15) as usize] == (-1))) {
                                    v63 = v74;
                                    v74 += 1;
                                    v79[(v63) as usize] = v63;
                                    v78[(v63) as usize] = v23;
                                }
                                v18[(v15) as usize] = v63;
                                v82[(v15) as usize] = v48;
                                v17 -= 1;
                            }
                            else {
                                if (v20[(v21) as usize] == 0) {
                                    v20[(v21) as usize] = 1;
                                    v13 = v77[(v15) as usize];
                                    while (v79[(v13) as usize] != v13) {
                                        v13 = v79[(v13) as usize];
                                    }
                                    v19[(v17) as usize] = v13;
                                    v20[(v17) as usize] = 0;
                                    v17 += 1;
                                }
                                else {
                                    if ((v20[(v21) as usize] == 1) && ((v16 == 4) || (v16 == 5))) {
                                        v20[(v21) as usize] = 2;
                                        v13 = v80[(v15) as usize];
                                        while (v79[(v13) as usize] != v13) {
                                            v13 = v79[(v13) as usize];
                                        }
                                        v19[(v17) as usize] = v13;
                                        v20[(v17) as usize] = 0;
                                        v17 += 1;
                                    }
                                    else {
                                        v63 = v74;
                                        v74 += 1;
                                        v76[(v63) as usize] = v16;
                                        v79[(v63) as usize] = v63;
                                        v13 = v77[(v15) as usize];
                                        while (v79[(v13) as usize] != v13) {
                                            v13 = v79[(v13) as usize];
                                        }
                                        v77[(v63) as usize] = v18[(v13) as usize];
                                        if ((v16 == 4) || (v16 == 5)) {
                                            v13 = v80[(v15) as usize];
                                            while (v79[(v13) as usize] != v13) {
                                                v13 = v79[(v13) as usize];
                                            }
                                            v80[(v63) as usize] = v18[(v13) as usize];
                                        }
                                        v18[(v15) as usize] = v63;
                                        v82[(v15) as usize] = v48;
                                        v17 -= 1;
                                    }
                                }
                            }
                        }
                        while (v79[(v71) as usize] != v71) {
                            v71 = v79[(v71) as usize];
                        }
                        v64 = v18[(v71) as usize];
                    }
                    v33 = 1;
                }
                else {
                    if (v22 == 18) {
                        v25 = v74;
                        v74 += 1;
                        v79[(v25) as usize] = v25;
                        v78[(v25) as usize] = v23;
                        v64 = v74;
                        v74 += 1;
                        v79[(v64) as usize] = v64;
                        v76[(v64) as usize] = 7;
                        v77[(v64) as usize] = v25;
                        v33 = 1;
                    }
                    else {
                        if ((v22 == 14) || (v22 == 15)) {
                            v32 = 1;
                            v33 = 1;
                        }
                        else {
                            v40[(v43) as usize] = 1;
                            v12 = v53[(v24) as usize];
                            if (v22 == 4) {
                                v60 = v74;
                                v74 += 1;
                                v79[(v60) as usize] = v60;
                                v78[(v60) as usize] = v23;
                                v37[(v43) as usize] = v60;
                                v29[(v28) as usize] = v54[(v24) as usize];
                                v31[(v28) as usize] = v60;
                                v28 += 1;
                            }
                        }
                    }
                }
            }
        }
        else {
            if (v61 == 1) {
                v46 = v56[(v53[(v24) as usize]) as usize];
                if (v22 == 4) {
                    v64 = v74;
                    v74 += 1;
                    v79[(v64) as usize] = v64;
                    v76[(v64) as usize] = 4;
                    v77[(v64) as usize] = v37[(v43) as usize];
                    v80[(v64) as usize] = v46;
                    v28 = v41[(v43) as usize];
                    v33 = 1;
                }
                else {
                    if ((v22 == 13) || (v22 == 14)) {
                        if (v22 == 14) {
                            v0 = 0;
                        }
                        v29[(v28) as usize] = v54[(v24) as usize];
                        v31[(v28) as usize] = v46;
                        v28 += 1;
                        v40[(v43) as usize] = 2;
                        v12 = v55[(v24) as usize];
                    }
                    else {
                        if (v22 == 15) {
                            v32 = 1;
                        }
                        else {
                            if ((v22 == 7) || (v22 == 8)) {
                                v34 = v74;
                                v74 += 1;
                                v79[(v34) as usize] = v34;
                                v78[(v34) as usize] = v23;
                                v69 = v74;
                                v74 += 1;
                                v79[(v69) as usize] = v69;
                                v78[(v69) as usize] = v23;
                                v59 = v74;
                                v74 += 1;
                                v79[(v59) as usize] = v59;
                                v76[(v59) as usize] = 5;
                                v77[(v59) as usize] = v34;
                                v80[(v59) as usize] = v69;
                                v84[(0) as usize] = v46;
                                v85[(0) as usize] = v59;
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
                                    v79[(v64) as usize] = v64;
                                    v76[(v64) as usize] = 6;
                                    v77[(v64) as usize] = v46;
                                    v33 = 1;
                                }
                                else {
                                    if ((v22 == 11) || (v22 == 20)) {
                                        v64 = v74;
                                        v74 += 1;
                                        v79[(v64) as usize] = v64;
                                        v78[(v64) as usize] = v23;
                                        v14 = v74;
                                        v74 += 1;
                                        v79[(v14) as usize] = v14;
                                        v76[(v14) as usize] = 6;
                                        if (v22 == 20) {
                                            v76[(v14) as usize] = 7;
                                        }
                                        v77[(v14) as usize] = v64;
                                        v84[(0) as usize] = v46;
                                        v85[(0) as usize] = v14;
                                        v83 = 1;
                                        v33 = 1;
                                    }
                                    else {
                                        v37[(v43) as usize] = v46;
                                        v40[(v43) as usize] = 2;
                                        v12 = v55[(v24) as usize];
                                        if (v22 == 9) {
                                            v84[(0) as usize] = v46;
                                            v85[(0) as usize] = 1;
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
                    v46 = v37[(v43) as usize];
                    v65 = v56[(v55[(v24) as usize]) as usize];
                    if ((v22 == 13) || (v22 == 14)) {
                        v64 = v65;
                        v28 = v41[(v43) as usize];
                        v33 = 1;
                    }
                    else {
                        if (v22 == 15) {
                            v32 = 1;
                        }
                        else {
                            if (v22 == 9) {
                                v42[(v43) as usize] = v65;
                                v40[(v43) as usize] = 3;
                                v12 = v50[(v24) as usize];
                            }
                            else {
                                if (v22 == 5) {
                                    v64 = v74;
                                    v74 += 1;
                                    v79[(v64) as usize] = v64;
                                    v78[(v64) as usize] = v23;
                                    v44 = v74;
                                    v74 += 1;
                                    v79[(v44) as usize] = v44;
                                    v76[(v44) as usize] = 4;
                                    v77[(v44) as usize] = v65;
                                    v80[(v44) as usize] = v64;
                                    v84[(0) as usize] = v46;
                                    v85[(0) as usize] = v44;
                                    v83 = 1;
                                    v33 = 1;
                                }
                                else {
                                    if (v22 == 6) {
                                        v64 = v74;
                                        v74 += 1;
                                        v79[(v64) as usize] = v64;
                                        v76[(v64) as usize] = 5;
                                        v77[(v64) as usize] = v46;
                                        v80[(v64) as usize] = v65;
                                        v33 = 1;
                                    }
                                    else {
                                        if (v22 == 12) {
                                            v62 = v74;
                                            v74 += 1;
                                            v79[(v62) as usize] = v62;
                                            v76[(v62) as usize] = 6;
                                            v77[(v62) as usize] = v65;
                                            v84[(0) as usize] = v46;
                                            v85[(0) as usize] = v62;
                                            v83 = 1;
                                            v64 = 2;
                                            v33 = 1;
                                        }
                                        else {
                                            if ((v22 == 16) || (v22 == 17)) {
                                                v84[(0) as usize] = v46;
                                                v85[(0) as usize] = 0;
                                                v84[(1) as usize] = v65;
                                                v85[(1) as usize] = 0;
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
                                                    v79[(v47) as usize] = v47;
                                                    v76[(v47) as usize] = 7;
                                                    v77[(v47) as usize] = v46;
                                                    v84[(0) as usize] = v65;
                                                    v85[(0) as usize] = v47;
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
                            v64 = v56[(v50[(v24) as usize]) as usize];
                            v84[(0) as usize] = v42[(v43) as usize];
                            v85[(0) as usize] = v64;
                            v83 = 1;
                            v33 = 1;
                        }
                    }
                    else {
                        if (v61 == 4) {
                            v64 = v56[(v50[(v24) as usize]) as usize];
                            v28 = v41[(v43) as usize];
                            v33 = 1;
                        }
                    }
                }
            }
        }
        while ((v83 > 0) && (v32 == 0)) {
            v83 -= 1;
            v35 = v84[(v83) as usize];
            v70 = v85[(v83) as usize];
            while (v79[(v35) as usize] != v35) {
                v35 = v79[(v35) as usize];
            }
            while (v79[(v70) as usize] != v70) {
                v70 = v79[(v70) as usize];
            }
            if (v35 == v70) {
                continue;
            }
            if ((v76[(v35) as usize] != 0) && (v76[(v70) as usize] == 0)) {
                v72 = v35;
                v35 = v70;
                v70 = v72;
            }
            if (v76[(v35) as usize] == 0) {
                v67 = 1;
                v68[(0) as usize] = v70;
                v48 += 1;
                while ((v67 > 0) && (v32 == 0)) {
                    v67 -= 1;
                    v45 = v68[(v67) as usize];
                    while (v79[(v45) as usize] != v45) {
                        v45 = v79[(v45) as usize];
                    }
                    if (v45 == v35) {
                        v32 = 1;
                    }
                    else {
                        if (v82[(v45) as usize] != v48) {
                            v82[(v45) as usize] = v48;
                            if (v76[(v45) as usize] == 0) {
                                v78[(v45) as usize] = (v78[(v45) as usize]).min(v78[(v35) as usize]);
                            }
                            else {
                                if (v76[(v45) as usize] >= 4) {
                                    v68[(v67) as usize] = v77[(v45) as usize];
                                    v67 += 1;
                                    if ((v76[(v45) as usize] == 4) || (v76[(v45) as usize] == 5)) {
                                        v68[(v67) as usize] = v80[(v45) as usize];
                                        v67 += 1;
                                    }
                                }
                            }
                        }
                    }
                }
                if (v32 == 0) {
                    v79[(v35) as usize] = v70;
                }
            }
            else {
                if (v76[(v35) as usize] != v76[(v70) as usize]) {
                    v32 = 1;
                }
                else {
                    if (v76[(v35) as usize] >= 4) {
                        v84[(v83) as usize] = v77[(v35) as usize];
                        v85[(v83) as usize] = v77[(v70) as usize];
                        v83 += 1;
                        if ((v76[(v35) as usize] == 4) || (v76[(v35) as usize] == 5)) {
                            v84[(v83) as usize] = v80[(v35) as usize];
                            v85[(v83) as usize] = v80[(v70) as usize];
                            v83 += 1;
                        }
                    }
                }
            }
        }
        if (v33 == 1) {
            v56[(v24) as usize] = v64;
            v36 -= 1;
        }
        else {
            if (v12 != (-1)) {
                v39[(v36) as usize] = v12;
                v40[(v36) as usize] = 0;
                v38[(v36) as usize] = v11;
                v36 += 1;
            }
        }
    }
    if (v32 == 1) {
        v58.push(("E").to_string());
    }
    else {
        v3 = 0;
        v81 = 0;
        v48 += 1;
        v17 = 1;
        v19[(0) as usize] = v56[((v49 - 1)) as usize];
        v20[(0) as usize] = 0;
        while (v17 > 0) {
            v21 = (v17 - 1);
            v15 = v19[(v21) as usize];
            while (v79[(v15) as usize] != v15) {
                v15 = v79[(v15) as usize];
            }
            v19[(v21) as usize] = v15;
            v16 = v76[(v15) as usize];
            if (v82[(v15) as usize] == v48) {
                v17 -= 1;
                continue;
            }
            if ((v16 >= 4) && (v20[(v21) as usize] == 0)) {
                v20[(v21) as usize] = 1;
                v19[(v17) as usize] = v77[(v15) as usize];
                v20[(v17) as usize] = 0;
                v17 += 1;
            }
            else {
                if (((v16 == 4) || (v16 == 5)) && (v20[(v21) as usize] == 1)) {
                    v20[(v21) as usize] = 2;
                    v19[(v17) as usize] = v80[(v15) as usize];
                    v20[(v17) as usize] = 0;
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
                            v13 = v77[(v15) as usize];
                            while (v79[(v13) as usize] != v13) {
                                v13 = v79[(v13) as usize];
                            }
                            v4 = v18[(v13) as usize];
                            if ((v16 == 4) || (v16 == 5)) {
                                v13 = v80[(v15) as usize];
                                while (v79[(v13) as usize] != v13) {
                                    v13 = v79[(v13) as usize];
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
                    v82[(v15) as usize] = v48;
                    v17 -= 1;
                }
            }
        }
        v66 = v56[((v49 - 1)) as usize];
        while (v79[(v66) as usize] != v66) {
            v66 = v79[(v66) as usize];
        }
        v58.push(("T").to_string());
        v58.push((v3).to_string());
        v58.push((v18[(v66) as usize]).to_string());
        for v5 in 0..v3 {
            v58.push((v6[(v5) as usize]).to_string());
            v58.push((v7[(v5) as usize]).to_string());
            v58.push((v9[(v5) as usize]).to_string());
        }
    }
    v58.join(" ")
}
