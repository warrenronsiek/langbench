pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut active: i64 = 0;
    let mut argument: i64 = 0;
    let mut cursor: i64 = 0;
    let mut key: i64 = 0;
    let mut key_count: i64 = 0;
    let mut kind: i64 = 0;
    let mut operation_count: i64 = 0;
    let mut operation_index: i64 = 0;
    let mut value: i64 = 0;
    let mut committed: Vec<i64> = vec![0; 8];
    let mut snapshot: Vec<i64> = vec![0; 8];
    key_count = tokens[(0) as usize];
    operation_count = tokens[(1) as usize];
    for key in 0..key_count {
        committed[(key) as usize] = tokens[((2 + key)) as usize];
    }
    active = 0;
    cursor = (2 + key_count);
    for operation_index in 0..operation_count {
        kind = tokens[(cursor) as usize];
        argument = tokens[((cursor + 1)) as usize];
        value = tokens[((cursor + 2)) as usize];
        cursor += 3;
        if (kind == 0) {
            output.push(("G").to_string());
            if (active == 1) {
                output.push((snapshot[(argument) as usize]).to_string());
            }
            else {
                output.push((committed[(argument) as usize]).to_string());
            }
        }
        else {
            if (kind == 1) {
                if (active == 1) {
                    snapshot[(argument) as usize] = value;
                }
                else {
                    committed[(argument) as usize] = value;
                }
                output.push(("W").to_string());
            }
            else {
                if (kind == 2) {
                    if (active == 1) {
                        output.push(("BUSY").to_string());
                    }
                    else {
                        for key in 0..key_count {
                            snapshot[(key) as usize] = committed[(key) as usize];
                        }
                        active = 1;
                        output.push(("B").to_string());
                    }
                }
                else {
                    if (kind == 3) {
                        if (active == 0) {
                            output.push(("NONE").to_string());
                        }
                        else {
                            for key in 0..key_count {
                                committed[(key) as usize] = snapshot[(key) as usize];
                            }
                            active = 0;
                            output.push(("C").to_string());
                        }
                    }
                    else {
                        if (kind == 4) {
                            if (active == 0) {
                                output.push(("NONE").to_string());
                            }
                            else {
                                active = 0;
                                output.push(("R").to_string());
                            }
                        }
                        else {
                            if (kind == 7) {
                                committed[(argument) as usize] = value;
                                output.push(("W").to_string());
                            }
                            else {
                                output.push(("NONE").to_string());
                            }
                        }
                    }
                }
            }
        }
    }
    output.push(("|").to_string());
    for key in 0..key_count {
        output.push((committed[(key) as usize]).to_string());
    }
    output.join(" ")
}
