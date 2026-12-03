pub fn solve(line: &str) -> i64 {
    let tokens: Vec<i64> = line.split_whitespace().map(|value| value.parse().unwrap()).collect();
    let count = tokens[0] as usize;
    let mut remaining: Vec<(i64, i64)> = (1..count * 2 + 1).step_by(2).map(|offset| (tokens[offset], tokens[offset + 1])).collect();
    remaining.sort();
    let (mut total, mut boundary) = (0, -101);
    for (start, end) in remaining {
        total += 0.max(end - start.max(boundary));
        boundary = boundary.max(end);
    }
    total
}
