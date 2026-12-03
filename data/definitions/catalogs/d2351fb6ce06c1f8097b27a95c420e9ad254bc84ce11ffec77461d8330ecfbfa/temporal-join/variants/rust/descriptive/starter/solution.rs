pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut cursor: i64 = 0;
    let mut identity: i64 = 0;
    let mut key: i64 = 0;
    let mut kind: i64 = 0;
    let mut left: i64 = 0;
    let mut operation_count: i64 = 0;
    let mut operation_index: i64 = 0;
    let mut pair_count: i64 = 0;
    let mut query_count: i64 = 0;
    let mut right: i64 = 0;
    let mut side: i64 = 0;
    let mut slot: i64 = 0;
    let mut value: i64 = 0;
    let mut active: Vec<i64> = vec![0; 32];
    let mut event_keys: Vec<i64> = vec![0; 32];
    let mut event_values: Vec<i64> = vec![0; 32];
    operation_count = tokens[(2) as usize];
    query_count = 0;
    cursor = 3;
    for operation_index in 0..operation_count {
        kind = tokens[(cursor) as usize];
        side = tokens[((cursor + 1)) as usize];
        identity = tokens[((cursor + 2)) as usize];
        key = tokens[((cursor + 3)) as usize];
        value = tokens[((cursor + 5)) as usize];
        cursor += 6;
        slot = ((side * 16) + identity);
        if ((kind == 0) && (active[(slot) as usize] == 0)) {
            active[(slot) as usize] = 1;
            event_keys[(slot) as usize] = key;
            event_values[(slot) as usize] = value;
        }
        else {
            if (kind == 2) {
                query_count += 1;
                pair_count = 0;
                for left in 0..16 {
                    for right in 0..16 {
                        if ((active[(left) as usize] == 1) && (active[((16 + right)) as usize] == 1) && (event_keys[(left) as usize] == event_keys[((16 + right)) as usize])) {
                            pair_count += 1;
                        }
                    }
                }
                output.push(("Q").to_string());
                output.push((pair_count).to_string());
                for left in 0..16 {
                    for right in 0..16 {
                        if ((active[(left) as usize] == 1) && (active[((16 + right)) as usize] == 1) && (event_keys[(left) as usize] == event_keys[((16 + right)) as usize])) {
                            output.push((left).to_string());
                            output.push((right).to_string());
                            output.push(((event_values[(left) as usize] + event_values[((16 + right)) as usize])).to_string());
                        }
                    }
                }
            }
        }
    }
    if (query_count == 0) {
        output.push(("EMPTY").to_string());
    }
    output.join(" ")
}
