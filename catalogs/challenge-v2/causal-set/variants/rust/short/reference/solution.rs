pub fn solve(line: &str) -> String {
    let v20: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v2: Vec<i64> = Vec::new();
    let mut v0: i64 = 0;
    let mut v3: i64 = 0;
    let mut v4: i64 = 0;
    let mut v5: i64 = 0;
    let mut v7: i64 = 0;
    let mut v9: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v13: i64 = 0;
    let mut v14: i64 = 0;
    let mut v16: i64 = 0;
    let mut v17: i64 = 0;
    let mut v18: i64 = 0;
    let mut v19: i64 = 0;
    let mut v23: i64 = 0;
    let mut v1 = [0i64; 72];
    let mut v21 = [0i64; 72];
    let mut v22 = [0i64; 6];
    v2.push(0);
    v18 = v20[(0) as usize];
    v11 = v20[(1) as usize];
    v4 = 2;
    v1.fill(0);
    v21.fill(0);
    v22.fill(0);
    v13 = 0;
    for v12 in (0)..(v11) {
        v9 = v20[(v4) as usize];
        v17 = v20[((v4 + 1)) as usize];
        v4 += 2;
        if (v9 == 0) {
            v0 = v20[(v4) as usize];
            v3 = v20[((v4 + 1)) as usize];
            v7 = v20[((v4 + 2)) as usize];
            v4 += 3;
            v5 = (((v0 * 8) + v3) - 1);
            v1[(((v17 * 24) + v5)) as usize] = (v7 + 1);
        }
        if (v9 == 1) {
            v14 = v20[(v4) as usize];
            v4 += 1;
            for v15 in (0)..(v14) {
                v5 = (((v20[(v4) as usize] * 8) + v20[((v4 + 1)) as usize]) - 1);
                v4 += 2;
                v21[(((v17 * 24) + v5)) as usize] = 1;
            }
        }
        if (v9 == 2) {
            v7 = v20[(v4) as usize];
            v4 += 1;
            for v6 in (0)..(24) {
                if (v1[(((v17 * 24) + v6)) as usize] == (v7 + 1)) {
                    v21[(((v17 * 24) + v6)) as usize] = 1;
                }
            }
        }
        if (v9 == 3) {
            v19 = v20[(v4) as usize];
            v4 += 1;
            for v6 in (0)..(24) {
                if (v1[(((v19 * 24) + v6)) as usize] != 0) {
                    v1[(((v17 * 24) + v6)) as usize] = v1[(((v19 * 24) + v6)) as usize];
                }
                if (v21[(((v19 * 24) + v6)) as usize] != 0) {
                    v21[(((v17 * 24) + v6)) as usize] = 1;
                }
            }
        }
        if (v9 == 4) {
            v13 += 1;
            v2.push(v17);
            v10 = 0;
            v16 = 0;
            for v6 in (0)..(24) {
                if (v1[(((v17 * 24) + v6)) as usize] != 0) {
                    v10 += 1;
                }
                if (v21[(((v17 * 24) + v6)) as usize] != 0) {
                    v16 += 1;
                }
            }
            v2.push(v10);
            for v6 in (0)..(24) {
                if (v1[(((v17 * 24) + v6)) as usize] != 0) {
                    v2.push((v6 / 8));
                    v2.push(((v6 % 8) + 1));
                    v2.push((v1[(((v17 * 24) + v6)) as usize] - 1));
                }
            }
            v2.push(v16);
            for v6 in (0)..(24) {
                if (v21[(((v17 * 24) + v6)) as usize] != 0) {
                    v2.push((v6 / 8));
                    v2.push(((v6 % 8) + 1));
                }
            }
            v23 = 0;
            for v8 in (0)..(6) {
                v22[(v8) as usize] = 0;
                for v6 in (0)..(24) {
                    if ((v1[(((v17 * 24) + v6)) as usize] == (v8 + 1)) && !(v21[(((v17 * 24) + v6)) as usize] != 0)) {
                        v22[(v8) as usize] = 1;
                    }
                }
                v23 += v22[(v8) as usize];
            }
            v2.push(v23);
            for v8 in (0)..(6) {
                if (v22[(v8) as usize] != 0) {
                    v2.push(v8);
                }
            }
        }
    }
    v2[(0) as usize] = v13;
    v2.push(v18);
    for v17 in (0)..(v18) {
        v2.push(v17);
        v10 = 0;
        v16 = 0;
        for v6 in (0)..(24) {
            if (v1[(((v17 * 24) + v6)) as usize] != 0) {
                v10 += 1;
            }
            if (v21[(((v17 * 24) + v6)) as usize] != 0) {
                v16 += 1;
            }
        }
        v2.push(v10);
        for v6 in (0)..(24) {
            if (v1[(((v17 * 24) + v6)) as usize] != 0) {
                v2.push((v6 / 8));
                v2.push(((v6 % 8) + 1));
                v2.push((v1[(((v17 * 24) + v6)) as usize] - 1));
            }
        }
        v2.push(v16);
        for v6 in (0)..(24) {
            if (v21[(((v17 * 24) + v6)) as usize] != 0) {
                v2.push((v6 / 8));
                v2.push(((v6 % 8) + 1));
            }
        }
        v23 = 0;
        for v8 in (0)..(6) {
            v22[(v8) as usize] = 0;
            for v6 in (0)..(24) {
                if ((v1[(((v17 * 24) + v6)) as usize] == (v8 + 1)) && !(v21[(((v17 * 24) + v6)) as usize] != 0)) {
                    v22[(v8) as usize] = 1;
                }
            }
            v23 += v22[(v8) as usize];
        }
        v2.push(v23);
        for v8 in (0)..(6) {
            if (v22[(v8) as usize] != 0) {
                v2.push(v8);
            }
        }
    }
    v2.iter().map(|value| value.to_string()).collect::<Vec<_>>().join(" ")
}
