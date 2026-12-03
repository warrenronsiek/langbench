pub fn solve(line: &str) -> String {
    let mut v29: Vec<String> = Vec::new();
    let v42: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v0: i64 = 0;
    let mut v1: i64 = 0;
    let mut v2: i64 = 0;
    let mut v6: i64 = 0;
    let mut v7: i64 = 0;
    let mut v9: i64 = 0;
    let mut v10: i64 = 0;
    let mut v16: i64 = 0;
    let mut v20: i64 = 0;
    let mut v21: i64 = 0;
    let mut v23: i64 = 0;
    let mut v24: i64 = 0;
    let mut v25: i64 = 0;
    let mut v26: i64 = 0;
    let mut v27: i64 = 0;
    let mut v28: i64 = 0;
    let mut v30: i64 = 0;
    let mut v31: i64 = 0;
    let mut v32: i64 = 0;
    let mut v33: i64 = 0;
    let mut v34: i64 = 0;
    let mut v35: i64 = 0;
    let mut v36: i64 = 0;
    let mut v37: i64 = 0;
    let mut v40: i64 = 0;
    let mut v41: i64 = 0;
    let mut v43: i64 = 0;
    let mut v44: i64 = 0;
    let mut v8: Vec<i64> = vec![0; 6];
    let mut v22: Vec<i64> = vec![0; 6];
    let mut v17: Vec<i64> = vec![0; 6];
    let mut v18: Vec<i64> = vec![0; 96];
    let mut v19: Vec<i64> = vec![0; 6];
    let mut v4: Vec<i64> = vec![0; 6];
    let mut v5: Vec<i64> = vec![0; 6];
    let mut v3: Vec<i64> = vec![0; 6];
    let mut v11: Vec<i64> = vec![0; 6];
    let mut v15: Vec<i64> = vec![0; 6];
    let mut v14: Vec<i64> = vec![0; 6];
    let mut v39: Vec<i64> = vec![0; 32];
    let mut v38: Vec<i64> = vec![0; 32];
    v7 = v42[(0) as usize];
    v27 = v42[(1) as usize];
    for v6 in 0..v7 {
        v22[(v6) as usize] = v42[((2 + v6)) as usize];
    }
    v10 = (2 + v7);
    for v28 in 0..v27 {
        v35 = v42[(v10) as usize];
        v30 = v42[((v10 + 1)) as usize];
        v31 = (v10 + 2);
        v10 = (v31 + v30);
        v9 = 0;
        if (v35 == 0) {
            v6 = v42[(v31) as usize];
            v8[(v6) as usize] = 0;
            v22[(v6) as usize] = v42[((v31 + 1)) as usize];
            v17[(v6) as usize] = 0;
            v19[(v6) as usize] += 1;
            v9 = (1 << v6);
            v29.push(("W").to_string());
            v29.push((v6).to_string());
            v29.push((v19[(v6) as usize]).to_string());
        }
        else {
            if (v35 == 1) {
                v6 = v42[(v31) as usize];
                v8[(v6) as usize] = 1;
                v17[(v6) as usize] = v42[((v31 + 1)) as usize];
                for v41 in 0..v17[(v6) as usize] {
                    v18[(((v6 * 16) + v41)) as usize] = v42[(((v31 + 2) + v41)) as usize];
                }
                v19[(v6) as usize] += 1;
                v9 = (1 << v6);
                v29.push(("W").to_string());
                v29.push((v6).to_string());
                v29.push((v19[(v6) as usize]).to_string());
            }
            else {
                if (v35 == 2) {
                    v33 = v42[(v31) as usize];
                }
                else {
                    if ((v35 == 3) || (v35 == 5)) {
                        v9 = 0;
                    }
                    else {
                        if (v35 == 4) {
                            v6 = v42[(v31) as usize];
                            v29.push(("C").to_string());
                            if (v19[(v6) as usize] == v42[((v31 + 1)) as usize]) {
                                v8[(v6) as usize] = 0;
                                v22[(v6) as usize] = v42[((v31 + 2)) as usize];
                                v17[(v6) as usize] = 0;
                                v19[(v6) as usize] += 1;
                                v9 = (1 << v6);
                                v29.push((1).to_string());
                            }
                            else {
                                v29.push((0).to_string());
                            }
                            v29.push((v19[(v6) as usize]).to_string());
                        }
                        else {
                            v29.push(("U").to_string());
                            v29.push((v35).to_string());
                        }
                    }
                }
            }
        }
        for v6 in 0..v7 {
            v11[(v6) as usize] = (1 << v6);
            if (v8[(v6) as usize] == 1) {
                for v41 in 0..v17[(v6) as usize] {
                    v40 = v18[(((v6 * 16) + v41)) as usize];
                    if ((v40 >= 100) && (v40 < (100 + v7))) {
                        v11[(v6) as usize] |= (1 << (v40 - 100));
                    }
                }
            }
        }
        for v32 in 0..v7 {
            for v6 in 0..v7 {
                if ((v11[(v6) as usize] & (1 << v32)) != 0) {
                    v11[(v6) as usize] |= v11[(v32) as usize];
                }
            }
        }
        if (v35 == 2) {
            for v6 in 0..v7 {
                v14[(v6) as usize] = 0;
                v15[(v6) as usize] = 0;
                if (v8[(v6) as usize] == 0) {
                    v14[(v6) as usize] = 1;
                    v15[(v6) as usize] = v22[(v6) as usize];
                }
            }
            for v16 in 0..v7 {
                for v6 in 0..v7 {
                    if (v14[(v6) as usize] != 0) {
                        continue;
                    }
                    v34 = 1;
                    for v41 in 0..v17[(v6) as usize] {
                        v40 = v18[(((v6 * 16) + v41)) as usize];
                        if ((v40 >= 100) && (v40 < (100 + v7))) {
                            if (v14[((v40 - 100)) as usize] == 0) {
                                v34 = 0;
                            }
                        }
                    }
                    if (v34 == 0) {
                        continue;
                    }
                    v37 = 0;
                    v24 = 0;
                    for v41 in 0..v17[(v6) as usize] {
                        v40 = v18[(((v6 * 16) + v41)) as usize];
                        if (v24 != 0) {
                            continue;
                        }
                        if (v40 < 100) {
                            v39[(v37) as usize] = v40;
                            v38[(v37) as usize] = 1;
                            v37 += 1;
                        }
                        else {
                            if (v40 < 200) {
                                v39[(v37) as usize] = v15[((v40 - 100)) as usize];
                                v38[(v37) as usize] = v14[((v40 - 100)) as usize];
                                v37 += 1;
                            }
                            else {
                                v2 = 2;
                                if ((v40 == 206) || (v40 == 210)) {
                                    v2 = 3;
                                }
                                if (v40 == 209) {
                                    v2 = 1;
                                }
                                if (v37 < v2) {
                                    v24 = 1;
                                    continue;
                                }
                                v21 = (v37 - v2);
                                v20 = v39[(v21) as usize];
                                v36 = v39[(((v21 + v2) - 1)) as usize];
                                v0 = 1;
                                for v26 in 0..v2 {
                                    if ((v0 == 1) && (v38[((v21 + v26)) as usize] != 1)) {
                                        v0 = v38[((v21 + v26)) as usize];
                                    }
                                }
                                v1 = 0;
                                if (v0 == 1) {
                                    if (v40 == 200) {
                                        v1 = (v20 + v36);
                                    }
                                    else {
                                        if (v40 == 201) {
                                            v1 = (v20 - v36);
                                        }
                                        else {
                                            if (v40 == 202) {
                                                v1 = (v20 * v36);
                                            }
                                            else {
                                                if (v40 == 203) {
                                                    if (v36 == 0) {
                                                        v0 = 2;
                                                    }
                                                    else {
                                                        v1 = (v20 / v36);
                                                    }
                                                }
                                                else {
                                                    if (v40 == 204) {
                                                        v1 = (v20).min(v36);
                                                    }
                                                    else {
                                                        if (v40 == 205) {
                                                            v1 = (v20).max(v36);
                                                        }
                                                        else {
                                                            if (v40 == 206) {
                                                                if (v20 != 0) {
                                                                    v1 = v39[((v21 + 1)) as usize];
                                                                }
                                                                else {
                                                                    v1 = v36;
                                                                }
                                                            }
                                                            else {
                                                                if (v40 == 207) {
                                                                    if (v20 == v36) {
                                                                        v1 = 1;
                                                                    }
                                                                }
                                                                else {
                                                                    if (v40 == 208) {
                                                                        if (v20 < v36) {
                                                                            v1 = 1;
                                                                        }
                                                                    }
                                                                    else {
                                                                        if (v40 == 209) {
                                                                            v1 = v20;
                                                                            if (v20 < 0) {
                                                                                v1 = (-v20);
                                                                            }
                                                                        }
                                                                        else {
                                                                            if (v40 == 210) {
                                                                                v23 = (v39[((v21 + 1)) as usize]).min(v36);
                                                                                v43 = (v39[((v21 + 1)) as usize]).max(v36);
                                                                                v1 = (v23).max((v43).min(v20));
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
                                    v1 = ((-1000)).max((1000).min(v1));
                                }
                                v37 = (v21 + 1);
                                v39[(v21) as usize] = v1;
                                v38[(v21) as usize] = v0;
                            }
                        }
                    }
                    if ((v24 != 0) || (v37 != 1)) {
                        v14[(v6) as usize] = 3;
                    }
                    else {
                        v14[(v6) as usize] = v38[(0) as usize];
                        v15[(v6) as usize] = v39[(0) as usize];
                    }
                }
            }
            for v6 in 0..v7 {
                if (v14[(v6) as usize] == 0) {
                    v14[(v6) as usize] = 4;
                }
            }
        }
        for v6 in 0..v7 {
            if ((v11[(v6) as usize] & v9) != 0) {
                v4[(v6) as usize] = 0;
            }
        }
        if (v35 == 2) {
            v44 = v4[(v33) as usize];
            v25 = 0;
            if (v44 == 0) {
                for v6 in 0..v7 {
                    if ((v11[(v33) as usize] & (1 << v6)) != 0) {
                        if (v4[(v6) as usize] == 0) {
                            v25 += 1;
                            v4[(v6) as usize] = 1;
                            v3[(v6) as usize] = v14[(v6) as usize];
                            v5[(v6) as usize] = v15[(v6) as usize];
                        }
                    }
                }
            }
            v29.push(("E").to_string());
            v29.push((v33).to_string());
            v29.push((v3[(v33) as usize]).to_string());
            v29.push((v5[(v33) as usize]).to_string());
            v29.push((v44).to_string());
            v29.push((v25).to_string());
        }
        else {
            if (v35 == 3) {
                v29.push(("S").to_string());
                v29.push((v7).to_string());
                for v6 in 0..v7 {
                    v29.push((v19[(v6) as usize]).to_string());
                    v29.push((v4[(v6) as usize]).to_string());
                    if (v4[(v6) as usize] != 0) {
                        v29.push((v3[(v6) as usize]).to_string());
                        v29.push((v5[(v6) as usize]).to_string());
                    }
                    else {
                        v29.push((0).to_string());
                        v29.push((0).to_string());
                    }
                }
            }
            else {
                if (v35 == 5) {
                    v29.push(("A").to_string());
                    v29.push((v7).to_string());
                    for v6 in 0..v7 {
                        v29.push((v11[(v6) as usize]).to_string());
                    }
                }
            }
        }
    }
    v29.push(("F").to_string());
    v29.push((v7).to_string());
    for v6 in 0..v7 {
        v29.push((v8[(v6) as usize]).to_string());
        v29.push((v17[(v6) as usize]).to_string());
        v29.push((v19[(v6) as usize]).to_string());
        v29.push((v4[(v6) as usize]).to_string());
        if (v4[(v6) as usize] != 0) {
            v29.push((v3[(v6) as usize]).to_string());
            v29.push((v5[(v6) as usize]).to_string());
        }
        else {
            v29.push((0).to_string());
            v29.push((0).to_string());
        }
        if (v8[(v6) as usize] == 0) {
            v29.push((v22[(v6) as usize]).to_string());
        }
        else {
            for v41 in 0..v17[(v6) as usize] {
                v29.push((v18[(((v6 * 16) + v41)) as usize]).to_string());
            }
        }
    }
    v29.join(" ")
}
