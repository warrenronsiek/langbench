// Workspace index, legacy command protocol (one independent batch per line).
// First token: command count. Remaining records:
// 0 UPSERT path content; 1 REMOVE path; 2 LINK owner dependency; 3 UNLINK owner dependency;
// 4 ALIAS alias_id prefix; 5 LOOKUP path; 6 DIRTY; 7 BUILD path; 8 STATE; 9 RENAME from to.
// The implementation below is the definition of existing behavior and receipts.
// Paths are ASCII tokens. Directories are implicit; file IDs never recycle.
pub fn solve(line: &str) -> String {
    let mut v69: Vec<String> = Vec::new();
    let mut v91: Vec<i64> = Vec::new();
    let mut v90: Vec<i64> = Vec::new();
    let mut v89: Vec<i64> = Vec::new();
    let mut v19: Vec<i64> = Vec::new();
    for part in line.split_whitespace() {
        v91.push(part.parse::<i64>().unwrap_or(0));
        v90.push(v19.len() as i64); v89.push(part.len() as i64);
        v19.extend(part.bytes().map(|byte| byte as i64));
    }
    let mut v1: i64 = 0;
    let mut v4: i64 = 0;
    let mut v5: i64 = 0;
    let mut v12: i64 = 0;
    let mut v18: i64 = 0;
    let mut v20: i64 = 0;
    let mut v21: i64 = 0;
    let mut v22: i64 = 0;
    let mut v23: i64 = 0;
    let mut v25: i64 = 0;
    let mut v26: i64 = 0;
    let mut v27: i64 = 0;
    let mut v30: i64 = 0;
    let mut v31: i64 = 0;
    let mut v32: i64 = 0;
    let mut v33: i64 = 0;
    let mut v34: i64 = 0;
    let mut v35: i64 = 0;
    let mut v41: i64 = 0;
    let mut v42: i64 = 0;
    let mut v44: i64 = 0;
    let mut v45: i64 = 0;
    let mut v46: i64 = 0;
    let mut v47: i64 = 0;
    let mut v48: i64 = 0;
    let mut v49: i64 = 0;
    let mut v50: i64 = 0;
    let mut v51: i64 = 0;
    let mut v52: i64 = 0;
    let mut v53: i64 = 0;
    let mut v54: i64 = 0;
    let mut v56: i64 = 0;
    let mut v57: i64 = 0;
    let mut v59: i64 = 0;
    let mut v62: i64 = 0;
    let mut v63: i64 = 0;
    let mut v64: i64 = 0;
    let mut v66: i64 = 0;
    let mut v68: i64 = 0;
    let mut v71: i64 = 0;
    let mut v74: i64 = 0;
    let mut v75: i64 = 0;
    let mut v76: i64 = 0;
    let mut v77: i64 = 0;
    let mut v79: i64 = 0;
    let mut v81: i64 = 0;
    let mut v82: i64 = 0;
    let mut v83: i64 = 0;
    let mut v84: i64 = 0;
    let mut v85: i64 = 0;
    let mut v87: i64 = 0;
    let mut v88: i64 = 0;
    let mut v92: i64 = 0;
    let mut v93: i64 = 0;
    let mut v94: i64 = 0;
    let mut v0: Vec<i64> = vec![0; 12];
    let mut v73: Vec<i64> = vec![0; 960];
    let mut v72: Vec<i64> = vec![0; 12];
    let mut v29: Vec<i64> = vec![0; 12];
    let mut v70: Vec<i64> = vec![0; 12];
    let mut v36: Vec<i64> = vec![0; 12];
    let mut v6: Vec<i64> = vec![0; 12];
    let mut v11: Vec<i64> = vec![0; 12];
    let mut v37: Vec<i64> = vec![0; 144];
    let mut v3: Vec<i64> = vec![0; 320];
    let mut v2: Vec<i64> = vec![0; 4];
    let mut v10: Vec<i64> = vec![0; 320];
    let mut v9: Vec<i64> = vec![0; 4];
    let mut v8: Vec<i64> = vec![0; 4];
    let mut v7: Vec<i64> = vec![0; 4];
    let mut v17: Vec<i64> = vec![0; 12];
    let mut v65: Vec<i64> = vec![0; 2];
    let mut v60: Vec<i64> = vec![0; 160];
    let mut v61: Vec<i64> = vec![0; 2];
    let mut v80: Vec<i64> = vec![0; 2];
    let mut v43: Vec<i64> = vec![0; 192];
    let mut v58: Vec<i64> = vec![0; 192];
    let mut v28: Vec<i64> = vec![0; 96];
    let mut v78: Vec<i64> = vec![0; 12];
    let mut v24: Vec<i64> = vec![0; 12];
    let mut v67: Vec<i64> = vec![0; 12];
    let mut v95: Vec<i64> = vec![0; 12];
    let mut v16: Vec<i64> = vec![0; 960];
    let mut v15: Vec<i64> = vec![0; 12];
    let mut v55: Vec<i64> = vec![0; 12];
    let mut v14: Vec<i64> = vec![0; 320];
    let mut v13: Vec<i64> = vec![0; 4];
    v21 = v91[(0) as usize];
    v31 = 1;
    v47 = 0;
    v5 = 0;
    v46 = 0;
    v53 = 0;
    for v22 in 0..v21 {
        v51 = v91[(v31) as usize];
        v31 += 1;
        v64 = 0;
        v4 = 0;
        if (v51 == 0) {
            v65[(0) as usize] = v31;
            v4 = v91[((v31 + 1)) as usize];
            v64 = 1;
            v31 += 2;
        } else {
            if ((v51 == 1) || (v51 == 5) || (v51 == 7)) {
                v65[(0) as usize] = v31;
                v64 = 1;
                v31 += 1;
            } else {
                if ((v51 == 2) || (v51 == 3) || (v51 == 9)) {
                    v65[(0) as usize] = v31;
                    v65[(1) as usize] = (v31 + 1);
                    v64 = 2;
                    v31 += 2;
                } else {
                    if (v51 == 4) {
                        v4 = v91[(v31) as usize];
                        v65[(0) as usize] = (v31 + 1);
                        v64 = 1;
                        v31 += 2;
                    }
                }
            }
        }
        v94 = 1;
        for v63 in 0..v64 {
            v88 = v65[(v63) as usize];
            v77 = v90[(v88) as usize];
            v76 = v89[(v88) as usize];
            v44 = 0;
            v75 = 0;
            if (v19[(v77) as usize] == 64) {
                v1 = (v19[((v77 + 1)) as usize] - 48);
                if (v2[(v1) as usize] == 0) {
                    v94 = 0;
                } else {
                    for v18 in 0..v2[(v1) as usize] {
                        v43[(v44) as usize] = v3[(((v1 * 80) + v18)) as usize];
                        v44 += 1;
                    }
                }
                v75 = 2;
            }
            for v18 in v75..v76 {
                v43[(v44) as usize] = v19[((v77 + v18)) as usize];
                v44 += 1;
            }
            v59 = 1;
            v58[(0) as usize] = 47;
            v25 = 0;
            v82 = 0;
            while (v82 < v44) {
                if (v43[(v82) as usize] == 47) {
                    v82 += 1;
                    continue;
                }
                v27 = v82;
                while ((v82 < v44) && (v43[(v82) as usize] != 47)) {
                    v82 += 1;
                }
                v26 = (v82 - v27);
                if ((v26 == 1) && (v43[(v27) as usize] == 46)) {
                    continue;
                }
                if ((v26 == 2) && (v43[(v27) as usize] == 46) && (v43[((v27 + 1)) as usize] == 46)) {
                    if (v25 > 0) {
                        v25 -= 1;
                        v59 = v28[(v25) as usize];
                    }
                    continue;
                }
                v28[(v25) as usize] = v59;
                v25 += 1;
                if (v59 > 1) {
                    v58[(v59) as usize] = 47;
                    v59 += 1;
                }
                for v18 in v27..(v27 + v26) {
                    v58[(v59) as usize] = v43[(v18) as usize];
                    v59 += 1;
                }
            }
            if (v59 > 64) {
                v94 = 0;
            } else {
                v61[(v63) as usize] = v59;
                for v18 in 0..v59 {
                    v60[(((v63 * 80) + v18)) as usize] = v58[(v18) as usize];
                }
            }
            v80[(v63) as usize] = (-1);
            for v45 in 0..v46 {
                v41 = 1;
                if ((v0[(v45) as usize] == 0) || (v72[(v45) as usize] != v59)) {
                    v41 = 0;
                } else {
                    for v18 in 0..v59 {
                        if (v73[(((v45 * 80) + v18)) as usize] != v58[(v18) as usize]) {
                            v41 = 0;
                        }
                    }
                }
                if (v41 == 1) {
                    v80[(v63) as usize] = v45;
                }
            }
        }
        for v45 in 0..v46 {
            v17[(v45) as usize] = 0;
        }
        v56 = 0;
        v57 = (v47 + 1);
        if (v94 == 0) {
            v69.push(("ERR").to_string());
            continue;
        }
        v49 = (-1);
        if (v64 > 0) {
            v49 = v80[(0) as usize];
        }
        if (v51 == 0) {
            v20 = 0;
            if (v61[(0) as usize] == 1) {
                v20 = 1;
            }
            if (v49 < 0) {
                for v45 in 0..v46 {
                    if (v0[(v45) as usize] == 1) {
                        v23 = (v61[(0) as usize]).min(v72[(v45) as usize]);
                        v41 = 1;
                        for v18 in 0..v23 {
                            if (v60[(v18) as usize] != v73[(((v45 * 80) + v18)) as usize]) {
                                v41 = 0;
                            }
                        }
                        if (v41 == 1) {
                            if ((v61[(0) as usize] < v72[(v45) as usize]) && (v73[(((v45 * 80) + v23)) as usize] == 47)) {
                                v20 = 1;
                            }
                            if ((v72[(v45) as usize] < v61[(0) as usize]) && (v60[(v23) as usize] == 47)) {
                                v20 = 1;
                            }
                        }
                    }
                }
            }
            if (v20 == 1) {
                v69.push(("COLLISION").to_string());
            } else {
                if ((v49 < 0) && (v46 == 12)) {
                    v69.push(("FULL").to_string());
                } else {
                    if ((v49 >= 0) && (v29[(v49) as usize] == v4)) {
                        v69.push(("NOOP").to_string());
                        v69.push((v49).to_string());
                    } else {
                        if (v49 < 0) {
                            v49 = v46;
                            v46 += 1;
                            v0[(v49) as usize] = 1;
                            v72[(v49) as usize] = v61[(0) as usize];
                            for v18 in 0..v61[(0) as usize] {
                                v73[(((v49 * 80) + v18)) as usize] = v60[(v18) as usize];
                            }
                        }
                        v29[(v49) as usize] = v4;
                        v70[(v49) as usize] = v57;
                        v17[(v49) as usize] = 1;
                        v56 = 1;
                        v69.push(("PUT").to_string());
                        v69.push((v49).to_string());
                    }
                }
            }
        } else {
            if (v51 == 1) {
                if (v49 < 0) {
                    v69.push(("MISS").to_string());
                } else {
                    v17[(v49) as usize] = 1;
                    for v45 in 0..v46 {
                        if (v37[(((v45 * 12) + v49)) as usize] == 1) {
                            v17[(v45) as usize] = 1;
                            v70[(v45) as usize] = v57;
                        }
                        v37[(((v45 * 12) + v49)) as usize] = 0;
                        v37[(((v49 * 12) + v45)) as usize] = 0;
                    }
                    v0[(v49) as usize] = 0;
                    v56 = 1;
                    v69.push(("REMOVE").to_string());
                    v69.push((v49).to_string());
                }
            } else {
                if ((v51 == 2) || (v51 == 3)) {
                    v33 = v80[(1) as usize];
                    if ((v49 < 0) || (v33 < 0)) {
                        v69.push(("MISS").to_string());
                    } else {
                        v35 = 0;
                        if (v51 == 2) {
                            v35 = 1;
                        }
                        if (v37[(((v49 * 12) + v33)) as usize] == v35) {
                            v69.push(("NOOP").to_string());
                        } else {
                            v37[(((v49 * 12) + v33)) as usize] = v35;
                            v70[(v49) as usize] = v57;
                            v17[(v49) as usize] = 1;
                            v56 = 1;
                            v69.push(("EDGE").to_string());
                        }
                        v69.push((v49).to_string());
                        v69.push((v33).to_string());
                    }
                } else {
                    if (v51 == 4) {
                        v41 = 1;
                        if (v2[(v4) as usize] != v61[(0) as usize]) {
                            v41 = 0;
                        } else {
                            for v18 in 0..v61[(0) as usize] {
                                if (v3[(((v4 * 80) + v18)) as usize] != v60[(v18) as usize]) {
                                    v41 = 0;
                                }
                            }
                        }
                        if (v41 == 1) {
                            v69.push(("NOOP").to_string());
                        } else {
                            v2[(v4) as usize] = v61[(0) as usize];
                            for v18 in 0..v61[(0) as usize] {
                                v3[(((v4 * 80) + v18)) as usize] = v60[(v18) as usize];
                            }
                            v56 = 1;
                            v69.push(("ALIAS").to_string());
                        }
                        v69.push((v4).to_string());
                    } else {
                        if (v51 == 5) {
                            v48 = (-1);
                            for v85 in 0..4 {
                                v41 = 1;
                                if (v9[(v85) as usize] != v61[(0) as usize]) {
                                    v41 = 0;
                                } else {
                                    for v18 in 0..v61[(0) as usize] {
                                        if (v10[(((v85 * 80) + v18)) as usize] != v60[(v18) as usize]) {
                                            v41 = 0;
                                        }
                                    }
                                }
                                if (v41 == 1) {
                                    v48 = v85;
                                }
                            }
                            v53 += 1;
                            v69.push(("LOOK").to_string());
                            if (v48 >= 0) {
                                v69.push((v8[(v48) as usize]).to_string());
                                v69.push(("HIT").to_string());
                            } else {
                                v69.push((v49).to_string());
                                v69.push(("MISS").to_string());
                                for v85 in 0..4 {
                                    if ((v9[(v85) as usize] == 0) && (v48 < 0)) {
                                        v48 = v85;
                                    }
                                }
                                if (v48 < 0) {
                                    v48 = 0;
                                    for v85 in 0..4 {
                                        if (v7[(v85) as usize] < v7[(v48) as usize]) {
                                            v48 = v85;
                                        }
                                    }
                                }
                                v9[(v48) as usize] = v61[(0) as usize];
                                v8[(v48) as usize] = v49;
                                for v18 in 0..v61[(0) as usize] {
                                    v10[(((v48 * 80) + v18)) as usize] = v60[(v18) as usize];
                                }
                            }
                            v7[(v48) as usize] = v53;
                        } else {
                            if (v51 == 6) {
                                v30 = 0;
                                for v45 in 0..v46 {
                                    v95[(v45) as usize] = 0;
                                    if ((v0[(v45) as usize] == 1) && (v36[(v45) as usize] > 0)) {
                                        v30 += 1;
                                    }
                                }
                                v69.push(("DIRTY").to_string());
                                v69.push((v30).to_string());
                                for v87 in 0..v30 {
                                    v83 = (-1);
                                    for v12 in 0..v46 {
                                        if ((v0[(v12) as usize] == 1) && (v36[(v12) as usize] > 0) && (v95[(v12) as usize] == 0)) {
                                            if (v83 < 0) {
                                                v83 = v12;
                                            } else {
                                                v52 = 0;
                                                v42 = 1;
                                                v23 = (v72[(v12) as usize]).min(v72[(v83) as usize]);
                                                for v18 in 0..v23 {
                                                    if ((v42 == 1) && (v73[(((v12 * 80) + v18)) as usize] != v73[(((v83 * 80) + v18)) as usize])) {
                                                        if (v73[(((v12 * 80) + v18)) as usize] < v73[(((v83 * 80) + v18)) as usize]) {
                                                            v52 = 1;
                                                        }
                                                        v42 = 0;
                                                    }
                                                }
                                                if ((v42 == 1) && (v72[(v12) as usize] < v72[(v83) as usize])) {
                                                    v52 = 1;
                                                }
                                                if ((v36[(v12) as usize] < v36[(v83) as usize]) || ((v36[(v12) as usize] == v36[(v83) as usize]) && (v52 == 1))) {
                                                    v83 = v12;
                                                }
                                            }
                                        }
                                    }
                                    v95[(v83) as usize] = 1;
                                    v69.push((v83).to_string());
                                    v69.push((v36[(v83) as usize]).to_string());
                                    v69.push((v70[(v83) as usize]).to_string());
                                    v69.push(String::new());
                                    for v18 in 0..v72[(v83) as usize] {
                                        v69.last_mut().unwrap().push(char::from_u32((v73[(((v83 * 80) + v18)) as usize]) as u32).unwrap());
                                    }
                                }
                            } else {
                                if (v51 == 7) {
                                    if (v49 < 0) {
                                        v69.push(("MISS").to_string());
                                    } else {
                                        for v45 in 0..v46 {
                                            v78[(v45) as usize] = 0;
                                            v24[(v45) as usize] = 0;
                                        }
                                        v78[(v49) as usize] = 1;
                                        for v74 in 0..v46 {
                                            for v71 in 0..v46 {
                                                for v33 in 0..v46 {
                                                    if ((v78[(v71) as usize] == 1) && (v37[(((v71 * 12) + v33)) as usize] == 1)) {
                                                        v78[(v33) as usize] = 1;
                                                    }
                                                }
                                            }
                                        }
                                        v30 = 0;
                                        for v45 in 0..v46 {
                                            v30 += v78[(v45) as usize];
                                        }
                                        v32 = 0;
                                        v66 = 0;
                                        for v87 in 0..v30 {
                                            v83 = (-1);
                                            for v12 in 0..v46 {
                                                if ((v78[(v12) as usize] == 1) && (v24[(v12) as usize] == 0)) {
                                                    v79 = 1;
                                                    for v33 in 0..v46 {
                                                        if ((v37[(((v12 * 12) + v33)) as usize] == 1) && (v24[(v33) as usize] == 0)) {
                                                            v79 = 0;
                                                        }
                                                    }
                                                    if (v79 == 1) {
                                                        if (v83 < 0) {
                                                            v83 = v12;
                                                        } else {
                                                            v52 = 0;
                                                            v42 = 1;
                                                            v23 = (v72[(v12) as usize]).min(v72[(v83) as usize]);
                                                            for v18 in 0..v23 {
                                                                if ((v42 == 1) && (v73[(((v12 * 80) + v18)) as usize] != v73[(((v83 * 80) + v18)) as usize])) {
                                                                    if (v73[(((v12 * 80) + v18)) as usize] < v73[(((v83 * 80) + v18)) as usize]) {
                                                                        v52 = 1;
                                                                    }
                                                                    v42 = 0;
                                                                }
                                                            }
                                                            if ((v42 == 1) && (v72[(v12) as usize] < v72[(v83) as usize])) {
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
                                            v67[(v66) as usize] = v83;
                                            v66 += 1;
                                            v24[(v83) as usize] = 1;
                                        }
                                        if (v32 == 1) {
                                            v69.push(("CYCLE").to_string());
                                        } else {
                                            v30 = 0;
                                            for v87 in 0..v66 {
                                                if (v36[(v67[(v87) as usize]) as usize] > 0) {
                                                    v30 += 1;
                                                }
                                            }
                                            v69.push(("BUILD").to_string());
                                            v69.push((v30).to_string());
                                            for v87 in 0..v66 {
                                                v45 = v67[(v87) as usize];
                                                if (v36[(v45) as usize] > 0) {
                                                    for v33 in 0..v46 {
                                                        v78[(v33) as usize] = 0;
                                                    }
                                                    v78[(v45) as usize] = 1;
                                                    for v74 in 0..v46 {
                                                        for v71 in 0..v46 {
                                                            for v33 in 0..v46 {
                                                                if ((v78[(v71) as usize] == 1) && (v37[(((v71 * 12) + v33)) as usize] == 1)) {
                                                                    v78[(v33) as usize] = 1;
                                                                }
                                                            }
                                                        }
                                                    }
                                                    v93 = 0;
                                                    for v33 in 0..v46 {
                                                        if (v78[(v33) as usize] == 1) {
                                                            v93 += v29[(v33) as usize];
                                                        }
                                                    }
                                                    v5 += 1;
                                                    v6[(v45) as usize] = v5;
                                                    v11[(v45) as usize] = v93;
                                                    v36[(v45) as usize] = 0;
                                                    v69.push((v45).to_string());
                                                    v69.push((v5).to_string());
                                                    v69.push((v93).to_string());
                                                }
                                            }
                                            v69.push(("TOTAL").to_string());
                                            v69.push((v11[(v49) as usize]).to_string());
                                        }
                                    }
                                } else {
                                    if (v51 == 8) {
                                        v30 = 0;
                                        for v45 in 0..v46 {
                                            if (v0[(v45) as usize] == 1) {
                                                v30 += 1;
                                            }
                                        }
                                        v69.push(("STATE").to_string());
                                        v69.push((v47).to_string());
                                        v69.push((v5).to_string());
                                        v69.push((v30).to_string());
                                        for v45 in 0..v46 {
                                            if (v0[(v45) as usize] == 1) {
                                                v69.push((v45).to_string());
                                                v69.push(String::new());
                                                for v18 in 0..v72[(v45) as usize] {
                                                    v69.last_mut().unwrap().push(char::from_u32((v73[(((v45 * 80) + v18)) as usize]) as u32).unwrap());
                                                }
                                                v69.push((v29[(v45) as usize]).to_string());
                                                v69.push((v70[(v45) as usize]).to_string());
                                                v69.push((v36[(v45) as usize]).to_string());
                                                v69.push((v6[(v45) as usize]).to_string());
                                                v69.push((v11[(v45) as usize]).to_string());
                                                v30 = 0;
                                                for v33 in 0..v46 {
                                                    v30 += v37[(((v45 * 12) + v33)) as usize];
                                                }
                                                v69.push((v30).to_string());
                                                for v33 in 0..v46 {
                                                    if (v37[(((v45 * 12) + v33)) as usize] == 1) {
                                                        v69.push((v33).to_string());
                                                    }
                                                }
                                            }
                                        }
                                        v30 = 0;
                                        for v1 in 0..4 {
                                            if (v2[(v1) as usize] > 0) {
                                                v30 += 1;
                                            }
                                        }
                                        v69.push(("ALIASES").to_string());
                                        v69.push((v30).to_string());
                                        for v1 in 0..4 {
                                            if (v2[(v1) as usize] > 0) {
                                                v69.push((v1).to_string());
                                                v69.push(String::new());
                                                for v18 in 0..v2[(v1) as usize] {
                                                    v69.last_mut().unwrap().push(char::from_u32((v3[(((v1 * 80) + v18)) as usize]) as u32).unwrap());
                                                }
                                            }
                                        }
                                        v30 = 0;
                                        for v85 in 0..4 {
                                            if (v9[(v85) as usize] > 0) {
                                                v30 += 1;
                                            }
                                        }
                                        v69.push(("CACHE").to_string());
                                        v69.push((v30).to_string());
                                        v62 = 0;
                                        for v87 in 0..v30 {
                                            v84 = (-1);
                                            for v85 in 0..4 {
                                                if ((v9[(v85) as usize] > 0) && (v7[(v85) as usize] > v62)) {
                                                    if ((v84 < 0) || (v7[(v85) as usize] < v7[(v84) as usize])) {
                                                        v84 = v85;
                                                    }
                                                }
                                            }
                                            v62 = v7[(v84) as usize];
                                            v69.push(String::new());
                                            for v18 in 0..v9[(v84) as usize] {
                                                v69.last_mut().unwrap().push(char::from_u32((v10[(((v84 * 80) + v18)) as usize]) as u32).unwrap());
                                            }
                                            v69.push((v8[(v84) as usize]).to_string());
                                        }
                                    } else {
                                        if (v51 == 9) {
                                            if (v49 >= 0) {
                                                v81 = 1;
                                                if (v61[(0) as usize] != v61[(1) as usize]) {
                                                    v81 = 0;
                                                } else {
                                                    for v18 in 0..v61[(0) as usize] {
                                                        if (v60[(v18) as usize] != v60[((80 + v18)) as usize]) {
                                                            v81 = 0;
                                                        }
                                                    }
                                                }
                                                v20 = 0;
                                                if (v61[(1) as usize] == 1) {
                                                    v20 = 1;
                                                }
                                                for v45 in 0..v46 {
                                                    if ((v0[(v45) as usize] == 1) && (v45 != v49)) {
                                                        v23 = (v61[(1) as usize]).min(v72[(v45) as usize]);
                                                        v41 = 1;
                                                        for v18 in 0..v23 {
                                                            if (v60[((80 + v18)) as usize] != v73[(((v45 * 80) + v18)) as usize]) {
                                                                v41 = 0;
                                                            }
                                                        }
                                                        if (v41 == 1) {
                                                            if (v61[(1) as usize] == v72[(v45) as usize]) {
                                                                v20 = 1;
                                                            } else {
                                                                if (v61[(1) as usize] < v72[(v45) as usize]) {
                                                                    if (v73[(((v45 * 80) + v23)) as usize] == 47) {
                                                                        v20 = 1;
                                                                    }
                                                                } else {
                                                                    if (v60[((80 + v23)) as usize] == 47) {
                                                                        v20 = 1;
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                                if (v81 == 1) {
                                                    v69.push(("NOOP").to_string());
                                                    v69.push((v49).to_string());
                                                } else {
                                                    if (v20 == 1) {
                                                        v69.push(("COLLISION").to_string());
                                                    } else {
                                                        v72[(v49) as usize] = v61[(1) as usize];
                                                        for v18 in 0..v61[(1) as usize] {
                                                            v73[(((v49 * 80) + v18)) as usize] = v60[((80 + v18)) as usize];
                                                        }
                                                        v70[(v49) as usize] = v57;
                                                        v17[(v49) as usize] = 1;
                                                        v56 = 1;
                                                        v69.push(("RENAMED").to_string());
                                                        v69.push((v49).to_string());
                                                    }
                                                }
                                            } else {
                                                v54 = 0;
                                                for v45 in 0..v46 {
                                                    v55[(v45) as usize] = 0;
                                                    if ((v0[(v45) as usize] == 1) && (v72[(v45) as usize] > v61[(0) as usize])) {
                                                        v50 = 1;
                                                        for v18 in 0..v61[(0) as usize] {
                                                            if (v73[(((v45 * 80) + v18)) as usize] != v60[(v18) as usize]) {
                                                                v50 = 0;
                                                            }
                                                        }
                                                        if (v73[(((v45 * 80) + v61[(0) as usize])) as usize] != 47) {
                                                            v50 = 0;
                                                        }
                                                        if (v50 == 1) {
                                                            v55[(v45) as usize] = 1;
                                                            v54 += 1;
                                                        }
                                                    }
                                                }
                                                v81 = 1;
                                                v34 = 0;
                                                if (v61[(0) as usize] != v61[(1) as usize]) {
                                                    v81 = 0;
                                                }
                                                for v18 in 0..(v61[(0) as usize]).min(v61[(1) as usize]) {
                                                    if (v60[(v18) as usize] != v60[((80 + v18)) as usize]) {
                                                        v81 = 0;
                                                    }
                                                }
                                                if (v61[(1) as usize] > v61[(0) as usize]) {
                                                    v34 = 1;
                                                    for v18 in 0..v61[(0) as usize] {
                                                        if (v60[(v18) as usize] != v60[((80 + v18)) as usize]) {
                                                            v34 = 0;
                                                        }
                                                    }
                                                    if (v60[((80 + v61[(0) as usize])) as usize] != 47) {
                                                        v34 = 0;
                                                    }
                                                }
                                                if ((v61[(0) as usize] == 1) || (v61[(1) as usize] == 1)) {
                                                    v69.push(("ROOT").to_string());
                                                } else {
                                                    if (v54 == 0) {
                                                        v69.push(("MISS").to_string());
                                                    } else {
                                                        if (v81 == 1) {
                                                            v69.push(("SAME").to_string());
                                                        } else {
                                                            if (v34 == 1) {
                                                                v69.push(("CYCLE").to_string());
                                                            } else {
                                                                v92 = 0;
                                                                for v45 in 0..v46 {
                                                                    v15[(v45) as usize] = v72[(v45) as usize];
                                                                    if (v55[(v45) as usize] == 1) {
                                                                        v15[(v45) as usize] = ((v61[(1) as usize] + v72[(v45) as usize]) - v61[(0) as usize]);
                                                                    }
                                                                    if (v15[(v45) as usize] > 64) {
                                                                        v92 = 1;
                                                                    } else {
                                                                        for v18 in 0..v15[(v45) as usize] {
                                                                            if (v55[(v45) as usize] == 0) {
                                                                                v16[(((v45 * 80) + v18)) as usize] = v73[(((v45 * 80) + v18)) as usize];
                                                                            } else {
                                                                                if (v18 < v61[(1) as usize]) {
                                                                                    v16[(((v45 * 80) + v18)) as usize] = v60[((80 + v18)) as usize];
                                                                                } else {
                                                                                    v16[(((v45 * 80) + v18)) as usize] = v73[(((((v45 * 80) + v18) - v61[(1) as usize]) + v61[(0) as usize])) as usize];
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                                for v1 in 0..4 {
                                                                    v50 = 1;
                                                                    if (v2[(v1) as usize] < v61[(0) as usize]) {
                                                                        v50 = 0;
                                                                    } else {
                                                                        for v18 in 0..v61[(0) as usize] {
                                                                            if (v3[(((v1 * 80) + v18)) as usize] != v60[(v18) as usize]) {
                                                                                v50 = 0;
                                                                            }
                                                                        }
                                                                        if ((v2[(v1) as usize] > v61[(0) as usize]) && (v3[(((v1 * 80) + v61[(0) as usize])) as usize] != 47)) {
                                                                            v50 = 0;
                                                                        }
                                                                    }
                                                                    v13[(v1) as usize] = v2[(v1) as usize];
                                                                    if (v50 == 1) {
                                                                        v13[(v1) as usize] = ((v61[(1) as usize] + v2[(v1) as usize]) - v61[(0) as usize]);
                                                                    }
                                                                    if (v13[(v1) as usize] > 64) {
                                                                        v92 = 1;
                                                                    } else {
                                                                        for v18 in 0..v13[(v1) as usize] {
                                                                            if (v50 == 0) {
                                                                                v14[(((v1 * 80) + v18)) as usize] = v3[(((v1 * 80) + v18)) as usize];
                                                                            } else {
                                                                                if (v18 < v61[(1) as usize]) {
                                                                                    v14[(((v1 * 80) + v18)) as usize] = v60[((80 + v18)) as usize];
                                                                                } else {
                                                                                    v14[(((v1 * 80) + v18)) as usize] = v3[(((((v1 * 80) + v18) - v61[(1) as usize]) + v61[(0) as usize])) as usize];
                                                                                }
                                                                            }
                                                                        }
                                                                    }
                                                                }
                                                                v20 = 0;
                                                                if (v92 == 0) {
                                                                    for v45 in 0..v46 {
                                                                        if (v0[(v45) as usize] == 1) {
                                                                            for v68 in (v45 + 1)..v46 {
                                                                                if (v0[(v68) as usize] == 1) {
                                                                                    v23 = (v15[(v45) as usize]).min(v15[(v68) as usize]);
                                                                                    v41 = 1;
                                                                                    for v18 in 0..v23 {
                                                                                        if (v16[(((v45 * 80) + v18)) as usize] != v16[(((v68 * 80) + v18)) as usize]) {
                                                                                            v41 = 0;
                                                                                        }
                                                                                    }
                                                                                    if (v41 == 1) {
                                                                                        if (v15[(v45) as usize] == v15[(v68) as usize]) {
                                                                                            v20 = 1;
                                                                                        } else {
                                                                                            if (v15[(v45) as usize] < v15[(v68) as usize]) {
                                                                                                if (v16[(((v68 * 80) + v23)) as usize] == 47) {
                                                                                                    v20 = 1;
                                                                                                }
                                                                                            } else {
                                                                                                if (v16[(((v45 * 80) + v23)) as usize] == 47) {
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
                                                                    v69.push(("LONG").to_string());
                                                                } else {
                                                                    if (v20 == 1) {
                                                                        v69.push(("COLLISION").to_string());
                                                                    } else {
                                                                        for v45 in 0..v46 {
                                                                            if (v55[(v45) as usize] == 1) {
                                                                                v72[(v45) as usize] = v15[(v45) as usize];
                                                                                for v18 in 0..v72[(v45) as usize] {
                                                                                    v73[(((v45 * 80) + v18)) as usize] = v16[(((v45 * 80) + v18)) as usize];
                                                                                }
                                                                                v70[(v45) as usize] = v57;
                                                                                v17[(v45) as usize] = 1;
                                                                            }
                                                                        }
                                                                        for v1 in 0..4 {
                                                                            v2[(v1) as usize] = v13[(v1) as usize];
                                                                            for v18 in 0..v2[(v1) as usize] {
                                                                                v3[(((v1 * 80) + v18)) as usize] = v14[(((v1 * 80) + v18)) as usize];
                                                                            }
                                                                        }
                                                                        v56 = 1;
                                                                        v69.push(("MOVED").to_string());
                                                                        v69.push((v54).to_string());
                                                                        for v45 in 0..v46 {
                                                                            if (v55[(v45) as usize] == 1) {
                                                                                v69.push((v45).to_string());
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
            for v74 in 0..v46 {
                for v71 in 0..v46 {
                    for v33 in 0..v46 {
                        if ((v37[(((v71 * 12) + v33)) as usize] == 1) && (v17[(v33) as usize] == 1)) {
                            v17[(v71) as usize] = 1;
                        }
                    }
                }
            }
            for v45 in 0..v46 {
                if ((v0[(v45) as usize] == 1) && (v17[(v45) as usize] == 1) && (v36[(v45) as usize] == 0)) {
                    v36[(v45) as usize] = v47;
                }
            }
            for v85 in 0..4 {
                v9[(v85) as usize] = 0;
            }
        }
    }
    v69.join(" ")
}
