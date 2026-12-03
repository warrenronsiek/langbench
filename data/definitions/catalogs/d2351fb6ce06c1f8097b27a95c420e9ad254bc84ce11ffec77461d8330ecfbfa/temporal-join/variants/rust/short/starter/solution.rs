pub fn solve(line: &str) -> String {
    let mut v12: Vec<String> = Vec::new();
    let v18: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v1: i64 = 0;
    let mut v6: i64 = 0;
    let mut v7: i64 = 0;
    let mut v8: i64 = 0;
    let mut v9: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v13: i64 = 0;
    let mut v14: i64 = 0;
    let mut v15: i64 = 0;
    let mut v16: i64 = 0;
    let mut v17: i64 = 0;
    let mut v19: i64 = 0;
    let mut v0: Vec<i64> = vec![0; 32];
    let mut v4: Vec<i64> = vec![0; 32];
    let mut v5: Vec<i64> = vec![0; 32];
    v10 = v18[(2) as usize];
    v14 = 0;
    v1 = 3;
    for v11 in 0..v10 {
        v8 = v18[(v1) as usize];
        v16 = v18[((v1 + 1)) as usize];
        v6 = v18[((v1 + 2)) as usize];
        v7 = v18[((v1 + 3)) as usize];
        v19 = v18[((v1 + 5)) as usize];
        v1 += 6;
        v17 = ((v16 * 16) + v6);
        if ((v8 == 0) && (v0[(v17) as usize] == 0)) {
            v0[(v17) as usize] = 1;
            v4[(v17) as usize] = v7;
            v5[(v17) as usize] = v19;
        }
        else {
            if (v8 == 2) {
                v14 += 1;
                v13 = 0;
                for v9 in 0..16 {
                    for v15 in 0..16 {
                        if ((v0[(v9) as usize] == 1) && (v0[((16 + v15)) as usize] == 1) && (v4[(v9) as usize] == v4[((16 + v15)) as usize])) {
                            v13 += 1;
                        }
                    }
                }
                v12.push(("Q").to_string());
                v12.push((v13).to_string());
                for v9 in 0..16 {
                    for v15 in 0..16 {
                        if ((v0[(v9) as usize] == 1) && (v0[((16 + v15)) as usize] == 1) && (v4[(v9) as usize] == v4[((16 + v15)) as usize])) {
                            v12.push((v9).to_string());
                            v12.push((v15).to_string());
                            v12.push(((v5[(v9) as usize] + v5[((16 + v15)) as usize])).to_string());
                        }
                    }
                }
            }
        }
    }
    if (v14 == 0) {
        v12.push(("EMPTY").to_string());
    }
    v12.join(" ")
}
