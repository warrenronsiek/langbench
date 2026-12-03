pub fn solve(line: &str) -> String {
    let mut v26: Vec<String> = Vec::new();
    let v34: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v0: i64 = 0;
    let mut v1: i64 = 0;
    let mut v3: i64 = 0;
    let mut v4: i64 = 0;
    let mut v5: i64 = 0;
    let mut v6: i64 = 0;
    let mut v7: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v14: i64 = 0;
    let mut v18: i64 = 0;
    let mut v19: i64 = 0;
    let mut v20: i64 = 0;
    let mut v25: i64 = 0;
    let mut v27: i64 = 0;
    let mut v28: i64 = 0;
    let mut v29: i64 = 0;
    let mut v30: i64 = 0;
    let mut v33: i64 = 0;
    let mut v35: i64 = 0;
    let mut v36: i64 = 0;
    let mut v9: Vec<i64> = vec![0; 8];
    let mut v17: Vec<i64> = vec![0; 8];
    let mut v31: Vec<i64> = vec![0; 8];
    let mut v15: Vec<i64> = vec![0; 8];
    let mut v8: Vec<i64> = vec![0; 64];
    let mut v32: Vec<i64> = vec![0; 8];
    let mut v2: Vec<i64> = vec![0; 8];
    let mut v16: Vec<i64> = vec![0; 8];
    let mut v22: Vec<i64> = vec![0; 24];
    let mut v24: Vec<i64> = vec![0; 24];
    let mut v21: Vec<i64> = vec![0; 24];
    let mut v23: Vec<i64> = vec![0; 24];
    v19 = v34[(0) as usize];
    v5 = v34[(1) as usize];
    v6 = v34[(2) as usize];
    v1 = v34[(3) as usize];
    v11 = v34[(4) as usize];
    v7 = 5;
    for v18 in 0..v19 {
        v9[(v18) as usize] = v34[(v7) as usize];
        v17[(v18) as usize] = v34[((v7 + 1)) as usize];
        v31[(v18) as usize] = v34[((v7 + 2)) as usize];
        v15[(v18) as usize] = v34[((v7 + 3)) as usize];
        v7 += 4;
    }
    for v10 in 0..v11 {
        v3 = v34[(v7) as usize];
        v0 = v34[((v7 + 1)) as usize];
        v8[(((v3 * 8) + v0)) as usize] = 1;
        v7 += 2;
    }
    v30 = v19;
    v33 = 0;
    v35 = 0;
    v36 = 0;
    v20 = 0;
    while (v30 > 0) {
        for v18 in 0..v19 {
            if ((v32[(v18) as usize] == 1) && (v16[(v18) as usize] == v33)) {
                v35 -= v17[(v18) as usize];
                v36 -= v31[(v18) as usize];
                if (v2[(v18) as usize] <= v15[(v18) as usize]) {
                    if (v2[(v18) as usize] < v1) {
                        v32[(v18) as usize] = 0;
                    }
                    else {
                        v32[(v18) as usize] = 3;
                        v30 -= 1;
                    }
                }
                else {
                    v32[(v18) as usize] = 2;
                    v30 -= 1;
                }
            }
        }
        for v28 in 0..v19 {
            for v18 in 0..v19 {
                if (v32[(v18) as usize] == 0) {
                    v4 = 0;
                    for v27 in 0..v19 {
                        if (v8[(((v27 * 8) + v18)) as usize] == 1) {
                            if ((v32[(v27) as usize] == 3) || (v32[(v27) as usize] == 4)) {
                                v4 = 1;
                            }
                        }
                    }
                    if (v4 == 1) {
                        v32[(v18) as usize] = 4;
                        v30 -= 1;
                    }
                }
            }
        }
        for v18 in 0..v19 {
            if (v32[(v18) as usize] == 0) {
                v29 = 1;
                for v27 in 0..v19 {
                    if ((v8[(((v27 * 8) + v18)) as usize] == 1) && (v32[(v27) as usize] != 2)) {
                        v29 = 0;
                    }
                }
                if ((v29 == 1) && ((v35 + v17[(v18) as usize]) <= v5) && ((v36 + v31[(v18) as usize]) <= v6)) {
                    v32[(v18) as usize] = 1;
                    v2[(v18) as usize] += 1;
                    v16[(v18) as usize] = (v33 + v9[(v18) as usize]);
                    v35 += v17[(v18) as usize];
                    v36 += v31[(v18) as usize];
                    v22[(v20) as usize] = v18;
                    v24[(v20) as usize] = v33;
                    v21[(v20) as usize] = v16[(v18) as usize];
                    if (v2[(v18) as usize] <= v15[(v18) as usize]) {
                        v23[(v20) as usize] = 0;
                    }
                    else {
                        v23[(v20) as usize] = 1;
                    }
                    v20 += 1;
                }
            }
        }
        if (v30 == 0) {
            break;
        }
        v25 = 10000;
        for v18 in 0..v19 {
            if (v32[(v18) as usize] == 1) {
                v25 = (v25).min(v16[(v18) as usize]);
            }
        }
        v33 = v25;
    }
    v26.push(("L").to_string());
    v26.push((v20).to_string());
    for v14 in 0..v20 {
        v26.push((v22[(v14) as usize]).to_string());
        v26.push((v24[(v14) as usize]).to_string());
        v26.push((v21[(v14) as usize]).to_string());
        if (v23[(v14) as usize] == 1) {
            v26.push(("S").to_string());
        }
        else {
            v26.push(("F").to_string());
        }
    }
    v26.push(("|").to_string());
    v26.push((v33).to_string());
    v26.push(("|").to_string());
    for v18 in 0..v19 {
        if (v32[(v18) as usize] == 2) {
            v26.push(("S").to_string());
        }
        else {
            if (v32[(v18) as usize] == 3) {
                v26.push(("F").to_string());
            }
            else {
                v26.push(("B").to_string());
            }
        }
        v26.push((v2[(v18) as usize]).to_string());
    }
    v26.join(" ")
}
