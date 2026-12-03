pub fn solve(v46: &str) -> i64 {
    let v0: Vec<&str> = v46.split_whitespace().collect();
    let (v23, v24) = (v0[0], v0[1]);
    let mut v25 = false;
    let v21: usize = v0[2].parse().unwrap();
    for v6 in (3..3 + v21 * 3).step_by(3) {
        let (v26, v27, v29) = (v0[v6], v0[v6 + 1], v0[v6 + 2]);
        let mut v30 = v29 == "*" || v29 == v24;
        if v29.ends_with("/*") { v30 = v24.starts_with(&v29[..v29.len() - 1]); }
        if (v27 == "*" || v27 == v23) && v30 {
            if v26 == "deny" { return 0; }
            v25 = true;
        }
    }
    if v25 { 1 } else { 0 }
}
