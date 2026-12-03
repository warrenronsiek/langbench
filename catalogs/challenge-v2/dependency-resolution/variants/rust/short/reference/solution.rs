pub fn solve(line: &str) -> String {
    let v41: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v0: Vec<i64> = Vec::new();
    let mut v2: i64 = 0;
    let mut v7: i64 = 0;
    let mut v9: i64 = 0;
    let mut v12: i64 = 0;
    let mut v13: i64 = 0;
    let mut v15: i64 = 0;
    let mut v16: i64 = 0;
    let mut v20: i64 = 0;
    let mut v21: i64 = 0;
    let mut v25: i64 = 0;
    let mut v29: i64 = 0;
    let mut v37: i64 = 0;
    let mut v38: i64 = 0;
    let mut v39: i64 = 0;
    let mut v40: i64 = 0;
    let mut v42: i64 = 0;
    let mut v14 = [0i64; 6];
    let mut v28 = [0i64; 6];
    let mut v26 = [0i64; 6];
    let mut v34 = [0i64; 30];
    let mut v36 = [0i64; 30];
    let mut v32 = [0i64; 30];
    let mut v35 = [0i64; 30];
    let mut v33 = [0i64; 30];
    let mut v30 = [0i64; 30];
    let mut v1 = [0i64; 6];
    let mut v24 = [0i64; 6];
    let mut v11 = [0i64; 36];
    let mut v4 = [0i64; 6];
    let mut v18 = [0i64; 6];
    v21 = v41[(0) as usize];
    v25 = v41[(1) as usize];
    v29 = v41[(2) as usize];
    v7 = 3;
    v14.fill(0);
    v28.fill(0);
    v26.fill(0);
    v34.fill(0);
    v36.fill(0);
    v32.fill(0);
    v35.fill(0);
    v33.fill(0);
    v30.fill(0);
    v1.fill(0);
    v24.fill(0);
    v11.fill(0);
    v4.fill(0);
    v18.fill(0);
    for v22 in (0)..(v21) {
        v14[(v22) as usize] = v41[(v7) as usize];
        v26[(v22) as usize] = 3;
        v7 += 1;
    }
    for v27 in (0)..(v25) {
        v20 = v41[(v7) as usize];
        v28[(v20) as usize] = (v28[(v20) as usize]).max(v41[((v7 + 1)) as usize]);
        v26[(v20) as usize] = (v26[(v20) as usize]).min(v41[((v7 + 2)) as usize]);
        v7 += 3;
    }
    for v31 in (0)..(v29) {
        v34[(v31) as usize] = v41[(v7) as usize];
        v36[(v31) as usize] = v41[((v7 + 1)) as usize];
        v32[(v31) as usize] = v41[((v7 + 2)) as usize];
        v35[(v31) as usize] = v41[((v7 + 3)) as usize];
        v33[(v31) as usize] = v41[((v7 + 4)) as usize];
        v30[(v31) as usize] = v41[((v7 + 5)) as usize];
        v7 += 6;
    }
    for v22 in (0)..(v21) {
        v1[(v22) as usize] = (-1);
    }
    v9 = 0;
    v12 = 0;
    while (v9 >= 0) {
        v15 = (v1[(v9) as usize] + 1);
        while (v15 <= 3) {
            if ((v15 == 0) || ((v14[(v9) as usize] & (1 << (v15 - 1))) != 0)) {
                break;
            }
            v15 += 1;
        }
        if (v15 > 3) {
            v1[(v9) as usize] = (-1);
            v9 -= 1;
            continue;
        }
        v1[(v9) as usize] = v15;
        v42 = 1;
        for v22 in (0)..((v9 + 1)) {
            if ((v28[(v22) as usize] > 0) && ((v1[(v22) as usize] < v28[(v22) as usize]) || (v1[(v22) as usize] > v26[(v22) as usize]))) {
                v42 = 0;
            }
        }
        for v31 in (0)..(v29) {
            v39 = v34[(v31) as usize];
            v40 = v35[(v31) as usize];
            if ((v39 <= v9) && (v40 <= v9) && (v1[(v39) as usize] == v36[(v31) as usize])) {
                v13 = (if ((v33[(v31) as usize] <= v1[(v40) as usize]) && (v1[(v40) as usize] <= v30[(v31) as usize])) { 1 } else { 0 });
                if (((v32[(v31) as usize] == 0) && !(v13 != 0)) || ((v32[(v31) as usize] == 1) && (v13 != 0))) {
                    v42 = 0;
                }
            }
        }
        if !(v42 != 0) {
            continue;
        }
        if ((v9 + 1) < v21) {
            v9 += 1;
            v1[(v9) as usize] = (-1);
            continue;
        }
        for v22 in (0)..(v21) {
            v24[(v22) as usize] = (if (v28[(v22) as usize] > 0) { 1 } else { 0 });
            v4[(v22) as usize] = 0;
        }
        for v10 in (0)..(36) {
            v11[(v10) as usize] = 0;
        }
        for v31 in (0)..(v29) {
            v39 = v34[(v31) as usize];
            v40 = v35[(v31) as usize];
            if ((v1[(v39) as usize] == v36[(v31) as usize]) && (v32[(v31) as usize] == 0)) {
                v11[(((v40 * 6) + v39)) as usize] = 1;
            }
        }
        for v6 in (0)..(v21) {
            for v8 in (0)..(v21) {
                for v19 in (0)..(v21) {
                    if ((v24[(v19) as usize] != 0) && (v11[(((v8 * 6) + v19)) as usize] != 0)) {
                        v24[(v8) as usize] = 1;
                    }
                }
            }
        }
        v38 = 0;
        for v22 in (0)..(v21) {
            if (v1[(v22) as usize] > 0) {
                v38 += 1;
                if !(v24[(v22) as usize] != 0) {
                    v42 = 0;
                }
            }
        }
        v16 = 0;
        for v3 in (0)..(v38) {
            v37 = (-1);
            for v5 in (0)..(v21) {
                if ((v1[(v5) as usize] > 0) && !(v4[(v5) as usize] != 0)) {
                    v2 = 1;
                    for v23 in (0)..(v21) {
                        if ((v11[(((v23 * 6) + v5)) as usize] != 0) && !(v4[(v23) as usize] != 0)) {
                            v2 = 0;
                        }
                    }
                    if ((v2 != 0) && (v37 < 0)) {
                        v37 = v5;
                    }
                }
            }
            if (v37 < 0) {
                v42 = 0;
            }
            else {
                v4[(v37) as usize] = 1;
                v18[(v16) as usize] = v37;
                v16 += 1;
            }
        }
        if (v42 != 0) {
            v12 = 1;
            v0.push(1);
            for v22 in (0)..(v21) {
                v0.push(v1[(v22) as usize]);
            }
            v0.push(v16);
            for v17 in (0)..(v16) {
                v0.push(v18[(v17) as usize]);
            }
            break;
        }
    }
    if !(v12 != 0) {
        v0.push(0);
    }
    v0.iter().map(|value| value.to_string()).collect::<Vec<_>>().join(" ")
}
