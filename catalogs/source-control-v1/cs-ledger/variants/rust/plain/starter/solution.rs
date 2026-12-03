pub fn solve(line: &str) -> i64 {
    let tokens: Vec<&str> = line.split_whitespace().collect();
    let mut balance = 0;
    let count: usize = tokens[0].parse().unwrap();
    for offset in (1..1 + count * 3).step_by(3) {
        if tokens[offset] == "A" { balance += tokens[offset + 2].parse::<i64>().unwrap(); }
    }
    balance
}
