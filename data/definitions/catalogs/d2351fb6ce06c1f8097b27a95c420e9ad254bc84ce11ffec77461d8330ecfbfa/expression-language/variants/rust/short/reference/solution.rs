pub fn solve(line: &str) -> String {
    let mut v22: Vec<String> = Vec::new();
    let v32: Vec<i64> = line.split_whitespace().enumerate().map(|(index, part)| {
        if index < 3 { return part.parse::<i64>().unwrap(); }
        if part.bytes().all(|byte| byte.is_ascii_digit()) { return 10000 + part.parse::<i64>().unwrap(); }
        match part { "+" => 1, "-" => 2, "*" => 3, "/" => 4, "%" => 5, "<" => 6, "<=" => 7, ">" => 8, ">=" => 9, "==" => 10, "!=" => 11, "&&" => 12, "||" => 13, "!" => 14, "(" => 15, ")" => 16, "x" => 1001, "y" => 1002, "z" => 1003, _ => 999 }
    }).collect();
    let mut v3: i64 = 0;
    let mut v6: i64 = 0;
    let mut v7: i64 = 0;
    let mut v8: i64 = 0;
    let mut v9: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v12: i64 = 0;
    let mut v17: i64 = 0;
    let mut v19: i64 = 0;
    let mut v20: i64 = 0;
    let mut v23: i64 = 0;
    let mut v24: i64 = 0;
    let mut v25: i64 = 0;
    let mut v27: i64 = 0;
    let mut v28: i64 = 0;
    let mut v29: i64 = 0;
    let mut v30: i64 = 0;
    let mut v31: i64 = 0;
    let mut v26: Vec<i64> = vec![0; 40];
    let mut v21: Vec<i64> = vec![0; 512];
    let mut v18: Vec<i64> = vec![0; 512];
    let mut v13: Vec<i64> = vec![0; 512];
    let mut v14: Vec<i64> = vec![0; 512];
    let mut v15: Vec<i64> = vec![0; 512];
    let mut v16: Vec<i64> = vec![0; 512];
    let mut v4: Vec<i64> = vec![0; 512];
    let mut v5: Vec<i64> = vec![0; 512];
    let mut v2: Vec<i64> = vec![0; 512];
    v26[(13) as usize] = 1;
    v26[(12) as usize] = 2;
    v26[(10) as usize] = 3;
    v26[(11) as usize] = 3;
    for v19 in 6..10 {
        v26[(v19) as usize] = 4;
    }
    v26[(1) as usize] = 5;
    v26[(2) as usize] = 5;
    for v19 in 3..6 {
        v26[(v19) as usize] = 6;
    }
    v26[(21) as usize] = 7;
    v26[(22) as usize] = 7;
    v26[(34) as usize] = 7;
    v20 = 0;
    v17 = 0;
    v12 = 0;
    v6 = 1;
    v23 = 0;
    for v31 in 3..(v32.len() as i64 + 1) {
        v30 = 0;
        if (v31 < v32.len() as i64) {
            v30 = v32[(v31) as usize];
        }
        if ((v30 >= 10000) || ((v30 >= 1001) && (v30 <= 1003))) {
            if (v6 == 0) {
                v23 = 1;
                break;
            }
            v13[(v12) as usize] = 0;
            if (v30 >= 10000) {
                v16[(v12) as usize] = (v30 - 10000);
            }
            else {
                v16[(v12) as usize] = v32[((v30 - 1001)) as usize];
            }
            v18[(v17) as usize] = v12;
            v17 += 1;
            v12 += 1;
            v6 = 0;
            continue;
        }
        if (v30 == 15) {
            if (v6 == 0) {
                v23 = 1;
                break;
            }
            v21[(v20) as usize] = 15;
            v20 += 1;
            continue;
        }
        if ((v30 >= 1) && (v30 <= 14) && (v6 == 1)) {
            if ((v30 == 1) || (v30 == 2) || (v30 == 14)) {
                v21[(v20) as usize] = (v30 + 20);
                v20 += 1;
                continue;
            }
            v23 = 1;
            break;
        }
        v9 = 0;
        if (v30 == 0) {
            v9 = 3;
        }
        else {
            if (v30 == 16) {
                v9 = 2;
            }
            else {
                if ((v30 >= 1) && (v30 <= 13)) {
                    v9 = 1;
                }
                else {
                    v23 = 1;
                    break;
                }
            }
        }
        if (v6 == 1) {
            v23 = 1;
            break;
        }
        v8 = 0;
        while (v20 > 0) {
            v19 = v21[((v20 - 1)) as usize];
            if (v19 == 15) {
                if (v9 == 2) {
                    v20 -= 1;
                    v8 = 1;
                }
                else {
                    if (v9 == 3) {
                        v23 = 1;
                    }
                }
                break;
            }
            if ((v9 == 1) && (v26[(v19) as usize] < v26[(v30) as usize])) {
                break;
            }
            v20 -= 1;
            v10 = 2;
            if (v19 >= 20) {
                v10 = 1;
            }
            if (v17 < v10) {
                v23 = 1;
                break;
            }
            v13[(v12) as usize] = v19;
            if (v10 == 1) {
                v17 -= 1;
                v14[(v12) as usize] = v18[(v17) as usize];
            }
            else {
                v17 -= 1;
                v15[(v12) as usize] = v18[(v17) as usize];
                v17 -= 1;
                v14[(v12) as usize] = v18[(v17) as usize];
            }
            v18[(v17) as usize] = v12;
            v17 += 1;
            v12 += 1;
        }
        if (v23 == 1) {
            break;
        }
        if ((v9 == 2) && (v8 == 0)) {
            v23 = 1;
            break;
        }
        if (v9 == 1) {
            v21[(v20) as usize] = v30;
            v20 += 1;
            v6 = 1;
        }
        else {
            if (v9 == 2) {
                v6 = 0;
            }
        }
    }
    if ((v23 == 1) || (v17 != 1) || (v20 != 0)) {
        v22.push(("PARSE").to_string());
        return v22.join(" ");
    }
    v4[(0) as usize] = v18[(0) as usize];
    v3 = 1;
    v29 = 0;
    while ((v3 > 0) && (v29 == 0)) {
        v25 = (v3 - 1);
        v11 = v4[(v25) as usize];
        v19 = v13[(v11) as usize];
        v24 = v5[(v25) as usize];
        if (v19 == 0) {
            v2[(v11) as usize] = v16[(v11) as usize];
            v3 -= 1;
            continue;
        }
        if (v24 == 0) {
            v5[(v25) as usize] = 1;
            v4[(v3) as usize] = v14[(v11) as usize];
            v5[(v3) as usize] = 0;
            v3 += 1;
            continue;
        }
        v7 = v2[(v14[(v11) as usize]) as usize];
        if (v19 >= 20) {
            if (v19 == 21) {
                v2[(v11) as usize] = v7;
            }
            else {
                if (v19 == 22) {
                    v2[(v11) as usize] = (-v7);
                }
                else {
                    if (v7 == 0) {
                        v2[(v11) as usize] = 1;
                    }
                    else {
                        v2[(v11) as usize] = 0;
                    }
                }
            }
            v3 -= 1;
            continue;
        }
        if (v24 == 1) {
            if ((v19 == 12) && (v7 == 0)) {
                v2[(v11) as usize] = 0;
                v3 -= 1;
                continue;
            }
            if ((v19 == 13) && (v7 != 0)) {
                v2[(v11) as usize] = 1;
                v3 -= 1;
                continue;
            }
            v5[(v25) as usize] = 2;
            v4[(v3) as usize] = v15[(v11) as usize];
            v5[(v3) as usize] = 0;
            v3 += 1;
            continue;
        }
        v28 = v2[(v15[(v11) as usize]) as usize];
        v27 = 0;
        if (v19 == 1) {
            v27 = (v7 + v28);
        }
        else {
            if (v19 == 2) {
                v27 = (v7 - v28);
            }
            else {
                if (v19 == 3) {
                    v27 = (v7 * v28);
                }
                else {
                    if ((v19 == 4) || (v19 == 5)) {
                        if (v28 == 0) {
                            v29 = 1;
                        }
                        else {
                            if (v19 == 4) {
                                v27 = (v7 / v28);
                            }
                            else {
                                v27 = (v7 - ((v7 / v28) * v28));
                            }
                        }
                    }
                    else {
                        if (v19 == 6) {
                            if (v7 < v28) {
                                v27 = 1;
                            }
                        }
                        else {
                            if (v19 == 7) {
                                if (v7 <= v28) {
                                    v27 = 1;
                                }
                            }
                            else {
                                if (v19 == 8) {
                                    if (v7 > v28) {
                                        v27 = 1;
                                    }
                                }
                                else {
                                    if (v19 == 9) {
                                        if (v7 >= v28) {
                                            v27 = 1;
                                        }
                                    }
                                    else {
                                        if (v19 == 10) {
                                            if (v7 == v28) {
                                                v27 = 1;
                                            }
                                        }
                                        else {
                                            if (v19 == 11) {
                                                if (v7 != v28) {
                                                    v27 = 1;
                                                }
                                            }
                                            else {
                                                if ((v19 == 12) || (v19 == 13)) {
                                                    if (v28 != 0) {
                                                        v27 = 1;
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
        }
        v2[(v11) as usize] = v27;
        v3 -= 1;
    }
    if (v29 == 1) {
        v22.push(("DIV0").to_string());
    }
    else {
        v22.push((v2[(v18[(0) as usize]) as usize]).to_string());
    }
    v22.join(" ")
}
