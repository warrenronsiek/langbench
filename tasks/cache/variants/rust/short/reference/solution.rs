pub fn solve(v102: &str) -> String {
    let v0: Vec<i64> = v102.split_whitespace().map(|v100| v100.parse().unwrap()).collect();
    let v51 = v0[0] as usize;
    let v52 = v0[1];
    let v27 = v0[2] as usize;
    let mut v3: [Option<i64>; 16] = [None; 16];
    let mut v53 = [0; 16];
    let mut v54 = [0; 16];
    let mut v30 = Vec::new();
    for v31 in 0..v27 {
        let v9 = v0[3 + v31 * 4];
        let now = v0[4 + v31 * 4];
        let v8 = v0[5 + v31 * 4] as usize;
        let v10 = v0[6 + v31 * 4];
        for v55 in 0..16 {
            if v3[v55].is_some() && v53[v55] <= now {
                v3[v55] = None;
            }
        }
        if v9 == 0 {
            if v51 == 0 { continue; }
            if v3[v8].is_none() && v3.iter().filter(|v98| v98.is_some()).count() == v51 {
                let mut v56 = None;
                for v55 in 0..16 {
                    if v3[v55].is_some() && v56.map_or(true, |v96| v54[v55] < v54[v96]) {
                        v56 = Some(v55);
                    }
                }
                v3[v56.unwrap()] = None;
            }
            v3[v8] = Some(v10);
            v53[v8] = now + v52;
            v54[v8] = v31;
        } else if let Some(v97) = v3[v8] {
            v30.push(v97.to_string());
            v54[v8] = v31;
        } else { v30.push("M".to_string()); }
    }
    if v30.is_empty() { "EMPTY".to_string() } else { v30.join(" ") }
}
