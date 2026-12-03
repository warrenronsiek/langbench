pub fn solve(line: &str) -> String {
    let mut v15: Vec<String> = Vec::new();
    let v23: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v0: i64 = 0;
    let mut v3: i64 = 0;
    let mut v4: i64 = 0;
    let mut v7: i64 = 0;
    let mut v9: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v16: i64 = 0;
    let mut v17: i64 = 0;
    let mut v18: i64 = 0;
    let mut v19: i64 = 0;
    let mut v21: i64 = 0;
    let mut v22: i64 = 0;
    let mut v2: Vec<i64> = vec![0; 8];
    let mut v8: Vec<i64> = vec![0; 8];
    let mut v1: Vec<i64> = vec![0; 64];
    let mut v20: Vec<i64> = vec![0; 8];
    let mut v13: Vec<i64> = vec![0; 8];
    let mut v14: Vec<i64> = vec![0; 8];
    let mut v12: Vec<i64> = vec![0; 8];
    v10 = v23[(0) as usize];
    v4 = v23[(4) as usize];
    v0 = 5;
    for v9 in 0..v10 {
        v2[(v9) as usize] = v23[(v0) as usize];
        v8[(v9) as usize] = v23[((v0 + 3)) as usize];
        v0 += 4;
    }
    for v3 in 0..v4 {
        v1[(((v23[(v0) as usize] * 8) + v23[((v0 + 1)) as usize])) as usize] = 1;
        v0 += 2;
    }
    v22 = 0;
    v11 = 0;
    for v21 in 0..v10 {
        for v17 in 0..v10 {
            for v9 in 0..v10 {
                if (v20[(v9) as usize] == 0) {
                    for v16 in 0..v10 {
                        if ((v1[(((v16 * 8) + v9)) as usize] == 1) && (v20[(v16) as usize] >= 3)) {
                            v20[(v9) as usize] = 4;
                        }
                    }
                }
            }
        }
        v19 = (-1);
        for v9 in 0..v10 {
            if (v20[(v9) as usize] == 0) {
                v18 = 1;
                for v16 in 0..v10 {
                    if ((v1[(((v16 * 8) + v9)) as usize] == 1) && (v20[(v16) as usize] != 2)) {
                        v18 = 0;
                    }
                }
                if ((v18 == 1) && (v19 == (-1))) {
                    v19 = v9;
                }
            }
        }
        if (v19 == (-1)) {
            break;
        }
        v13[(v11) as usize] = v19;
        v14[(v11) as usize] = v22;
        v22 += v2[(v19) as usize];
        v12[(v11) as usize] = v22;
        v11 += 1;
        if (v8[(v19) as usize] > 0) {
            v20[(v19) as usize] = 3;
        }
        else {
            v20[(v19) as usize] = 2;
        }
    }
    v15.push(("L").to_string());
    v15.push((v11).to_string());
    for v7 in 0..v11 {
        v9 = v13[(v7) as usize];
        v15.push((v9).to_string());
        v15.push((v14[(v7) as usize]).to_string());
        v15.push((v12[(v7) as usize]).to_string());
        if (v20[(v9) as usize] == 2) {
            v15.push(("S").to_string());
        }
        else {
            v15.push(("F").to_string());
        }
    }
    v15.push(("|").to_string());
    v15.push((v22).to_string());
    v15.push(("|").to_string());
    for v9 in 0..v10 {
        if (v20[(v9) as usize] == 2) {
            v15.push(("S").to_string());
            v15.push((1).to_string());
        }
        else {
            if (v20[(v9) as usize] == 3) {
                v15.push(("F").to_string());
                v15.push((1).to_string());
            }
            else {
                v15.push(("B").to_string());
                v15.push((0).to_string());
            }
        }
    }
    v15.join(" ")
}
