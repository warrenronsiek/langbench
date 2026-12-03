pub fn solve(line: &str) -> String {
    let tokens: Vec<i64> = line.split_whitespace().map(|token| token.parse().unwrap()).collect();
    let operation_count = tokens[2] as usize;
    let mut admitted = Vec::new();
    let mut answers = Vec::new();
    for operation_index in 0..operation_count {
        let kind = tokens[3 + operation_index * 3];
        let timestamp = tokens[4 + operation_index * 3];
        let amount = tokens[5 + operation_index * 3];
        if kind == 0 {
            admitted.push(amount);
        } else {
            let mut total = 0;
            for &event_amount in &admitted { total += event_amount; }
            answers.push(total.to_string());
        }
    }
    if answers.is_empty() { "EMPTY".to_string() } else { answers.join(" ") }
}
