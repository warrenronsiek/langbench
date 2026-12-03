pub fn solve(line: &str) -> String {
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut answers: Vec<i64> = Vec::new();
    let mut actor: i64 = 0;
    let mut counter: i64 = 0;
    let mut cursor: i64 = 0;
    let mut dot: i64 = 0;
    let mut item: i64 = 0;
    let mut kind: i64 = 0;
    let mut known_count: i64 = 0;
    let mut operation_count: i64 = 0;
    let mut query_count: i64 = 0;
    let mut removal_count: i64 = 0;
    let mut removed_count: i64 = 0;
    let mut replica: i64 = 0;
    let mut replica_count: i64 = 0;
    let mut source_replica: i64 = 0;
    let mut visible_count: i64 = 0;
    let mut additions = [0i64; 72];
    let mut tombstones = [0i64; 72];
    let mut visible = [0i64; 6];
    answers.push(0);
    replica_count = tokens[(0) as usize];
    operation_count = tokens[(1) as usize];
    cursor = 2;
    additions.fill(0);
    tombstones.fill(0);
    visible.fill(0);
    query_count = 0;
    for operation_index in (0)..(operation_count) {
        kind = tokens[(cursor) as usize];
        replica = tokens[((cursor + 1)) as usize];
        cursor += 2;
        if (kind == 0) {
            actor = tokens[(cursor) as usize];
            counter = tokens[((cursor + 1)) as usize];
            item = tokens[((cursor + 2)) as usize];
            cursor += 3;
            dot = (((actor * 8) + counter) - 1);
            additions[(((replica * 24) + dot)) as usize] = (item + 1);
        }
        if (kind == 1) {
            removal_count = tokens[(cursor) as usize];
            cursor += 1;
            for removal_index in (0)..(removal_count) {
                dot = (((tokens[(cursor) as usize] * 8) + tokens[((cursor + 1)) as usize]) - 1);
                cursor += 2;
                tombstones[(((replica * 24) + dot)) as usize] = 1;
            }
        }
        if (kind == 2) {
            item = tokens[(cursor) as usize];
            cursor += 1;
            for dot_index in (0)..(24) {
                if (additions[(((replica * 24) + dot_index)) as usize] == (item + 1)) {
                    tombstones[(((replica * 24) + dot_index)) as usize] = 1;
                }
            }
        }
        if (kind == 3) {
            source_replica = tokens[(cursor) as usize];
            cursor += 1;
            for dot_index in (0)..(24) {
                if (additions[(((source_replica * 24) + dot_index)) as usize] != 0) {
                    additions[(((replica * 24) + dot_index)) as usize] = additions[(((source_replica * 24) + dot_index)) as usize];
                }
                if (tombstones[(((source_replica * 24) + dot_index)) as usize] != 0) {
                    tombstones[(((replica * 24) + dot_index)) as usize] = 1;
                }
            }
        }
        if (kind == 4) {
            query_count += 1;
            answers.push(replica);
            known_count = 0;
            removed_count = 0;
            for dot_index in (0)..(24) {
                if (additions[(((replica * 24) + dot_index)) as usize] != 0) {
                    known_count += 1;
                }
                if (tombstones[(((replica * 24) + dot_index)) as usize] != 0) {
                    removed_count += 1;
                }
            }
            answers.push(known_count);
            for dot_index in (0)..(24) {
                if (additions[(((replica * 24) + dot_index)) as usize] != 0) {
                    answers.push((dot_index / 8));
                    answers.push(((dot_index % 8) + 1));
                    answers.push((additions[(((replica * 24) + dot_index)) as usize] - 1));
                }
            }
            answers.push(removed_count);
            for dot_index in (0)..(24) {
                if (tombstones[(((replica * 24) + dot_index)) as usize] != 0) {
                    answers.push((dot_index / 8));
                    answers.push(((dot_index % 8) + 1));
                }
            }
            visible_count = 0;
            for item_index in (0)..(6) {
                visible[(item_index) as usize] = 0;
                for dot_index in (0)..(24) {
                    if ((additions[(((replica * 24) + dot_index)) as usize] == (item_index + 1)) && !(tombstones[(((replica * 24) + dot_index)) as usize] != 0)) {
                        visible[(item_index) as usize] = 1;
                    }
                }
                visible_count += visible[(item_index) as usize];
            }
            answers.push(visible_count);
            for item_index in (0)..(6) {
                if (visible[(item_index) as usize] != 0) {
                    answers.push(item_index);
                }
            }
        }
    }
    answers[(0) as usize] = query_count;
    answers.push(replica_count);
    for replica in (0)..(replica_count) {
        answers.push(replica);
        known_count = 0;
        removed_count = 0;
        for dot_index in (0)..(24) {
            if (additions[(((replica * 24) + dot_index)) as usize] != 0) {
                known_count += 1;
            }
            if (tombstones[(((replica * 24) + dot_index)) as usize] != 0) {
                removed_count += 1;
            }
        }
        answers.push(known_count);
        for dot_index in (0)..(24) {
            if (additions[(((replica * 24) + dot_index)) as usize] != 0) {
                answers.push((dot_index / 8));
                answers.push(((dot_index % 8) + 1));
                answers.push((additions[(((replica * 24) + dot_index)) as usize] - 1));
            }
        }
        answers.push(removed_count);
        for dot_index in (0)..(24) {
            if (tombstones[(((replica * 24) + dot_index)) as usize] != 0) {
                answers.push((dot_index / 8));
                answers.push(((dot_index % 8) + 1));
            }
        }
        visible_count = 0;
        for item_index in (0)..(6) {
            visible[(item_index) as usize] = 0;
            for dot_index in (0)..(24) {
                if ((additions[(((replica * 24) + dot_index)) as usize] == (item_index + 1)) && !(tombstones[(((replica * 24) + dot_index)) as usize] != 0)) {
                    visible[(item_index) as usize] = 1;
                }
            }
            visible_count += visible[(item_index) as usize];
        }
        answers.push(visible_count);
        for item_index in (0)..(6) {
            if (visible[(item_index) as usize] != 0) {
                answers.push(item_index);
            }
        }
    }
    answers.iter().map(|value| value.to_string()).collect::<Vec<_>>().join(" ")
}
