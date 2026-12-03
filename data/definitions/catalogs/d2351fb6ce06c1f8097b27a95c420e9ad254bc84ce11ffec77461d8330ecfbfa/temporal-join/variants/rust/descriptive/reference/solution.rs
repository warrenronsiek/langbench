pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut cursor: i64 = 0;
    let mut identity: i64 = 0;
    let mut key: i64 = 0;
    let mut kind: i64 = 0;
    let mut lateness: i64 = 0;
    let mut left: i64 = 0;
    let mut operation_count: i64 = 0;
    let mut operation_index: i64 = 0;
    let mut pair_count: i64 = 0;
    let mut query_count: i64 = 0;
    let mut right: i64 = 0;
    let mut right_slot: i64 = 0;
    let mut side: i64 = 0;
    let mut slot: i64 = 0;
    let mut timestamp: i64 = 0;
    let mut value: i64 = 0;
    let mut width: i64 = 0;
    let mut active: Vec<i64> = vec![0; 32];
    let mut event_keys: Vec<i64> = vec![0; 32];
    let mut event_times: Vec<i64> = vec![0; 32];
    let mut event_values: Vec<i64> = vec![0; 32];
    let mut watermarks: Vec<i64> = vec![0; 2];
    width = tokens[(0) as usize];
    lateness = tokens[(1) as usize];
    operation_count = tokens[(2) as usize];
    watermarks[(0) as usize] = (-1000);
    watermarks[(1) as usize] = (-1000);
    query_count = 0;
    cursor = 3;
    for operation_index in 0..operation_count {
        kind = tokens[(cursor) as usize];
        side = tokens[((cursor + 1)) as usize];
        identity = tokens[((cursor + 2)) as usize];
        key = tokens[((cursor + 3)) as usize];
        timestamp = tokens[((cursor + 4)) as usize];
        value = tokens[((cursor + 5)) as usize];
        cursor += 6;
        slot = ((side * 16) + identity);
        if (kind == 0) {
            watermarks[(side) as usize] = (watermarks[(side) as usize]).max(timestamp);
            if ((timestamp >= (watermarks[(side) as usize] - lateness)) && (active[(slot) as usize] == 0)) {
                active[(slot) as usize] = 1;
                event_keys[(slot) as usize] = key;
                event_times[(slot) as usize] = timestamp;
                event_values[(slot) as usize] = value;
            }
        }
        else {
            if (kind == 1) {
                active[(slot) as usize] = 0;
            }
            else {
                query_count += 1;
                pair_count = 0;
                for left in 0..16 {
                    if ((active[(left) as usize] == 1) && ((timestamp - width) < event_times[(left) as usize]) && (event_times[(left) as usize] <= timestamp)) {
                        for right in 0..16 {
                            right_slot = (16 + right);
                            if ((active[(right_slot) as usize] == 1) && (event_keys[(left) as usize] == event_keys[(right_slot) as usize])) {
                                if (((timestamp - width) < event_times[(right_slot) as usize]) && (event_times[(right_slot) as usize] <= timestamp)) {
                                    pair_count += 1;
                                }
                            }
                        }
                    }
                }
                output.push(("Q").to_string());
                output.push((pair_count).to_string());
                for left in 0..16 {
                    if ((active[(left) as usize] == 1) && ((timestamp - width) < event_times[(left) as usize]) && (event_times[(left) as usize] <= timestamp)) {
                        for right in 0..16 {
                            right_slot = (16 + right);
                            if ((active[(right_slot) as usize] == 1) && (event_keys[(left) as usize] == event_keys[(right_slot) as usize])) {
                                if (((timestamp - width) < event_times[(right_slot) as usize]) && (event_times[(right_slot) as usize] <= timestamp)) {
                                    output.push((left).to_string());
                                    output.push((right).to_string());
                                    output.push(((event_values[(left) as usize] + event_values[(right_slot) as usize])).to_string());
                                }
                            }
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
