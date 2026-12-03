pub fn solve(line: &str) -> String {
    let v67: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v0: Vec<i64> = Vec::new();
    let mut v3: i64 = 0;
    let mut v7: i64 = 0;
    let mut v8: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v13: i64 = 0;
    let mut v15: i64 = 0;
    let mut v18: i64 = 0;
    let mut v22: i64 = 0;
    let mut v23: i64 = 0;
    let mut v24: i64 = 0;
    let mut v25: i64 = 0;
    let mut v26: i64 = 0;
    let mut v27: i64 = 0;
    let mut v32: i64 = 0;
    let mut v40: i64 = 0;
    let mut v50: i64 = 0;
    let mut v55: i64 = 0;
    let mut v56: i64 = 0;
    let mut v61: i64 = 0;
    let mut v66: i64 = 0;
    let mut v54 = [0i64; 2048];
    let mut v51 = [0i64; 2048];
    let mut v53 = [0i64; 2048];
    let mut v21 = [0i64; 2048];
    let mut v19 = [0i64; 2048];
    let mut v20 = [0i64; 2048];
    let mut v30 = [0i64; 2048];
    let mut v28 = [0i64; 2048];
    let mut v42 = [0i64; 2048];
    let mut v41 = [0i64; 2048];
    let mut v43 = [0i64; 4];
    let mut v49 = [0i64; 24];
    let mut v44 = [0i64; 24];
    let mut v48 = [0i64; 24];
    let mut v35 = [0i64; 5];
    let mut v33 = [0i64; 5];
    let mut v39 = [0i64; 16384];
    let mut v37 = [0i64; 16384];
    let mut v36 = [0i64; 2];
    let mut v17 = [0i64; 8192];
    let mut v16 = [0i64; 8192];
    v11 = v67[(0) as usize];
    v61 = v67[(1) as usize];
    v32 = v67[(2) as usize];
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
    for v12 in (0)..(v11) {
        v13 = v67[(v8) as usize];
        v10 = v67[((v8 + 1)) as usize];
        v8 += 2;
        if (v13 < v10) {
            v54[(v50) as usize] = v13;
            v51[(v50) as usize] = v10;
            v50 += 1;
        }
    }
    for v62 in (0)..(v61) {
        v43[(v62) as usize] = v67[(v8) as usize];
        v8 += 1;
        for v46 in (0)..(v43[(v62) as usize]) {
            v56 = ((v62 * 6) + v46);
            v49[(v56) as usize] = v67[(v8) as usize];
            v44[(v56) as usize] = v67[((v8 + 1)) as usize];
            v48[(v56) as usize] = v67[((v8 + 2)) as usize];
            v8 += 3;
        }
    }
    for v34 in (0)..(v32) {
        v35[(v34) as usize] = v67[(v8) as usize];
        v33[(v34) as usize] = v67[((v8 + 1)) as usize];
        v8 += 2;
    }
    for v62 in (0)..(v61) {
        v18 = 0;
        for v52 in (0)..(v50) {
            v22 = v53[(v52) as usize];
            v30[(0) as usize] = v54[(v52) as usize];
            v28[(0) as usize] = v51[(v52) as usize];
            v27 = 1;
            for v46 in (0)..(v43[(v62) as usize]) {
                v56 = ((v62 * 6) + v46);
                v40 = 0;
                for v29 in (0)..(v27) {
                    v13 = v30[(v29) as usize];
                    v10 = v28[(v29) as usize];
                    v26 = (v13).max((v49[(v56) as usize] - v22));
                    v25 = (v10).min((v44[(v56) as usize] - v22));
                    if (v26 < v25) {
                        v21[(v18) as usize] = v26;
                        v19[(v18) as usize] = v25;
                        v20[(v18) as usize] = (v22 + v48[(v56) as usize]);
                        v18 += 1;
                        if (v13 < v26) {
                            v42[(v40) as usize] = v13;
                            v41[(v40) as usize] = v26;
                            v40 += 1;
                        }
                        if (v25 < v10) {
                            v42[(v40) as usize] = v25;
                            v41[(v40) as usize] = v10;
                            v40 += 1;
                        }
                    }
                    else {
                        v42[(v40) as usize] = v13;
                        v41[(v40) as usize] = v10;
                        v40 += 1;
                    }
                }
                v27 = v40;
                for v29 in (0)..(v27) {
                    v30[(v29) as usize] = v42[(v29) as usize];
                    v28[(v29) as usize] = v41[(v29) as usize];
                }
            }
            for v29 in (0)..(v27) {
                v21[(v18) as usize] = v30[(v29) as usize];
                v19[(v18) as usize] = v28[(v29) as usize];
                v20[(v18) as usize] = v22;
                v18 += 1;
            }
        }
        v50 = v18;
        for v52 in (0)..(v50) {
            v54[(v52) as usize] = v21[(v52) as usize];
            v51[(v52) as usize] = v19[(v52) as usize];
            v53[(v52) as usize] = v20[(v52) as usize];
        }
    }
    for v52 in (0)..(v50) {
        v13 = v54[(v52) as usize];
        v10 = v51[(v52) as usize];
        v55 = v53[(v52) as usize];
        v56 = v36[(0) as usize];
        v39[(v56) as usize] = (v13 + v55);
        v37[(v56) as usize] = (v10 + v55);
        v36[(0) as usize] += 1;
        for v34 in (0)..(v32) {
            v24 = (v13).max((v35[(v34) as usize] - v55));
            v23 = (v10).min((v33[(v34) as usize] - v55));
            if (v24 < v23) {
                v56 = (8192 + v36[(1) as usize]);
                v39[(v56) as usize] = v24;
                v37[(v56) as usize] = v23;
                v36[(1) as usize] += 1;
            }
        }
    }
    for v31 in (0)..(2) {
        v3 = (v31 * 8192);
        v7 = v36[(v31) as usize];
        for v57 in (0)..(v7) {
            for v38 in (0)..((v7 - 1)) {
                v56 = (v3 + v38);
                if ((v39[(v56) as usize] > v39[((v56 + 1)) as usize]) || ((v39[(v56) as usize] == v39[((v56 + 1)) as usize]) && (v37[(v56) as usize] > v37[((v56 + 1)) as usize]))) {
                    v66 = v39[(v56) as usize];
                    v39[(v56) as usize] = v39[((v56 + 1)) as usize];
                    v39[((v56 + 1)) as usize] = v66;
                    v66 = v37[(v56) as usize];
                    v37[(v56) as usize] = v37[((v56 + 1)) as usize];
                    v37[((v56 + 1)) as usize] = v66;
                }
            }
        }
        v15 = 0;
        if (v7 > 0) {
            v13 = v39[(v3) as usize];
            v10 = v37[(v3) as usize];
            for v38 in (1)..(v7) {
                v56 = (v3 + v38);
                if (v39[(v56) as usize] <= v10) {
                    v10 = (v10).max(v37[(v56) as usize]);
                }
                else {
                    v17[(v15) as usize] = v13;
                    v16[(v15) as usize] = v10;
                    v15 += 1;
                    v13 = v39[(v56) as usize];
                    v10 = v37[(v56) as usize];
                }
            }
            v17[(v15) as usize] = v13;
            v16[(v15) as usize] = v10;
            v15 += 1;
        }
        v0.push(v15);
        for v38 in (0)..(v15) {
            v0.push(v17[(v38) as usize]);
            v0.push(v16[(v38) as usize]);
        }
    }
    v0.iter().map(|value| value.to_string()).collect::<Vec<_>>().join(" ")
}
