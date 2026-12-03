pub fn solve(v102: &str) -> String {
    let v0: Vec<usize> = v102.split_whitespace().map(|v100| v100.parse().unwrap()).collect();
    let v11 = v0[0];
    let v12 = v0[1];
    let mut v13 = vec![vec![false; v11]; v11];
    for v14 in 0..v12 {
        let v15 = v0[2 + v14 * 2];
        let v16 = v0[3 + v14 * 2];
        v13[v15][v16] = true;
    }
    let mut v17 = vec![false; v11];
    let mut v18 = Vec::new();
    for v106 in 0..v11 {
        let mut v23 = None;
        for v20 in 0..v11 {
            if v17[v20] { continue; }
            let mut v21 = true;
            for v22 in 0..v11 {
                if v13[v22][v20] && !v17[v22] { v21 = false; }
            }
            if v21 { v23 = Some(v20); break; }
        }
        let v23 = match v23 { Some(v24) => v24, None => return "CYCLE".to_string() };
        v17[v23] = true;
        v18.push(v23.to_string());
    }
    if v18.is_empty() { "EMPTY".to_string() } else { v18.join(" ") }
}
