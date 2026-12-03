use std::collections::{HashMap, HashSet};
pub fn solve(v46: &str) -> i64 {
    let v0: Vec<&str> = v46.split_whitespace().collect();
    let mut v1 = 0;
    let mut v2 = HashSet::new();
    let mut v3 = HashMap::new();
    let mut v4 = HashSet::new();
    let v21: usize = v0[0].parse().unwrap();
    for v6 in (1..1 + v21 * 3).step_by(3) {
        let (v37, v7, v9) = (v0[v6], v0[v6 + 1], v0[v6 + 2]);
        if !v2.insert(v7) { continue; }
        if v37 == "A" {
            let v10: i64 = v9.parse().unwrap();
            v3.insert(v7, v10);
            v1 += v10;
        } else if let Some(v10) = v3.get(v9) {
            if v4.insert(v9) { v1 -= v10; }
        }
    }
    v1
}
