pub fn solve(line: &str) -> String {
    let tokens: Vec<i64> = line.split_whitespace().map(|token| token.parse().unwrap()).collect();
    let capacity = tokens[0] as usize;
    let ttl = tokens[1];
    let operation_count = tokens[2] as usize;
    let mut values: [Option<i64>; 16] = [None; 16];
    let mut expiries = [0; 16];
    let mut accessed = [0; 16];
    let mut answers = Vec::new();
    for operation_index in 0..operation_count {
        let kind = tokens[3 + operation_index * 4];
        let now = tokens[4 + operation_index * 4];
        let key = tokens[5 + operation_index * 4] as usize;
        let value = tokens[6 + operation_index * 4];
        for stored_key in 0..16 {
            if values[stored_key].is_some() && expiries[stored_key] <= now {
                values[stored_key] = None;
            }
        }
        if kind == 0 {
            if capacity == 0 { continue; }
            if values[key].is_none() && values.iter().filter(|entry| entry.is_some()).count() == capacity {
                let mut oldest = None;
                for stored_key in 0..16 {
                    if values[stored_key].is_some() && oldest.map_or(true, |prior| accessed[stored_key] < accessed[prior]) {
                        oldest = Some(stored_key);
                    }
                }
                values[oldest.unwrap()] = None;
            }
            values[key] = Some(value);
            expiries[key] = now + ttl;
            accessed[key] = operation_index;
        } else if let Some(found) = values[key] {
            answers.push(found.to_string());
            accessed[key] = operation_index;
        } else { answers.push("M".to_string()); }
    }
    if answers.is_empty() { "EMPTY".to_string() } else { answers.join(" ") }
}
