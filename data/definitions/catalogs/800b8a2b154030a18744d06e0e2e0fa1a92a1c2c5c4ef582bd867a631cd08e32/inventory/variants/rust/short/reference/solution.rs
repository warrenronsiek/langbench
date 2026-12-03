pub fn solve(v102: &str) -> String {
    let v0: Vec<i64> = v102.split_whitespace().map(|v100| v100.parse().unwrap()).collect();
    let mut v45 = v0[0];
    let v27 = v0[1] as usize;
    let mut v46: [Option<i64>; 16] = [None; 16];
    let mut v47 = Vec::new();
    for v31 in 0..v27 {
        let v9 = v0[2 + v31 * 3];
        let v48 = v0[3 + v31 * 3] as usize;
        let v49 = v0[4 + v31 * 3];
        let mut v50 = 0;
        if v9 == 0 {
            v45 += v49;
            v50 = v45;
        } else if v9 == 1 {
            if v46[v48].is_none() {
                v50 = v45.min(v49);
                v45 -= v50;
                v46[v48] = Some(v50);
            }
        } else if v9 == 2 {
            v50 = v46[v48].take().unwrap_or(0);
            v45 += v50;
        }
        v47.push(v50.to_string());
    }
    format!("{} | {}", if v47.is_empty() { "EMPTY".to_string() } else { v47.join(" ") }, v45)
}
