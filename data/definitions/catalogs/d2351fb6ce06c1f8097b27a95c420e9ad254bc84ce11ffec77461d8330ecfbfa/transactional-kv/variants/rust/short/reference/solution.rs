pub fn solve(line: &str) -> String {
    let mut v18: Vec<String> = Vec::new();
    let v28: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v0: i64 = 0;
    let mut v2: i64 = 0;
    let mut v4: i64 = 0;
    let mut v5: i64 = 0;
    let mut v6: i64 = 0;
    let mut v7: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v12: i64 = 0;
    let mut v13: i64 = 0;
    let mut v14: i64 = 0;
    let mut v15: i64 = 0;
    let mut v16: i64 = 0;
    let mut v17: i64 = 0;
    let mut v19: i64 = 0;
    let mut v26: i64 = 0;
    let mut v27: i64 = 0;
    let mut v29: i64 = 0;
    let mut v3: Vec<i64> = vec![0; 8];
    let mut v30: Vec<i64> = vec![0; 8];
    let mut v1: Vec<i64> = vec![0; 8];
    let mut v31: Vec<i64> = vec![0; 32];
    let mut v20: Vec<i64> = vec![0; 32];
    let mut v32: Vec<i64> = vec![0; 32];
    let mut v24: Vec<i64> = vec![0; 128];
    let mut v23: Vec<i64> = vec![0; 128];
    let mut v25: Vec<i64> = vec![0; 128];
    let mut v22: Vec<i64> = vec![0; 16];
    let mut v21: Vec<i64> = vec![0; 4];
    v12 = v28[(0) as usize];
    v15 = v28[(1) as usize];
    for v11 in 0..v12 {
        v3[(v11) as usize] = v28[((2 + v11)) as usize];
    }
    v6 = 0;
    v5 = (2 + v12);
    for v16 in 0..v15 {
        v13 = v28[(v5) as usize];
        v0 = v28[((v5 + 1)) as usize];
        v29 = v28[((v5 + 2)) as usize];
        v5 += 3;
        v10 = (v6 - 1);
        if (v13 == 0) {
            v18.push(("G").to_string());
            if (v6 == 0) {
                v18.push((v3[(v0) as usize]).to_string());
            }
            else {
                v20[(((v10 * 8) + v0)) as usize] = 1;
                v18.push((v31[(((v10 * 8) + v0)) as usize]).to_string());
            }
        }
        else {
            if (v13 == 1) {
                if (v6 == 0) {
                    v3[(v0) as usize] = v29;
                    v30[(v0) as usize] += 1;
                }
                else {
                    v31[(((v10 * 8) + v0)) as usize] = v29;
                    v32[(((v10 * 8) + v0)) as usize] = 1;
                }
                v18.push(("W").to_string());
            }
            else {
                if (v13 == 2) {
                    if (v6 == 4) {
                        v18.push(("LIMIT").to_string());
                    }
                    else {
                        for v11 in 0..v12 {
                            v7 = ((v6 * 8) + v11);
                            if (v6 == 0) {
                                v31[(v7) as usize] = v3[(v11) as usize];
                                v1[(v11) as usize] = v30[(v11) as usize];
                            }
                            else {
                                v31[(v7) as usize] = v31[(((v10 * 8) + v11)) as usize];
                            }
                            v20[(v7) as usize] = 0;
                            v32[(v7) as usize] = 0;
                        }
                        for v14 in 0..4 {
                            v22[(((v6 * 4) + v14)) as usize] = 0;
                        }
                        v21[(v6) as usize] = 0;
                        v6 += 1;
                        v18.push(("B").to_string());
                    }
                }
                else {
                    if (v13 == 3) {
                        if (v6 == 0) {
                            v18.push(("NONE").to_string());
                        }
                        else {
                            if (v6 > 1) {
                                for v11 in 0..v12 {
                                    v2 = ((v10 * 8) + v11);
                                    v19 = (((v10 - 1) * 8) + v11);
                                    v31[(v19) as usize] = v31[(v2) as usize];
                                    v20[(v19) as usize] = (v20[(v19) as usize]).max(v20[(v2) as usize]);
                                    v32[(v19) as usize] = (v32[(v19) as usize]).max(v32[(v2) as usize]);
                                }
                                v6 -= 1;
                                v18.push(("C").to_string());
                            }
                            else {
                                v4 = 0;
                                for v11 in 0..v12 {
                                    if (((v20[(v11) as usize] + v32[(v11) as usize]) > 0) && (v30[(v11) as usize] != v1[(v11) as usize])) {
                                        v4 = 1;
                                    }
                                }
                                if (v4 == 1) {
                                    v18.push(("CONFLICT").to_string());
                                }
                                else {
                                    for v11 in 0..v12 {
                                        if (v32[(v11) as usize] == 1) {
                                            v3[(v11) as usize] = v31[(v11) as usize];
                                            v30[(v11) as usize] += 1;
                                        }
                                    }
                                    v18.push(("C").to_string());
                                }
                                v6 = 0;
                            }
                        }
                    }
                    else {
                        if (v13 == 4) {
                            if (v6 == 0) {
                                v18.push(("NONE").to_string());
                            }
                            else {
                                v6 -= 1;
                                v18.push(("R").to_string());
                            }
                        }
                        else {
                            if (v13 == 5) {
                                if (v6 == 0) {
                                    v18.push(("NONE").to_string());
                                }
                                else {
                                    v26 = ((v10 * 4) + v0);
                                    v21[(v10) as usize] += 1;
                                    v22[(v26) as usize] = v21[(v10) as usize];
                                    for v11 in 0..v12 {
                                        v7 = ((v26 * 8) + v11);
                                        v27 = ((v10 * 8) + v11);
                                        v24[(v7) as usize] = v31[(v27) as usize];
                                        v23[(v7) as usize] = v20[(v27) as usize];
                                        v25[(v7) as usize] = v32[(v27) as usize];
                                    }
                                    v18.push(("S").to_string());
                                }
                            }
                            else {
                                if (v13 == 6) {
                                    if (v6 == 0) {
                                        v18.push(("NONE").to_string());
                                    }
                                    else {
                                        v26 = ((v10 * 4) + v0);
                                        if (v22[(v26) as usize] == 0) {
                                            v18.push(("MISS").to_string());
                                        }
                                        else {
                                            v17 = v22[(v26) as usize];
                                            for v11 in 0..v12 {
                                                v7 = ((v10 * 8) + v11);
                                                v27 = ((v26 * 8) + v11);
                                                v31[(v7) as usize] = v24[(v27) as usize];
                                                v20[(v7) as usize] = v23[(v27) as usize];
                                                v32[(v7) as usize] = v25[(v27) as usize];
                                            }
                                            for v14 in 0..4 {
                                                if (v22[(((v10 * 4) + v14)) as usize] > v17) {
                                                    v22[(((v10 * 4) + v14)) as usize] = 0;
                                                }
                                            }
                                            v18.push(("R").to_string());
                                        }
                                    }
                                }
                                else {
                                    if (v13 == 7) {
                                        v3[(v0) as usize] = v29;
                                        v30[(v0) as usize] += 1;
                                        v18.push(("W").to_string());
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    v18.push(("|").to_string());
    for v11 in 0..v12 {
        v18.push((v3[(v11) as usize]).to_string());
    }
    v18.join(" ")
}
