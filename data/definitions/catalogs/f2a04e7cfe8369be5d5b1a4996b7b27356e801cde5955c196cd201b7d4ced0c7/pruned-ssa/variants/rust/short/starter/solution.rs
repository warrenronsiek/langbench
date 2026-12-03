pub fn solve(line: &str) -> String {
    let mut v25: Vec<String> = Vec::new();
    let v33: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v0: i64 = 0;
    let mut v1: i64 = 0;
    let mut v2: i64 = 0;
    let mut v3: i64 = 0;
    let mut v4: i64 = 0;
    let mut v5: i64 = 0;
    let mut v6: i64 = 0;
    let mut v13: i64 = 0;
    let mut v14: i64 = 0;
    let mut v16: i64 = 0;
    let mut v17: i64 = 0;
    let mut v22: i64 = 0;
    let mut v23: i64 = 0;
    let mut v24: i64 = 0;
    let mut v26: i64 = 0;
    let mut v28: i64 = 0;
    let mut v29: i64 = 0;
    let mut v32: i64 = 0;
    let mut v34: i64 = 0;
    let mut v35: i64 = 0;
    let mut v37: i64 = 0;
    let mut v30: Vec<i64> = vec![0; 8];
    let mut v31: Vec<i64> = vec![0; 16];
    let mut v15: Vec<i64> = vec![0; 8];
    let mut v7: Vec<i64> = vec![0; 24];
    let mut v36: Vec<i64> = vec![0; 24];
    let mut v27: Vec<i64> = vec![0; 8];
    let mut v8: Vec<i64> = vec![0; 8];
    let mut v11: Vec<i64> = vec![0; 8];
    let mut v12: Vec<i64> = vec![0; 8];
    let mut v21: Vec<i64> = vec![0; 8];
    let mut v20: Vec<i64> = vec![0; 8];
    let mut v18: Vec<i64> = vec![0; 8];
    let mut v19: Vec<i64> = vec![0; 8];
    v22 = v33[(0) as usize];
    v1 = v33[(1) as usize];
    v37 = v33[(2) as usize];
    if (v22 != 0) {
        v25.push(((-7)).to_string());
        return v25.join(" ");
    }
    v4 = 3;
    for v0 in 0..v1 {
        v30[(v0) as usize] = v33[(v4) as usize];
        v4 += 1;
        for v29 in 0..v30[(v0) as usize] {
            v31[(((v0 * 2) + v29)) as usize] = v33[(v4) as usize];
            v4 += 1;
        }
        v15[(v0) as usize] = v33[(v4) as usize];
        v4 += 1;
        for v14 in 0..v15[(v0) as usize] {
            v6 = v33[(v4) as usize];
            v35 = v33[((v4 + 1)) as usize];
            v4 += 2;
            v7[(((v0 * 3) + v14)) as usize] = v6;
            v36[(((v0 * 3) + v14)) as usize] = v35;
            v21[(v0) as usize] = (v21[(v0) as usize] | (v35 & (!v20[(v0) as usize])));
            if (v6 >= 0) {
                v20[(v0) as usize] = (v20[(v0) as usize] | (1 << v6));
            }
        }
    }
    v27[(0) as usize] = 1;
    for v17 in 0..v1 {
        for v0 in 0..v1 {
            if (v27[(v0) as usize] == 1) {
                for v29 in 0..v30[(v0) as usize] {
                    v27[(v31[(((v0 * 2) + v29)) as usize]) as usize] = 1;
                }
            }
        }
    }
    v28 = 0;
    for v0 in 0..v1 {
        if (v27[(v0) as usize] == 1) {
            v28 = (v28 | (1 << v0));
        }
    }
    for v0 in 0..v1 {
        v8[(v0) as usize] = v28;
        if (v27[(v0) as usize] == 0) {
            v8[(v0) as usize] = 0;
        }
    }
    v8[(0) as usize] = 1;
    v3 = 1;
    while (v3 == 1) {
        v3 = 0;
        for v0 in 1..v1 {
            if (v27[(v0) as usize] == 1) {
                v16 = v28;
                for v26 in 0..v1 {
                    if (v27[(v26) as usize] == 1) {
                        for v29 in 0..v30[(v26) as usize] {
                            if (v31[(((v26 * 2) + v29)) as usize] == v0) {
                                v16 = (v16 & v8[(v26) as usize]);
                            }
                        }
                    }
                }
                v34 = (v16 | (1 << v0));
                if (v34 != v8[(v0) as usize]) {
                    v8[(v0) as usize] = v34;
                    v3 = 1;
                }
            }
        }
    }
    for v0 in 0..v1 {
        v12[(v0) as usize] = (-2);
        if (v27[(v0) as usize] == 1) {
            v12[(v0) as usize] = (-1);
            for v2 in 0..v1 {
                if ((v2 != v0) && ((v8[(v0) as usize] & (1 << v2)) != 0)) {
                    v5 = 1;
                    for v23 in 0..v1 {
                        if ((v23 != v0) && (v23 != v2) && ((v8[(v0) as usize] & (1 << v23)) != 0) && ((v8[(v23) as usize] & (1 << v2)) != 0)) {
                            v5 = 0;
                        }
                    }
                    if (v5 == 1) {
                        v12[(v0) as usize] = v2;
                    }
                }
            }
            for v32 in 0..v1 {
                if ((v27[(v32) as usize] == 1) && ((v32 == v0) || ((v8[(v32) as usize] & (1 << v0)) == 0))) {
                    for v26 in 0..v1 {
                        if ((v27[(v26) as usize] == 1) && ((v8[(v26) as usize] & (1 << v0)) != 0)) {
                            for v29 in 0..v30[(v26) as usize] {
                                if (v31[(((v26 * 2) + v29)) as usize] == v32) {
                                    v11[(v0) as usize] = (v11[(v0) as usize] | (1 << v32));
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    v3 = 1;
    while (v3 == 1) {
        v3 = 0;
        for v0 in 0..v1 {
            if (v27[(v0) as usize] == 1) {
                v24 = 0;
                for v29 in 0..v30[(v0) as usize] {
                    v24 = (v24 | v18[(v31[(((v0 * 2) + v29)) as usize]) as usize]);
                }
                v13 = (v21[(v0) as usize] | (v24 & (!v20[(v0) as usize])));
                if ((v13 != v18[(v0) as usize]) || (v24 != v19[(v0) as usize])) {
                    v3 = 1;
                    v18[(v0) as usize] = v13;
                    v19[(v0) as usize] = v24;
                }
            }
        }
    }
    v25.push((v1).to_string());
    v25.push((v28).to_string());
    for v0 in 0..v1 {
        v25.push((v0).to_string());
        v25.push((v12[(v0) as usize]).to_string());
        v25.push((v8[(v0) as usize]).to_string());
        v25.push((v11[(v0) as usize]).to_string());
        v25.push((v18[(v0) as usize]).to_string());
        v25.push((v19[(v0) as usize]).to_string());
    }
    v25.join(" ")
}
