pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut argument: i64 = 0;
    let mut child: i64 = 0;
    let mut conflict: i64 = 0;
    let mut cursor: i64 = 0;
    let mut depth: i64 = 0;
    let mut destination: i64 = 0;
    let mut frame: i64 = 0;
    let mut key: i64 = 0;
    let mut key_count: i64 = 0;
    let mut kind: i64 = 0;
    let mut name: i64 = 0;
    let mut operation_count: i64 = 0;
    let mut operation_index: i64 = 0;
    let mut order: i64 = 0;
    let mut parent: i64 = 0;
    let mut slot: i64 = 0;
    let mut source: i64 = 0;
    let mut value: i64 = 0;
    let mut committed: Vec<i64> = vec![0; 8];
    let mut versions: Vec<i64> = vec![0; 8];
    let mut base_versions: Vec<i64> = vec![0; 8];
    let mut views: Vec<i64> = vec![0; 32];
    let mut reads: Vec<i64> = vec![0; 32];
    let mut writes: Vec<i64> = vec![0; 32];
    let mut saved_values: Vec<i64> = vec![0; 128];
    let mut saved_reads: Vec<i64> = vec![0; 128];
    let mut saved_writes: Vec<i64> = vec![0; 128];
    let mut save_orders: Vec<i64> = vec![0; 16];
    let mut save_clocks: Vec<i64> = vec![0; 4];
    key_count = tokens[(0) as usize];
    operation_count = tokens[(1) as usize];
    for key in 0..key_count {
        committed[(key) as usize] = tokens[((2 + key)) as usize];
    }
    depth = 0;
    cursor = (2 + key_count);
    for operation_index in 0..operation_count {
        kind = tokens[(cursor) as usize];
        argument = tokens[((cursor + 1)) as usize];
        value = tokens[((cursor + 2)) as usize];
        cursor += 3;
        frame = (depth - 1);
        if (kind == 0) {
            output.push(("G").to_string());
            if (depth == 0) {
                output.push((committed[(argument) as usize]).to_string());
            }
            else {
                reads[(((frame * 8) + argument)) as usize] = 1;
                output.push((views[(((frame * 8) + argument)) as usize]).to_string());
            }
        }
        else {
            if (kind == 1) {
                if (depth == 0) {
                    committed[(argument) as usize] = value;
                    versions[(argument) as usize] += 1;
                }
                else {
                    views[(((frame * 8) + argument)) as usize] = value;
                    writes[(((frame * 8) + argument)) as usize] = 1;
                }
                output.push(("W").to_string());
            }
            else {
                if (kind == 2) {
                    if (depth == 4) {
                        output.push(("LIMIT").to_string());
                    }
                    else {
                        for key in 0..key_count {
                            destination = ((depth * 8) + key);
                            if (depth == 0) {
                                views[(destination) as usize] = committed[(key) as usize];
                                base_versions[(key) as usize] = versions[(key) as usize];
                            }
                            else {
                                views[(destination) as usize] = views[(((frame * 8) + key)) as usize];
                            }
                            reads[(destination) as usize] = 0;
                            writes[(destination) as usize] = 0;
                        }
                        for name in 0..4 {
                            save_orders[(((depth * 4) + name)) as usize] = 0;
                        }
                        save_clocks[(depth) as usize] = 0;
                        depth += 1;
                        output.push(("B").to_string());
                    }
                }
                else {
                    if (kind == 3) {
                        if (depth == 0) {
                            output.push(("NONE").to_string());
                        }
                        else {
                            if (depth > 1) {
                                for key in 0..key_count {
                                    child = ((frame * 8) + key);
                                    parent = (((frame - 1) * 8) + key);
                                    views[(parent) as usize] = views[(child) as usize];
                                    reads[(parent) as usize] = (reads[(parent) as usize]).max(reads[(child) as usize]);
                                    writes[(parent) as usize] = (writes[(parent) as usize]).max(writes[(child) as usize]);
                                }
                                depth -= 1;
                                output.push(("C").to_string());
                            }
                            else {
                                conflict = 0;
                                for key in 0..key_count {
                                    if (((reads[(key) as usize] + writes[(key) as usize]) > 0) && (versions[(key) as usize] != base_versions[(key) as usize])) {
                                        conflict = 1;
                                    }
                                }
                                if (conflict == 1) {
                                    output.push(("CONFLICT").to_string());
                                }
                                else {
                                    for key in 0..key_count {
                                        if (writes[(key) as usize] == 1) {
                                            committed[(key) as usize] = views[(key) as usize];
                                            versions[(key) as usize] += 1;
                                        }
                                    }
                                    output.push(("C").to_string());
                                }
                                depth = 0;
                            }
                        }
                    }
                    else {
                        if (kind == 4) {
                            if (depth == 0) {
                                output.push(("NONE").to_string());
                            }
                            else {
                                depth -= 1;
                                output.push(("R").to_string());
                            }
                        }
                        else {
                            if (kind == 5) {
                                if (depth == 0) {
                                    output.push(("NONE").to_string());
                                }
                                else {
                                    slot = ((frame * 4) + argument);
                                    save_clocks[(frame) as usize] += 1;
                                    save_orders[(slot) as usize] = save_clocks[(frame) as usize];
                                    for key in 0..key_count {
                                        destination = ((slot * 8) + key);
                                        source = ((frame * 8) + key);
                                        saved_values[(destination) as usize] = views[(source) as usize];
                                        saved_reads[(destination) as usize] = reads[(source) as usize];
                                        saved_writes[(destination) as usize] = writes[(source) as usize];
                                    }
                                    output.push(("S").to_string());
                                }
                            }
                            else {
                                if (kind == 6) {
                                    if (depth == 0) {
                                        output.push(("NONE").to_string());
                                    }
                                    else {
                                        slot = ((frame * 4) + argument);
                                        if (save_orders[(slot) as usize] == 0) {
                                            output.push(("MISS").to_string());
                                        }
                                        else {
                                            order = save_orders[(slot) as usize];
                                            for key in 0..key_count {
                                                destination = ((frame * 8) + key);
                                                source = ((slot * 8) + key);
                                                views[(destination) as usize] = saved_values[(source) as usize];
                                                reads[(destination) as usize] = saved_reads[(source) as usize];
                                                writes[(destination) as usize] = saved_writes[(source) as usize];
                                            }
                                            for name in 0..4 {
                                                if (save_orders[(((frame * 4) + name)) as usize] > order) {
                                                    save_orders[(((frame * 4) + name)) as usize] = 0;
                                                }
                                            }
                                            output.push(("R").to_string());
                                        }
                                    }
                                }
                                else {
                                    if (kind == 7) {
                                        committed[(argument) as usize] = value;
                                        versions[(argument) as usize] += 1;
                                        output.push(("W").to_string());
                                    }
                                }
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
