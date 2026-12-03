pub fn solve(line: &str) -> String {
    let v35: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v2: Vec<i64> = Vec::new();
    let mut v1: i64 = 0;
    let mut v3: i64 = 0;
    let mut v6: i64 = 0;
    let mut v7: i64 = 0;
    let mut v9: i64 = 0;
    let mut v11: i64 = 0;
    let mut v12: i64 = 0;
    let mut v14: i64 = 0;
    let mut v19: i64 = 0;
    let mut v20: i64 = 0;
    let mut v21: i64 = 0;
    let mut v24: i64 = 0;
    let mut v26: i64 = 0;
    let mut v27: i64 = 0;
    let mut v30: i64 = 0;
    let mut v34: i64 = 0;
    let mut v36: i64 = 0;
    let mut v17 = [0i64; 36];
    let mut v25 = [0i64; 6];
    let mut v33 = [0i64; 12];
    let mut v31 = [0i64; 12];
    let mut v29 = [0i64; 12];
    let mut v22 = [0i64; 12];
    let mut v23 = [0i64; 60];
    let mut v0 = [0i64; 12];
    let mut v18 = [0i64; 6];
    let mut v13 = [0i64; 12];
    let mut v8 = [0i64; 49];
    v2.push(0);
    v27 = v35[(0) as usize];
    v9 = v35[(1) as usize];
    v30 = v35[(2) as usize];
    v14 = v35[(3) as usize];
    v6 = 4;
    v17.fill(0);
    v25.fill(0);
    v33.fill(0);
    v31.fill(0);
    v29.fill(0);
    v22.fill(0);
    v23.fill(0);
    v0.fill(0);
    v18.fill(0);
    v13.fill(0);
    v8.fill(0);
    for v10 in (0)..(v9) {
        v17[(((v35[(v6) as usize] * 6) + v35[((v6 + 1)) as usize])) as usize] = 1;
        v6 += 2;
    }
    for v32 in (0)..(v30) {
        v33[(v32) as usize] = v35[(v6) as usize];
        v31[(v32) as usize] = v35[((v6 + 1)) as usize];
        v29[(v32) as usize] = v35[((v6 + 2)) as usize];
        v22[(v32) as usize] = v35[((v6 + 3)) as usize];
        v0[(v32) as usize] = 1;
        v6 += 4;
        for v21 in (0)..(v22[(v32) as usize]) {
            v23[(((v32 * 5) + v21)) as usize] = v35[(v6) as usize];
            v6 += 1;
        }
    }
    v24 = 0;
    for v15 in (0)..(v14) {
        v11 = v35[(v6) as usize];
        v12 = v35[((v6 + 1)) as usize];
        v26 = v35[((v6 + 2)) as usize];
        v20 = v35[((v6 + 3)) as usize];
        v6 += 4;
        for v19 in (0)..(v20) {
            v18[(v19) as usize] = v35[(v6) as usize];
            v6 += 1;
        }
        if (v11 == 0) {
            v17[(((v12 * 6) + v26)) as usize] = 1;
        }
        if (v11 == 1) {
            v17[(((v12 * 6) + v26)) as usize] = 0;
        }
        if (v11 == 2) {
            v0[(v12) as usize] = 1;
        }
        if (v11 == 3) {
            v0[(v12) as usize] = 0;
        }
        if (v11 == 4) {
            v24 += 1;
            for v28 in (0)..(v27) {
                v25[(v28) as usize] = (if (v28 == v12) { 1 } else { 0 });
            }
            for v5 in (0)..(v27) {
                for v28 in (0)..(v27) {
                    for v16 in (0)..(v27) {
                        if ((v25[(v28) as usize] != 0) && (v17[(((v28 * 6) + v16)) as usize] != 0)) {
                            v25[(v16) as usize] = 1;
                        }
                    }
                }
            }
            v1 = 0;
            v7 = 0;
            v36 = 0;
            for v32 in (0)..(v30) {
                v13[(v32) as usize] = 0;
                if ((v0[(v32) as usize] != 0) && (v25[(v33[(v32) as usize]) as usize] != 0) && ((v29[(v32) as usize] == v26) || (v29[(v32) as usize] == 3))) {
                    for v4 in (0)..(49) {
                        v8[(v4) as usize] = 0;
                    }
                    v21 = v22[(v32) as usize];
                    while (v21 >= 0) {
                        v19 = v20;
                        while (v19 >= 0) {
                            v3 = ((v21 * 7) + v19);
                            if (v21 == v22[(v32) as usize]) {
                                v8[(v3) as usize] = (if (v19 == v20) { 1 } else { 0 });
                            }
                            else {
                                v34 = v23[(((v32 * 5) + v21)) as usize];
                                if (v34 == 5) {
                                    v8[(v3) as usize] = (if ((v8[((((v21 + 1) * 7) + v19)) as usize] != 0) || ((v19 < v20) && (v8[((v3 + 1)) as usize] != 0))) { 1 } else { 0 });
                                }
                                else {
                                    v8[(v3) as usize] = (if ((v19 < v20) && ((v34 == 4) || (v34 == v18[(v19) as usize])) && (v8[(((((v21 + 1) * 7) + v19) + 1)) as usize] != 0)) { 1 } else { 0 });
                                }
                            }
                            v19 -= 1;
                        }
                        v21 -= 1;
                    }
                    if (v8[(0) as usize] != 0) {
                        v13[(v32) as usize] = 1;
                        v36 += 1;
                        if (v31[(v32) as usize] == 1) {
                            v1 = 1;
                        }
                        else {
                            v7 = 1;
                        }
                    }
                }
            }
            v2.push((if ((v1 != 0) && !(v7 != 0)) { 1 } else { 0 }));
            v2.push(v36);
            for v32 in (0)..(v30) {
                if (v13[(v32) as usize] != 0) {
                    v2.push(v32);
                }
            }
        }
    }
    v2[(0) as usize] = v24;
    v2.iter().map(|value| value.to_string()).collect::<Vec<_>>().join(" ")
}
