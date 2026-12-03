pub fn solve(line: &str) -> String {
    let mut v13: Vec<String> = Vec::new();
    let v18: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v2: i64 = 0;
    let mut v4: i64 = 0;
    let mut v5: i64 = 0;
    let mut v7: i64 = 0;
    let mut v11: i64 = 0;
    let mut v12: i64 = 0;
    let mut v14: i64 = 0;
    let mut v16: i64 = 0;
    let mut v17: i64 = 0;
    let mut v20: i64 = 0;
    let mut v21: i64 = 0;
    let mut v3: Vec<i64> = vec![0; 3];
    let mut v15: Vec<i64> = vec![0; 8];
    let mut v8: Vec<i64> = vec![0; 8];
    let mut v0: Vec<i64> = vec![0; 8];
    let mut v6: Vec<i64> = vec![0; 24];
    let mut v19: Vec<i64> = vec![0; 3];
    let mut v1: Vec<i64> = vec![0; 8];
    v12 = v18[(0) as usize];
    v21 = v18[(1) as usize];
    v2 = v18[(2) as usize];
    for v20 in 0..v21 {
        v3[(v20) as usize] = v18[((3 + v20)) as usize];
    }
    v7 = (3 + v21);
    for v11 in 0..v12 {
        v15[(v11) as usize] = v18[(v7) as usize];
        v8[(v11) as usize] = v18[((v7 + 1)) as usize];
        v0[(v11) as usize] = v18[((v7 + 2)) as usize];
        v7 += 3;
        for v20 in 0..v21 {
            v6[(((v11 * 3) + v20)) as usize] = v18[(v7) as usize];
            v7 += 1;
        }
    }
    v14 = 0;
    v5 = 0;
    for v11 in 0..v12 {
        v16 = v21;
        v17 = 10000;
        for v20 in 0..v21 {
            if (((v0[(v11) as usize] & (1 << v20)) != 0) && ((v19[(v20) as usize] + v8[(v11) as usize]) <= v3[(v20) as usize])) {
                v4 = v6[(((v11 * 3) + v20)) as usize];
                if (((v5 + v4) <= v2) && (v4 < v17)) {
                    v16 = v20;
                    v17 = v4;
                }
            }
        }
        v1[(v11) as usize] = v16;
        if (v16 < v21) {
            v19[(v16) as usize] += v8[(v11) as usize];
            v14 += v15[(v11) as usize];
            v5 += v17;
        }
    }
    v13.push((v14).to_string());
    v13.push((v5).to_string());
    v13.push(("|").to_string());
    for v11 in 0..v12 {
        if (v1[(v11) as usize] == v21) {
            v13.push(("-").to_string());
        }
        else {
            v13.push((v1[(v11) as usize]).to_string());
        }
    }
    v13.join(" ")
}
