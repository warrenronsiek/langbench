pub fn solve(v46: &str) -> i64 {
    let v0: Vec<i64> = v46.split_whitespace().map(|v9| v9.parse().unwrap()).collect();
    let v21 = v0[0] as usize;
    let mut v13: Vec<(i64, i64)> = (1..v21 * 2 + 1).step_by(2).map(|v6| (v0[v6], v0[v6 + 1])).collect();
    for v6 in (v21 * 2 + 2..v0.len()).step_by(2) {
        let (v15, v16) = (v0[v6], v0[v6 + 1]);
        let mut v14 = Vec::new();
        for (v17, v18) in v13 {
            if v16 <= v17 || v15 >= v18 { v14.push((v17, v18)); }
            else {
                if v17 < v15 { v14.push((v17, v15)); }
                if v16 < v18 { v14.push((v16, v18)); }
            }
        }
        v13 = v14;
    }
    v13.sort();
    let (mut v19, mut v20) = (0, -101);
    for (v17, v18) in v13 {
        v19 += 0.max(v18 - v17.max(v20));
        v20 = v20.max(v18);
    }
    v19
}
