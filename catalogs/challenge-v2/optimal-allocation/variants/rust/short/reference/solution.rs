pub fn solve(line: &str) -> String {
    let mut v17: Vec<String> = Vec::new();
    let v22: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v3: i64 = 0;
    let mut v4: i64 = 0;
    let mut v5: i64 = 0;
    let mut v6: i64 = 0;
    let mut v8: i64 = 0;
    let mut v9: i64 = 0;
    let mut v11: i64 = 0;
    let mut v15: i64 = 0;
    let mut v16: i64 = 0;
    let mut v18: i64 = 0;
    let mut v19: i64 = 0;
    let mut v20: i64 = 0;
    let mut v24: i64 = 0;
    let mut v25: i64 = 0;
    let mut v26: i64 = 0;
    let mut v7: Vec<i64> = vec![0; 3];
    let mut v21: Vec<i64> = vec![0; 8];
    let mut v12: Vec<i64> = vec![0; 8];
    let mut v0: Vec<i64> = vec![0; 8];
    let mut v10: Vec<i64> = vec![0; 24];
    let mut v23: Vec<i64> = vec![0; 3];
    let mut v1: Vec<i64> = vec![0; 8];
    let mut v2: Vec<i64> = vec![0; 8];
    v16 = v22[(0) as usize];
    v26 = v22[(1) as usize];
    v5 = v22[(2) as usize];
    for v25 in 0..v26 {
        v7[(v25) as usize] = v22[((3 + v25)) as usize];
    }
    v11 = (3 + v26);
    for v15 in 0..v16 {
        v21[(v15) as usize] = v22[(v11) as usize];
        v12[(v15) as usize] = v22[((v11 + 1)) as usize];
        v0[(v15) as usize] = v22[((v11 + 2)) as usize];
        v11 += 3;
        for v25 in 0..v26 {
            v10[(((v15 * 3) + v25)) as usize] = v22[(v11) as usize];
            v11 += 1;
        }
    }
    v6 = 1;
    for v15 in 0..v16 {
        v6 *= (v26 + 1);
    }
    v4 = (-1);
    v3 = 0;
    for v8 in 0..v6 {
        v18 = v8;
        for v19 in 0..v16 {
            v15 = ((v16 - v19) - 1);
            v1[(v15) as usize] = (v18 % (v26 + 1));
            v18 = (v18 / (v26 + 1));
        }
        for v25 in 0..v26 {
            v23[(v25) as usize] = 0;
        }
        v24 = 1;
        v20 = 0;
        v9 = 0;
        for v15 in 0..v16 {
            v25 = v1[(v15) as usize];
            if (v25 < v26) {
                if ((v0[(v15) as usize] & (1 << v25)) == 0) {
                    v24 = 0;
                }
                v23[(v25) as usize] += v12[(v15) as usize];
                if (v23[(v25) as usize] > v7[(v25) as usize]) {
                    v24 = 0;
                }
                v20 += v21[(v15) as usize];
                v9 += v10[(((v15 * 3) + v25)) as usize];
            }
        }
        if (v9 > v5) {
            v24 = 0;
        }
        if (v24 == 1) {
            if ((v20 > v4) || ((v20 == v4) && (v9 < v3))) {
                v4 = v20;
                v3 = v9;
                for v15 in 0..v16 {
                    v2[(v15) as usize] = v1[(v15) as usize];
                }
            }
        }
    }
    v17.push((v4).to_string());
    v17.push((v3).to_string());
    v17.push(("|").to_string());
    for v15 in 0..v16 {
        if (v2[(v15) as usize] == v26) {
            v17.push(("-").to_string());
        }
        else {
            v17.push((v2[(v15) as usize]).to_string());
        }
    }
    v17.join(" ")
}
