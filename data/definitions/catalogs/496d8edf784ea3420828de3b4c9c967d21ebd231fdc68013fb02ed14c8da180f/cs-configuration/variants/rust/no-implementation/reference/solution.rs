pub fn solve(line: &str) -> String {
    let tokens: Vec<i64> = line.split_whitespace().map(|token| token.parse().unwrap()).collect();
    let key_count = tokens[0] as usize;
    let layer_count = tokens[1] as usize;
    let mut values = vec!["M".to_string(); key_count];
    let mut cursor = 2;
    for _layer_index in 0..layer_count {
        let entry_count = tokens[cursor] as usize;
        cursor += 1;
        for _entry_index in 0..entry_count {
            let key = tokens[cursor] as usize;
            let kind = tokens[cursor + 1];
            let value = tokens[cursor + 2];
            cursor += 3;
            if kind == 0 { values[key] = value.to_string(); }
            else if kind == 1 { values[key] = "N".to_string(); }
            else if kind == 2 { values[key] = "M".to_string(); }
        }
    }
    values.join(" ")
}
