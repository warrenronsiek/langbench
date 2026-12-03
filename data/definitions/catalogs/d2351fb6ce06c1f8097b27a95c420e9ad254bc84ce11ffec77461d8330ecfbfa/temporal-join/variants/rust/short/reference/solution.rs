pub fn solve(line: &str) -> String {
    let mut v14: Vec<String> = Vec::new();
    let v22: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut v1: i64 = 0;
    let mut v7: i64 = 0;
    let mut v8: i64 = 0;
    let mut v9: i64 = 0;
    let mut v10: i64 = 0;
    let mut v11: i64 = 0;
    let mut v12: i64 = 0;
    let mut v13: i64 = 0;
    let mut v15: i64 = 0;
    let mut v16: i64 = 0;
    let mut v17: i64 = 0;
    let mut v18: i64 = 0;
    let mut v19: i64 = 0;
    let mut v20: i64 = 0;
    let mut v21: i64 = 0;
    let mut v23: i64 = 0;
    let mut v25: i64 = 0;
    let mut v0: Vec<i64> = vec![0; 32];
    let mut v4: Vec<i64> = vec![0; 32];
    let mut v5: Vec<i64> = vec![0; 32];
    let mut v6: Vec<i64> = vec![0; 32];
    let mut v24: Vec<i64> = vec![0; 2];
    v25 = v22[(0) as usize];
    v10 = v22[(1) as usize];
    v12 = v22[(2) as usize];
    v24[(0) as usize] = (-1000);
    v24[(1) as usize] = (-1000);
    v16 = 0;
    v1 = 3;
    for v13 in 0..v12 {
        v9 = v22[(v1) as usize];
        v19 = v22[((v1 + 1)) as usize];
        v7 = v22[((v1 + 2)) as usize];
        v8 = v22[((v1 + 3)) as usize];
        v21 = v22[((v1 + 4)) as usize];
        v23 = v22[((v1 + 5)) as usize];
        v1 += 6;
        v20 = ((v19 * 16) + v7);
        if (v9 == 0) {
            v24[(v19) as usize] = (v24[(v19) as usize]).max(v21);
            if ((v21 >= (v24[(v19) as usize] - v10)) && (v0[(v20) as usize] == 0)) {
                v0[(v20) as usize] = 1;
                v4[(v20) as usize] = v8;
                v5[(v20) as usize] = v21;
                v6[(v20) as usize] = v23;
            }
        }
        else {
            if (v9 == 1) {
                v0[(v20) as usize] = 0;
            }
            else {
                v16 += 1;
                v15 = 0;
                for v11 in 0..16 {
                    if ((v0[(v11) as usize] == 1) && ((v21 - v25) < v5[(v11) as usize]) && (v5[(v11) as usize] <= v21)) {
                        for v17 in 0..16 {
                            v18 = (16 + v17);
                            if ((v0[(v18) as usize] == 1) && (v4[(v11) as usize] == v4[(v18) as usize])) {
                                if (((v21 - v25) < v5[(v18) as usize]) && (v5[(v18) as usize] <= v21)) {
                                    v15 += 1;
                                }
                            }
                        }
                    }
                }
                v14.push(("Q").to_string());
                v14.push((v15).to_string());
                for v11 in 0..16 {
                    if ((v0[(v11) as usize] == 1) && ((v21 - v25) < v5[(v11) as usize]) && (v5[(v11) as usize] <= v21)) {
                        for v17 in 0..16 {
                            v18 = (16 + v17);
                            if ((v0[(v18) as usize] == 1) && (v4[(v11) as usize] == v4[(v18) as usize])) {
                                if (((v21 - v25) < v5[(v18) as usize]) && (v5[(v18) as usize] <= v21)) {
                                    v14.push((v11).to_string());
                                    v14.push((v17).to_string());
                                    v14.push(((v6[(v11) as usize] + v6[(v18) as usize])).to_string());
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    if (v16 == 0) {
        v14.push(("EMPTY").to_string());
    }
    v14.join(" ")
}
