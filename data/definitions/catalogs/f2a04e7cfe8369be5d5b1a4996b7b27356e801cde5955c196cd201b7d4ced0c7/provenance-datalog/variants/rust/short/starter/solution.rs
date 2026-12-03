pub fn solve(line: &str) -> String {
    let mut v23: Vec<String> = Vec::new();
    let v42: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v1: i64 = 0;
    let mut v2: i64 = 0;
    let mut v3: i64 = 0;
    let mut v4: i64 = 0;
    let mut v5: i64 = 0;
    let mut v6: i64 = 0;
    let mut v7: i64 = 0;
    let mut v8: i64 = 0;
    let mut v9: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v14: i64 = 0;
    let mut v16: i64 = 0;
    let mut v17: i64 = 0;
    let mut v18: i64 = 0;
    let mut v19: i64 = 0;
    let mut v20: i64 = 0;
    let mut v21: i64 = 0;
    let mut v22: i64 = 0;
    let mut v24: i64 = 0;
    let mut v25: i64 = 0;
    let mut v26: i64 = 0;
    let mut v27: i64 = 0;
    let mut v28: i64 = 0;
    let mut v29: i64 = 0;
    let mut v30: i64 = 0;
    let mut v34: i64 = 0;
    let mut v36: i64 = 0;
    let mut v37: i64 = 0;
    let mut v38: i64 = 0;
    let mut v39: i64 = 0;
    let mut v41: i64 = 0;
    let mut v15: Vec<i64> = vec![0; 14];
    let mut v0: Vec<i64> = vec![0; 14];
    let mut v43: Vec<i64> = vec![0; 36];
    let mut v32: Vec<i64> = vec![0; 216];
    let mut v33: Vec<i64> = vec![0; 216];
    let mut v31: Vec<i64> = vec![0; 216];
    let mut v35: Vec<i64> = vec![0; 216];
    let mut v44: Vec<i64> = vec![0; 3];
    let mut v40: Vec<i64> = vec![0; 9];
    v9 = v42[(0) as usize];
    v25 = v42[(1) as usize];
    v39 = v42[(2) as usize];
    v30 = v42[(3) as usize];
    v7 = v42[(4) as usize];
    v2 = ((v25 * v9) * v9);
    v8 = 5;
    for v38 in 0..v39 {
        v24 = v42[(v8) as usize];
        v22 = v42[((v8 + 1)) as usize];
        v28 = v42[((v8 + 2)) as usize];
        v8 += 3;
        if (v24 >= 0) {
            v0[(v38) as usize] = 1;
            v15[(v38) as usize] = ((((v24 * v9) + v22) * v9) + v28);
        }
    }
    v17 = 0;
    for v29 in 0..v30 {
        v19 = v42[(v8) as usize];
        v18 = v42[((v8 + 1)) as usize];
        v20 = v42[((v8 + 2)) as usize];
        v4 = v42[((v8 + 3)) as usize];
        v8 += 4;
        for v34 in 0..(v4 * 3) {
            v40[(v34) as usize] = v42[((v8 + v34)) as usize];
        }
        v8 += (v4 * 3);
        for v16 in 0..v9 {
            v44[(0) as usize] = v16;
            for v37 in 0..v9 {
                v44[(1) as usize] = v37;
                for v41 in 0..v9 {
                    v44[(2) as usize] = v41;
                    v22 = v18;
                    v28 = v20;
                    if (v22 < 0) {
                        v22 = v44[(((-v22) - 1)) as usize];
                    }
                    if (v28 < 0) {
                        v28 = v44[(((-v28) - 1)) as usize];
                    }
                    v32[(v17) as usize] = ((((v19 * v9) + v22) * v9) + v28);
                    v33[(v17) as usize] = v4;
                    for v34 in 0..v4 {
                        v24 = v40[((v34 * 3)) as usize];
                        v22 = v40[(((v34 * 3) + 1)) as usize];
                        v28 = v40[(((v34 * 3) + 2)) as usize];
                        if (v22 < 0) {
                            v22 = v44[(((-v22) - 1)) as usize];
                        }
                        if (v28 < 0) {
                            v28 = v44[(((-v28) - 1)) as usize];
                        }
                        v3 = ((((v24 * v9) + v22) * v9) + v28);
                        if (v34 == 0) {
                            v31[(v17) as usize] = v3;
                        }
                        else {
                            v35[(v17) as usize] = v3;
                        }
                    }
                    v10 = 0;
                    for v11 in 0..v17 {
                        v14 = 1;
                        if (v32[(v11) as usize] != v32[(v17) as usize]) {
                            v14 = 0;
                        }
                        if (v33[(v11) as usize] != v33[(v17) as usize]) {
                            v14 = 0;
                        }
                        if ((v4 >= 1) && (v31[(v11) as usize] != v31[(v17) as usize])) {
                            v14 = 0;
                        }
                        if ((v4 == 2) && (v35[(v11) as usize] != v35[(v17) as usize])) {
                            v14 = 0;
                        }
                        if (v14 != 0) {
                            v10 = 1;
                        }
                    }
                    if (v10 == 0) {
                        v17 += 1;
                    }
                }
            }
        }
    }
    for v6 in 0..v7 {
        v21 = v42[(v8) as usize];
        v8 += 1;
        if (v21 == 0) {
            v38 = v42[(v8) as usize];
            v24 = v42[((v8 + 1)) as usize];
            v22 = v42[((v8 + 2)) as usize];
            v28 = v42[((v8 + 3)) as usize];
            v8 += 4;
            v0[(v38) as usize] = 1;
            v15[(v38) as usize] = ((((v24 * v9) + v22) * v9) + v28);
            v23.push(("W").to_string());
            v23.push((v38).to_string());
        }
        else {
            if (v21 == 1) {
                v38 = v42[(v8) as usize];
                v8 += 1;
                v0[(v38) as usize] = 0;
                v23.push(("D").to_string());
                v23.push((v38).to_string());
            }
            else {
                for v1 in 0..v2 {
                    v43[(v1) as usize] = 0;
                }
                for v38 in 0..v39 {
                    if (v0[(v38) as usize] != 0) {
                        v43[(v15[(v38) as usize]) as usize] = 1;
                    }
                }
                v5 = 1;
                while (v5 != 0) {
                    v5 = 0;
                    for v29 in 0..v17 {
                        v36 = 1;
                        if ((v33[(v29) as usize] >= 1) && (v43[(v31[(v29) as usize]) as usize] == 0)) {
                            v36 = 0;
                        }
                        if ((v33[(v29) as usize] == 2) && (v43[(v35[(v29) as usize]) as usize] == 0)) {
                            v36 = 0;
                        }
                        if ((v36 != 0) && (v43[(v32[(v29) as usize]) as usize] == 0)) {
                            v43[(v32[(v29) as usize]) as usize] = 1;
                            v5 = 1;
                        }
                    }
                }
                if (v21 == 3) {
                    v23.push(("S").to_string());
                    v27 = 0;
                    for v1 in 0..v2 {
                        v27 += v43[(v1) as usize];
                    }
                    v23.push((v27).to_string());
                    for v1 in 0..v2 {
                        if (v43[(v1) as usize] != 0) {
                            v23.push((v1).to_string());
                        }
                    }
                }
                else {
                    v24 = v42[(v8) as usize];
                    v22 = v42[((v8 + 1)) as usize];
                    v28 = v42[((v8 + 2)) as usize];
                    v8 += 3;
                    v26 = ((((v24 * v9) + v22) * v9) + v28);
                    if (v21 == 2) {
                        v23.push(("A").to_string());
                        v23.push((v43[(v26) as usize]).to_string());
                    }
                    else {
                        v23.push(("U").to_string());
                        v23.push((v21).to_string());
                    }
                }
            }
        }
    }
    for v1 in 0..v2 {
        v43[(v1) as usize] = 0;
    }
    for v38 in 0..v39 {
        if (v0[(v38) as usize] != 0) {
            v43[(v15[(v38) as usize]) as usize] = 1;
        }
    }
    v5 = 1;
    while (v5 != 0) {
        v5 = 0;
        for v29 in 0..v17 {
            v36 = 1;
            if ((v33[(v29) as usize] >= 1) && (v43[(v31[(v29) as usize]) as usize] == 0)) {
                v36 = 0;
            }
            if ((v33[(v29) as usize] == 2) && (v43[(v35[(v29) as usize]) as usize] == 0)) {
                v36 = 0;
            }
            if ((v36 != 0) && (v43[(v32[(v29) as usize]) as usize] == 0)) {
                v43[(v32[(v29) as usize]) as usize] = 1;
                v5 = 1;
            }
        }
    }
    v23.push(("F").to_string());
    v27 = 0;
    for v1 in 0..v2 {
        v27 += v43[(v1) as usize];
    }
    v23.push((v27).to_string());
    for v1 in 0..v2 {
        if (v43[(v1) as usize] != 0) {
            v23.push((v1).to_string());
        }
    }
    v23.join(" ")
}
