pub fn solve(v46: &str) -> i64 {
    let v0: Vec<&str> = v46.split_whitespace().collect();
    let mut v1 = 0;
    let v21: usize = v0[0].parse().unwrap();
    for v6 in (1..1 + v21 * 3).step_by(3) {
        if v0[v6] == "A" { v1 += v0[v6 + 2].parse::<i64>().unwrap(); }
    }
    v1
}
