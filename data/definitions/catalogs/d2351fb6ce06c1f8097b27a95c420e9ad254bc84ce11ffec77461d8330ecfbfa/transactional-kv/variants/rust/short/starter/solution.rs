pub fn solve(line: &str) -> String {
    let mut v11: Vec<String> = Vec::new();
    let v13: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v0: i64 = 0;
    let mut v1: i64 = 0;
    let mut v3: i64 = 0;
    let mut v6: i64 = 0;
    let mut v7: i64 = 0;
    let mut v8: i64 = 0;
    let mut v9: i64 = 0;
    let mut v10: i64 = 0;
    let mut v14: i64 = 0;
    let mut v2: Vec<i64> = vec![0; 8];
    let mut v12: Vec<i64> = vec![0; 8];
    v7 = v13[(0) as usize];
    v9 = v13[(1) as usize];
    for v6 in 0..v7 {
        v2[(v6) as usize] = v13[((2 + v6)) as usize];
    }
    v0 = 0;
    v3 = (2 + v7);
    for v10 in 0..v9 {
        v8 = v13[(v3) as usize];
        v1 = v13[((v3 + 1)) as usize];
        v14 = v13[((v3 + 2)) as usize];
        v3 += 3;
        if (v8 == 0) {
            v11.push(("G").to_string());
            if (v0 == 1) {
                v11.push((v12[(v1) as usize]).to_string());
            }
            else {
                v11.push((v2[(v1) as usize]).to_string());
            }
        }
        else {
            if (v8 == 1) {
                if (v0 == 1) {
                    v12[(v1) as usize] = v14;
                }
                else {
                    v2[(v1) as usize] = v14;
                }
                v11.push(("W").to_string());
            }
            else {
                if (v8 == 2) {
                    if (v0 == 1) {
                        v11.push(("BUSY").to_string());
                    }
                    else {
                        for v6 in 0..v7 {
                            v12[(v6) as usize] = v2[(v6) as usize];
                        }
                        v0 = 1;
                        v11.push(("B").to_string());
                    }
                }
                else {
                    if (v8 == 3) {
                        if (v0 == 0) {
                            v11.push(("NONE").to_string());
                        }
                        else {
                            for v6 in 0..v7 {
                                v2[(v6) as usize] = v12[(v6) as usize];
                            }
                            v0 = 0;
                            v11.push(("C").to_string());
                        }
                    }
                    else {
                        if (v8 == 4) {
                            if (v0 == 0) {
                                v11.push(("NONE").to_string());
                            }
                            else {
                                v0 = 0;
                                v11.push(("R").to_string());
                            }
                        }
                        else {
                            if (v8 == 7) {
                                v2[(v1) as usize] = v14;
                                v11.push(("W").to_string());
                            }
                            else {
                                v11.push(("NONE").to_string());
                            }
                        }
                    }
                }
            }
        }
    }
    v11.push(("|").to_string());
    for v6 in 0..v7 {
        v11.push((v2[(v6) as usize]).to_string());
    }
    v11.join(" ")
}
