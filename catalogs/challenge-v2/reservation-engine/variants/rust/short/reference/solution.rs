pub fn solve(line: &str) -> String {
    let v25: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v0: Vec<i64> = Vec::new();
    let mut v1: i64 = 0;
    let mut v4: i64 = 0;
    let mut v5: i64 = 0;
    let mut v7: i64 = 0;
    let mut v8: i64 = 0;
    let mut v9: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v12: i64 = 0;
    let mut v15: i64 = 0;
    let mut v17: i64 = 0;
    let mut v21: i64 = 0;
    let mut v23 = [0i64; 3];
    let mut v22 = [0i64; 8];
    let mut v14 = [0i64; 8];
    let mut v24 = [0i64; 8];
    let mut v6 = [0i64; 8];
    let mut v16 = [0i64; 24];
    let mut v20 = [0i64; 128];
    let mut v26 = [0i64; 8];
    v1 = v25[(0) as usize];
    v17 = v25[(1) as usize];
    v12 = v25[(2) as usize];
    v5 = 3;
    v23.fill(0);
    v22.fill(0);
    v14.fill(0);
    v24.fill(0);
    v6.fill(0);
    v16.fill(0);
    v20.fill(0);
    v26.fill(0);
    for v2 in (0)..(v1) {
        v23[(v2) as usize] = v25[(v5) as usize];
        v5 += 1;
    }
    v0.push((v12 + 1));
    for v13 in ((-1))..(v12) {
        if (v13 >= 0) {
            v10 = v25[(v5) as usize];
            v11 = v25[((v5 + 1)) as usize];
            v4 = v25[((v5 + 2)) as usize];
            v9 = v25[((v5 + 3)) as usize];
            v15 = v25[((v5 + 4)) as usize];
            v7 = v25[((v5 + 5)) as usize];
            v5 += 6;
            for v18 in (0)..(v17) {
                if (((v22[(v18) as usize] == 1) || (v22[(v18) as usize] == 2)) && (v6[(v18) as usize] <= v11)) {
                    if (v22[(v18) as usize] == 2) {
                        for v2 in (0)..(v1) {
                            v23[(v2) as usize] += v16[(((v18 * 3) + v2)) as usize];
                        }
                    }
                    v22[(v18) as usize] = 3;
                }
            }
            if !(v20[(v4) as usize] != 0) {
                v20[(v4) as usize] = 1;
                if (v10 == 0) {
                    for v2 in (0)..(v1) {
                        v23[(v2) as usize] += v25[((v5 + v2)) as usize];
                    }
                }
                if ((v10 == 1) && (v22[(v9) as usize] == 0)) {
                    v22[(v9) as usize] = 1;
                    v14[(v9) as usize] = v15;
                    v24[(v9) as usize] = v13;
                    v6[(v9) as usize] = v7;
                    for v2 in (0)..(v1) {
                        v16[(((v9 * 3) + v2)) as usize] = v25[((v5 + v2)) as usize];
                    }
                }
                if ((v10 == 2) && ((v22[(v9) as usize] == 1) || (v22[(v9) as usize] == 2))) {
                    if (v22[(v9) as usize] == 2) {
                        for v2 in (0)..(v1) {
                            v23[(v2) as usize] += v16[(((v9 * 3) + v2)) as usize];
                        }
                    }
                    v22[(v9) as usize] = 4;
                }
                if ((v10 == 3) && (v22[(v9) as usize] == 2)) {
                    v22[(v9) as usize] = 5;
                }
            }
            v5 += v1;
            for v18 in (0)..(v17) {
                v26[(v18) as usize] = 0;
            }
            for v19 in (0)..(v17) {
                v21 = (-1);
                for v3 in (0)..(v17) {
                    if ((v22[(v3) as usize] == 1) && !(v26[(v3) as usize] != 0)) {
                        if ((v21 < 0) || (v14[(v3) as usize] < v14[(v21) as usize]) || ((v14[(v3) as usize] == v14[(v21) as usize]) && (v24[(v3) as usize] < v24[(v21) as usize]))) {
                            v21 = v3;
                        }
                    }
                }
                if (v21 >= 0) {
                    v26[(v21) as usize] = 1;
                    v8 = 1;
                    for v2 in (0)..(v1) {
                        if (v16[(((v21 * 3) + v2)) as usize] > v23[(v2) as usize]) {
                            v8 = 0;
                        }
                    }
                    if (v8 != 0) {
                        for v2 in (0)..(v1) {
                            v23[(v2) as usize] -= v16[(((v21 * 3) + v2)) as usize];
                        }
                        v22[(v21) as usize] = 2;
                    }
                }
            }
        }
        for v2 in (0)..(v1) {
            v0.push(v23[(v2) as usize]);
        }
        for v18 in (0)..(v17) {
            v0.push(v22[(v18) as usize]);
        }
    }
    v0.iter().map(|value| value.to_string()).collect::<Vec<_>>().join(" ")
}
