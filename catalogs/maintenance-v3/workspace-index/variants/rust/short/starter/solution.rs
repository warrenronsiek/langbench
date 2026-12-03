// Workspace index, legacy command protocol (one independent batch per line).
// First token: command count. Remaining records:
// 0 UPSERT path content; 1 REMOVE path; 2 LINK owner dependency; 3 UNLINK owner dependency;
// 4 ALIAS alias_id prefix; 5 LOOKUP path; 6 DIRTY; 7 BUILD path; 8 STATE; 9 RENAME from to.
// The implementation below is the definition of existing behavior and receipts.
// Paths are ASCII tokens. Directories are implicit; file IDs never recycle.
pub fn solve(line: &str) -> String {
    let mut v60: Vec<String> = Vec::new();
    let mut v82: Vec<i64> = Vec::new();
    let mut v81: Vec<i64> = Vec::new();
    let mut v80: Vec<i64> = Vec::new();
    let mut v15: Vec<i64> = Vec::new();
    for part in line.split_whitespace() {
        v82.push(part.parse::<i64>().unwrap_or(0));
        v81.push(v15.len() as i64); v80.push(part.len() as i64);
        v15.extend(part.bytes().map(|byte| byte as i64));
    }
    let mut v1: i64 = 0;
    let mut v4: i64 = 0;
    let mut v5: i64 = 0;
    let mut v12: i64 = 0;
    let mut v14: i64 = 0;
    let mut v16: i64 = 0;
    let mut v17: i64 = 0;
    let mut v18: i64 = 0;
    let mut v19: i64 = 0;
    let mut v21: i64 = 0;
    let mut v22: i64 = 0;
    let mut v23: i64 = 0;
    let mut v26: i64 = 0;
    let mut v27: i64 = 0;
    let mut v28: i64 = 0;
    let mut v29: i64 = 0;
    let mut v30: i64 = 0;
    let mut v36: i64 = 0;
    let mut v37: i64 = 0;
    let mut v39: i64 = 0;
    let mut v40: i64 = 0;
    let mut v41: i64 = 0;
    let mut v42: i64 = 0;
    let mut v43: i64 = 0;
    let mut v44: i64 = 0;
    let mut v45: i64 = 0;
    let mut v46: i64 = 0;
    let mut v47: i64 = 0;
    let mut v48: i64 = 0;
    let mut v49: i64 = 0;
    let mut v51: i64 = 0;
    let mut v54: i64 = 0;
    let mut v55: i64 = 0;
    let mut v56: i64 = 0;
    let mut v58: i64 = 0;
    let mut v62: i64 = 0;
    let mut v65: i64 = 0;
    let mut v66: i64 = 0;
    let mut v67: i64 = 0;
    let mut v68: i64 = 0;
    let mut v70: i64 = 0;
    let mut v72: i64 = 0;
    let mut v73: i64 = 0;
    let mut v74: i64 = 0;
    let mut v75: i64 = 0;
    let mut v76: i64 = 0;
    let mut v78: i64 = 0;
    let mut v79: i64 = 0;
    let mut v83: i64 = 0;
    let mut v84: i64 = 0;
    let mut v0: Vec<i64> = vec![0; 12];
    let mut v64: Vec<i64> = vec![0; 960];
    let mut v63: Vec<i64> = vec![0; 12];
    let mut v25: Vec<i64> = vec![0; 12];
    let mut v61: Vec<i64> = vec![0; 12];
    let mut v31: Vec<i64> = vec![0; 12];
    let mut v6: Vec<i64> = vec![0; 12];
    let mut v11: Vec<i64> = vec![0; 12];
    let mut v32: Vec<i64> = vec![0; 144];
    let mut v3: Vec<i64> = vec![0; 320];
    let mut v2: Vec<i64> = vec![0; 4];
    let mut v10: Vec<i64> = vec![0; 320];
    let mut v9: Vec<i64> = vec![0; 4];
    let mut v8: Vec<i64> = vec![0; 4];
    let mut v7: Vec<i64> = vec![0; 4];
    let mut v13: Vec<i64> = vec![0; 12];
    let mut v57: Vec<i64> = vec![0; 2];
    let mut v52: Vec<i64> = vec![0; 160];
    let mut v53: Vec<i64> = vec![0; 2];
    let mut v71: Vec<i64> = vec![0; 2];
    let mut v38: Vec<i64> = vec![0; 192];
    let mut v50: Vec<i64> = vec![0; 192];
    let mut v24: Vec<i64> = vec![0; 96];
    let mut v69: Vec<i64> = vec![0; 12];
    let mut v20: Vec<i64> = vec![0; 12];
    let mut v59: Vec<i64> = vec![0; 12];
    let mut v85: Vec<i64> = vec![0; 12];
    v17 = v82[(0) as usize];
    v27 = 1;
    v42 = 0;
    v5 = 0;
    v41 = 0;
    v47 = 0;
    for v18 in 0..v17 {
        v45 = v82[(v27) as usize];
        v27 += 1;
        v56 = 0;
        v4 = 0;
        if (v45 == 0) {
            v57[(0) as usize] = v27;
            v4 = v82[((v27 + 1)) as usize];
            v56 = 1;
            v27 += 2;
        } else {
            if ((v45 == 1) || (v45 == 5) || (v45 == 7)) {
                v57[(0) as usize] = v27;
                v56 = 1;
                v27 += 1;
            } else {
                if ((v45 == 2) || (v45 == 3) || (v45 == 9)) {
                    v57[(0) as usize] = v27;
                    v57[(1) as usize] = (v27 + 1);
                    v56 = 2;
                    v27 += 2;
                } else {
                    if (v45 == 4) {
                        v4 = v82[(v27) as usize];
                        v57[(0) as usize] = (v27 + 1);
                        v56 = 1;
                        v27 += 2;
                    }
                }
            }
        }
        v84 = 1;
        for v55 in 0..v56 {
            v79 = v57[(v55) as usize];
            v68 = v81[(v79) as usize];
            v67 = v80[(v79) as usize];
            v39 = 0;
            v66 = 0;
            if (v15[(v68) as usize] == 64) {
                v1 = (v15[((v68 + 1)) as usize] - 48);
                if (v2[(v1) as usize] == 0) {
                    v84 = 0;
                } else {
                    for v14 in 0..v2[(v1) as usize] {
                        v38[(v39) as usize] = v3[(((v1 * 80) + v14)) as usize];
                        v39 += 1;
                    }
                }
                v66 = 2;
            }
            for v14 in v66..v67 {
                v38[(v39) as usize] = v15[((v68 + v14)) as usize];
                v39 += 1;
            }
            v51 = 1;
            v50[(0) as usize] = 47;
            v21 = 0;
            v73 = 0;
            while (v73 < v39) {
                if (v38[(v73) as usize] == 47) {
                    v73 += 1;
                    continue;
                }
                v23 = v73;
                while ((v73 < v39) && (v38[(v73) as usize] != 47)) {
                    v73 += 1;
                }
                v22 = (v73 - v23);
                if ((v22 == 1) && (v38[(v23) as usize] == 46)) {
                    continue;
                }
                if ((v22 == 2) && (v38[(v23) as usize] == 46) && (v38[((v23 + 1)) as usize] == 46)) {
                    if (v21 > 0) {
                        v21 -= 1;
                        v51 = v24[(v21) as usize];
                    }
                    continue;
                }
                v24[(v21) as usize] = v51;
                v21 += 1;
                if (v51 > 1) {
                    v50[(v51) as usize] = 47;
                    v51 += 1;
                }
                for v14 in v23..(v23 + v22) {
                    v50[(v51) as usize] = v38[(v14) as usize];
                    v51 += 1;
                }
            }
            if (v51 > 64) {
                v84 = 0;
            } else {
                v53[(v55) as usize] = v51;
                for v14 in 0..v51 {
                    v52[(((v55 * 80) + v14)) as usize] = v50[(v14) as usize];
                }
            }
            v71[(v55) as usize] = (-1);
            for v40 in 0..v41 {
                v36 = 1;
                if ((v0[(v40) as usize] == 0) || (v63[(v40) as usize] != v51)) {
                    v36 = 0;
                } else {
                    for v14 in 0..v51 {
                        if (v64[(((v40 * 80) + v14)) as usize] != v50[(v14) as usize]) {
                            v36 = 0;
                        }
                    }
                }
                if (v36 == 1) {
                    v71[(v55) as usize] = v40;
                }
            }
        }
        for v40 in 0..v41 {
            v13[(v40) as usize] = 0;
        }
        v48 = 0;
        v49 = (v42 + 1);
        if (v84 == 0) {
            v60.push(("ERR").to_string());
            continue;
        }
        v44 = (-1);
        if (v56 > 0) {
            v44 = v71[(0) as usize];
        }
        if (v45 == 0) {
            v16 = 0;
            if (v53[(0) as usize] == 1) {
                v16 = 1;
            }
            if (v44 < 0) {
                for v40 in 0..v41 {
                    if (v0[(v40) as usize] == 1) {
                        v19 = (v53[(0) as usize]).min(v63[(v40) as usize]);
                        v36 = 1;
                        for v14 in 0..v19 {
                            if (v52[(v14) as usize] != v64[(((v40 * 80) + v14)) as usize]) {
                                v36 = 0;
                            }
                        }
                        if (v36 == 1) {
                            if ((v53[(0) as usize] < v63[(v40) as usize]) && (v64[(((v40 * 80) + v19)) as usize] == 47)) {
                                v16 = 1;
                            }
                            if ((v63[(v40) as usize] < v53[(0) as usize]) && (v52[(v19) as usize] == 47)) {
                                v16 = 1;
                            }
                        }
                    }
                }
            }
            if (v16 == 1) {
                v60.push(("COLLISION").to_string());
            } else {
                if ((v44 < 0) && (v41 == 12)) {
                    v60.push(("FULL").to_string());
                } else {
                    if ((v44 >= 0) && (v25[(v44) as usize] == v4)) {
                        v60.push(("NOOP").to_string());
                        v60.push((v44).to_string());
                    } else {
                        if (v44 < 0) {
                            v44 = v41;
                            v41 += 1;
                            v0[(v44) as usize] = 1;
                            v63[(v44) as usize] = v53[(0) as usize];
                            for v14 in 0..v53[(0) as usize] {
                                v64[(((v44 * 80) + v14)) as usize] = v52[(v14) as usize];
                            }
                        }
                        v25[(v44) as usize] = v4;
                        v61[(v44) as usize] = v49;
                        v13[(v44) as usize] = 1;
                        v48 = 1;
                        v60.push(("PUT").to_string());
                        v60.push((v44).to_string());
                    }
                }
            }
        } else {
            if (v45 == 1) {
                if (v44 < 0) {
                    v60.push(("MISS").to_string());
                } else {
                    v13[(v44) as usize] = 1;
                    for v40 in 0..v41 {
                        if (v32[(((v40 * 12) + v44)) as usize] == 1) {
                            v13[(v40) as usize] = 1;
                            v61[(v40) as usize] = v49;
                        }
                        v32[(((v40 * 12) + v44)) as usize] = 0;
                        v32[(((v44 * 12) + v40)) as usize] = 0;
                    }
                    v0[(v44) as usize] = 0;
                    v48 = 1;
                    v60.push(("REMOVE").to_string());
                    v60.push((v44).to_string());
                }
            } else {
                if ((v45 == 2) || (v45 == 3)) {
                    v29 = v71[(1) as usize];
                    if ((v44 < 0) || (v29 < 0)) {
                        v60.push(("MISS").to_string());
                    } else {
                        v30 = 0;
                        if (v45 == 2) {
                            v30 = 1;
                        }
                        if (v32[(((v44 * 12) + v29)) as usize] == v30) {
                            v60.push(("NOOP").to_string());
                        } else {
                            v32[(((v44 * 12) + v29)) as usize] = v30;
                            v61[(v44) as usize] = v49;
                            v13[(v44) as usize] = 1;
                            v48 = 1;
                            v60.push(("EDGE").to_string());
                        }
                        v60.push((v44).to_string());
                        v60.push((v29).to_string());
                    }
                } else {
                    if (v45 == 4) {
                        v36 = 1;
                        if (v2[(v4) as usize] != v53[(0) as usize]) {
                            v36 = 0;
                        } else {
                            for v14 in 0..v53[(0) as usize] {
                                if (v3[(((v4 * 80) + v14)) as usize] != v52[(v14) as usize]) {
                                    v36 = 0;
                                }
                            }
                        }
                        if (v36 == 1) {
                            v60.push(("NOOP").to_string());
                        } else {
                            v2[(v4) as usize] = v53[(0) as usize];
                            for v14 in 0..v53[(0) as usize] {
                                v3[(((v4 * 80) + v14)) as usize] = v52[(v14) as usize];
                            }
                            v48 = 1;
                            v60.push(("ALIAS").to_string());
                        }
                        v60.push((v4).to_string());
                    } else {
                        if (v45 == 5) {
                            v43 = (-1);
                            for v76 in 0..4 {
                                v36 = 1;
                                if (v9[(v76) as usize] != v53[(0) as usize]) {
                                    v36 = 0;
                                } else {
                                    for v14 in 0..v53[(0) as usize] {
                                        if (v10[(((v76 * 80) + v14)) as usize] != v52[(v14) as usize]) {
                                            v36 = 0;
                                        }
                                    }
                                }
                                if (v36 == 1) {
                                    v43 = v76;
                                }
                            }
                            v47 += 1;
                            v60.push(("LOOK").to_string());
                            if (v43 >= 0) {
                                v60.push((v8[(v43) as usize]).to_string());
                                v60.push(("HIT").to_string());
                            } else {
                                v60.push((v44).to_string());
                                v60.push(("MISS").to_string());
                                for v76 in 0..4 {
                                    if ((v9[(v76) as usize] == 0) && (v43 < 0)) {
                                        v43 = v76;
                                    }
                                }
                                if (v43 < 0) {
                                    v43 = 0;
                                    for v76 in 0..4 {
                                        if (v7[(v76) as usize] < v7[(v43) as usize]) {
                                            v43 = v76;
                                        }
                                    }
                                }
                                v9[(v43) as usize] = v53[(0) as usize];
                                v8[(v43) as usize] = v44;
                                for v14 in 0..v53[(0) as usize] {
                                    v10[(((v43 * 80) + v14)) as usize] = v52[(v14) as usize];
                                }
                            }
                            v7[(v43) as usize] = v47;
                        } else {
                            if (v45 == 6) {
                                v26 = 0;
                                for v40 in 0..v41 {
                                    v85[(v40) as usize] = 0;
                                    if ((v0[(v40) as usize] == 1) && (v31[(v40) as usize] > 0)) {
                                        v26 += 1;
                                    }
                                }
                                v60.push(("DIRTY").to_string());
                                v60.push((v26).to_string());
                                for v78 in 0..v26 {
                                    v74 = (-1);
                                    for v12 in 0..v41 {
                                        if ((v0[(v12) as usize] == 1) && (v31[(v12) as usize] > 0) && (v85[(v12) as usize] == 0)) {
                                            if (v74 < 0) {
                                                v74 = v12;
                                            } else {
                                                v46 = 0;
                                                v37 = 1;
                                                v19 = (v63[(v12) as usize]).min(v63[(v74) as usize]);
                                                for v14 in 0..v19 {
                                                    if ((v37 == 1) && (v64[(((v12 * 80) + v14)) as usize] != v64[(((v74 * 80) + v14)) as usize])) {
                                                        if (v64[(((v12 * 80) + v14)) as usize] < v64[(((v74 * 80) + v14)) as usize]) {
                                                            v46 = 1;
                                                        }
                                                        v37 = 0;
                                                    }
                                                }
                                                if ((v37 == 1) && (v63[(v12) as usize] < v63[(v74) as usize])) {
                                                    v46 = 1;
                                                }
                                                if ((v31[(v12) as usize] < v31[(v74) as usize]) || ((v31[(v12) as usize] == v31[(v74) as usize]) && (v46 == 1))) {
                                                    v74 = v12;
                                                }
                                            }
                                        }
                                    }
                                    v85[(v74) as usize] = 1;
                                    v60.push((v74).to_string());
                                    v60.push((v31[(v74) as usize]).to_string());
                                    v60.push((v61[(v74) as usize]).to_string());
                                    v60.push(String::new());
                                    for v14 in 0..v63[(v74) as usize] {
                                        v60.last_mut().unwrap().push(char::from_u32((v64[(((v74 * 80) + v14)) as usize]) as u32).unwrap());
                                    }
                                }
                            } else {
                                if (v45 == 7) {
                                    if (v44 < 0) {
                                        v60.push(("MISS").to_string());
                                    } else {
                                        for v40 in 0..v41 {
                                            v69[(v40) as usize] = 0;
                                            v20[(v40) as usize] = 0;
                                        }
                                        v69[(v44) as usize] = 1;
                                        for v65 in 0..v41 {
                                            for v62 in 0..v41 {
                                                for v29 in 0..v41 {
                                                    if ((v69[(v62) as usize] == 1) && (v32[(((v62 * 12) + v29)) as usize] == 1)) {
                                                        v69[(v29) as usize] = 1;
                                                    }
                                                }
                                            }
                                        }
                                        v26 = 0;
                                        for v40 in 0..v41 {
                                            v26 += v69[(v40) as usize];
                                        }
                                        v28 = 0;
                                        v58 = 0;
                                        for v78 in 0..v26 {
                                            v74 = (-1);
                                            for v12 in 0..v41 {
                                                if ((v69[(v12) as usize] == 1) && (v20[(v12) as usize] == 0)) {
                                                    v70 = 1;
                                                    for v29 in 0..v41 {
                                                        if ((v32[(((v12 * 12) + v29)) as usize] == 1) && (v20[(v29) as usize] == 0)) {
                                                            v70 = 0;
                                                        }
                                                    }
                                                    if (v70 == 1) {
                                                        if (v74 < 0) {
                                                            v74 = v12;
                                                        } else {
                                                            v46 = 0;
                                                            v37 = 1;
                                                            v19 = (v63[(v12) as usize]).min(v63[(v74) as usize]);
                                                            for v14 in 0..v19 {
                                                                if ((v37 == 1) && (v64[(((v12 * 80) + v14)) as usize] != v64[(((v74 * 80) + v14)) as usize])) {
                                                                    if (v64[(((v12 * 80) + v14)) as usize] < v64[(((v74 * 80) + v14)) as usize]) {
                                                                        v46 = 1;
                                                                    }
                                                                    v37 = 0;
                                                                }
                                                            }
                                                            if ((v37 == 1) && (v63[(v12) as usize] < v63[(v74) as usize])) {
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
                                            v59[(v58) as usize] = v74;
                                            v58 += 1;
                                            v20[(v74) as usize] = 1;
                                        }
                                        if (v28 == 1) {
                                            v60.push(("CYCLE").to_string());
                                        } else {
                                            v26 = 0;
                                            for v78 in 0..v58 {
                                                if (v31[(v59[(v78) as usize]) as usize] > 0) {
                                                    v26 += 1;
                                                }
                                            }
                                            v60.push(("BUILD").to_string());
                                            v60.push((v26).to_string());
                                            for v78 in 0..v58 {
                                                v40 = v59[(v78) as usize];
                                                if (v31[(v40) as usize] > 0) {
                                                    for v29 in 0..v41 {
                                                        v69[(v29) as usize] = 0;
                                                    }
                                                    v69[(v40) as usize] = 1;
                                                    for v65 in 0..v41 {
                                                        for v62 in 0..v41 {
                                                            for v29 in 0..v41 {
                                                                if ((v69[(v62) as usize] == 1) && (v32[(((v62 * 12) + v29)) as usize] == 1)) {
                                                                    v69[(v29) as usize] = 1;
                                                                }
                                                            }
                                                        }
                                                    }
                                                    v83 = 0;
                                                    for v29 in 0..v41 {
                                                        if (v69[(v29) as usize] == 1) {
                                                            v83 += v25[(v29) as usize];
                                                        }
                                                    }
                                                    v5 += 1;
                                                    v6[(v40) as usize] = v5;
                                                    v11[(v40) as usize] = v83;
                                                    v31[(v40) as usize] = 0;
                                                    v60.push((v40).to_string());
                                                    v60.push((v5).to_string());
                                                    v60.push((v83).to_string());
                                                }
                                            }
                                            v60.push(("TOTAL").to_string());
                                            v60.push((v11[(v44) as usize]).to_string());
                                        }
                                    }
                                } else {
                                    if (v45 == 8) {
                                        v26 = 0;
                                        for v40 in 0..v41 {
                                            if (v0[(v40) as usize] == 1) {
                                                v26 += 1;
                                            }
                                        }
                                        v60.push(("STATE").to_string());
                                        v60.push((v42).to_string());
                                        v60.push((v5).to_string());
                                        v60.push((v26).to_string());
                                        for v40 in 0..v41 {
                                            if (v0[(v40) as usize] == 1) {
                                                v60.push((v40).to_string());
                                                v60.push(String::new());
                                                for v14 in 0..v63[(v40) as usize] {
                                                    v60.last_mut().unwrap().push(char::from_u32((v64[(((v40 * 80) + v14)) as usize]) as u32).unwrap());
                                                }
                                                v60.push((v25[(v40) as usize]).to_string());
                                                v60.push((v61[(v40) as usize]).to_string());
                                                v60.push((v31[(v40) as usize]).to_string());
                                                v60.push((v6[(v40) as usize]).to_string());
                                                v60.push((v11[(v40) as usize]).to_string());
                                                v26 = 0;
                                                for v29 in 0..v41 {
                                                    v26 += v32[(((v40 * 12) + v29)) as usize];
                                                }
                                                v60.push((v26).to_string());
                                                for v29 in 0..v41 {
                                                    if (v32[(((v40 * 12) + v29)) as usize] == 1) {
                                                        v60.push((v29).to_string());
                                                    }
                                                }
                                            }
                                        }
                                        v26 = 0;
                                        for v1 in 0..4 {
                                            if (v2[(v1) as usize] > 0) {
                                                v26 += 1;
                                            }
                                        }
                                        v60.push(("ALIASES").to_string());
                                        v60.push((v26).to_string());
                                        for v1 in 0..4 {
                                            if (v2[(v1) as usize] > 0) {
                                                v60.push((v1).to_string());
                                                v60.push(String::new());
                                                for v14 in 0..v2[(v1) as usize] {
                                                    v60.last_mut().unwrap().push(char::from_u32((v3[(((v1 * 80) + v14)) as usize]) as u32).unwrap());
                                                }
                                            }
                                        }
                                        v26 = 0;
                                        for v76 in 0..4 {
                                            if (v9[(v76) as usize] > 0) {
                                                v26 += 1;
                                            }
                                        }
                                        v60.push(("CACHE").to_string());
                                        v60.push((v26).to_string());
                                        v54 = 0;
                                        for v78 in 0..v26 {
                                            v75 = (-1);
                                            for v76 in 0..4 {
                                                if ((v9[(v76) as usize] > 0) && (v7[(v76) as usize] > v54)) {
                                                    if ((v75 < 0) || (v7[(v76) as usize] < v7[(v75) as usize])) {
                                                        v75 = v76;
                                                    }
                                                }
                                            }
                                            v54 = v7[(v75) as usize];
                                            v60.push(String::new());
                                            for v14 in 0..v9[(v75) as usize] {
                                                v60.last_mut().unwrap().push(char::from_u32((v10[(((v75 * 80) + v14)) as usize]) as u32).unwrap());
                                            }
                                            v60.push((v8[(v75) as usize]).to_string());
                                        }
                                    } else {
                                        if (v45 == 9) {
                                            if (v44 < 0) {
                                                v60.push(("MISS").to_string());
                                            } else {
                                                v72 = 1;
                                                if (v53[(0) as usize] != v53[(1) as usize]) {
                                                    v72 = 0;
                                                } else {
                                                    for v14 in 0..v53[(0) as usize] {
                                                        if (v52[(v14) as usize] != v52[((80 + v14)) as usize]) {
                                                            v72 = 0;
                                                        }
                                                    }
                                                }
                                                v16 = 0;
                                                if (v53[(1) as usize] == 1) {
                                                    v16 = 1;
                                                }
                                                for v40 in 0..v41 {
                                                    if ((v0[(v40) as usize] == 1) && (v40 != v44)) {
                                                        v19 = (v53[(1) as usize]).min(v63[(v40) as usize]);
                                                        v36 = 1;
                                                        for v14 in 0..v19 {
                                                            if (v52[((80 + v14)) as usize] != v64[(((v40 * 80) + v14)) as usize]) {
                                                                v36 = 0;
                                                            }
                                                        }
                                                        if (v36 == 1) {
                                                            if (v53[(1) as usize] == v63[(v40) as usize]) {
                                                                v16 = 1;
                                                            } else {
                                                                if (v53[(1) as usize] < v63[(v40) as usize]) {
                                                                    if (v64[(((v40 * 80) + v19)) as usize] == 47) {
                                                                        v16 = 1;
                                                                    }
                                                                } else {
                                                                    if (v52[((80 + v19)) as usize] == 47) {
                                                                        v16 = 1;
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                                if (v72 == 1) {
                                                    v60.push(("NOOP").to_string());
                                                    v60.push((v44).to_string());
                                                } else {
                                                    if (v16 == 1) {
                                                        v60.push(("COLLISION").to_string());
                                                    } else {
                                                        v63[(v44) as usize] = v53[(1) as usize];
                                                        for v14 in 0..v53[(1) as usize] {
                                                            v64[(((v44 * 80) + v14)) as usize] = v52[((80 + v14)) as usize];
                                                        }
                                                        v61[(v44) as usize] = v49;
                                                        v13[(v44) as usize] = 1;
                                                        v48 = 1;
                                                        v60.push(("RENAMED").to_string());
                                                        v60.push((v44).to_string());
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
            for v65 in 0..v41 {
                for v62 in 0..v41 {
                    for v29 in 0..v41 {
                        if ((v32[(((v62 * 12) + v29)) as usize] == 1) && (v13[(v29) as usize] == 1)) {
                            v13[(v62) as usize] = 1;
                        }
                    }
                }
            }
            for v40 in 0..v41 {
                if ((v0[(v40) as usize] == 1) && (v13[(v40) as usize] == 1) && (v31[(v40) as usize] == 0)) {
                    v31[(v40) as usize] = v42;
                }
            }
            for v76 in 0..4 {
                v9[(v76) as usize] = 0;
            }
        }
    }
    v60.join(" ")
}
