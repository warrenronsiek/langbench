pub fn solve(v102: &str) -> String {
    let v0: Vec<i64> = v102.split_whitespace().map(|v100| v100.parse().unwrap()).collect();
    let v25 = v0[0];
    let v26 = v0[1];
    let v27 = v0[2] as usize;
    let mut v28 = -1;
    let mut v29 = Vec::new();
    let mut v30 = Vec::new();
    for v31 in 0..v27 {
        let v9 = v0[3 + v31 * 3];
        let v32 = v0[4 + v31 * 3];
        let v33 = v0[5 + v31 * 3];
        if v9 == 0 {
            v28 = v28.max(v32);
            if v32 >= v28 - v26 { v29.push((v32, v33)); }
        } else {
            let mut v34 = 0;
            for &(v35, v36) in &v29 {
                if v32 - v25 < v35 && v35 <= v32 { v34 += v36; }
            }
            v30.push(v34.to_string());
        }
    }
    if v30.is_empty() { "EMPTY".to_string() } else { v30.join(" ") }
}
