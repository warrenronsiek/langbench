pub fn solve(line: &str) -> String {
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut answers: Vec<i64> = Vec::new();
    let mut asset_count: i64 = 0;
    let mut command_id: i64 = 0;
    let mut cursor: i64 = 0;
    let mut expiry: i64 = 0;
    let mut fits: i64 = 0;
    let mut identity: i64 = 0;
    let mut kind: i64 = 0;
    let mut now: i64 = 0;
    let mut operation_count: i64 = 0;
    let mut priority: i64 = 0;
    let mut reservation_count: i64 = 0;
    let mut selected: i64 = 0;
    let mut stock = [0i64; 3];
    let mut states = [0i64; 8];
    let mut priorities = [0i64; 8];
    let mut submitted = [0i64; 8];
    let mut expiries = [0i64; 8];
    let mut requested = [0i64; 24];
    let mut seen_commands = [0i64; 128];
    let mut visited = [0i64; 8];
    asset_count = tokens[(0) as usize];
    reservation_count = tokens[(1) as usize];
    operation_count = tokens[(2) as usize];
    cursor = 3;
    stock.fill(0);
    states.fill(0);
    priorities.fill(0);
    submitted.fill(0);
    expiries.fill(0);
    requested.fill(0);
    seen_commands.fill(0);
    visited.fill(0);
    for asset_index in (0)..(asset_count) {
        stock[(asset_index) as usize] = tokens[(cursor) as usize];
        cursor += 1;
    }
    answers.push((operation_count + 1));
    for operation_index in ((-1))..(operation_count) {
        if (operation_index >= 0) {
            kind = tokens[(cursor) as usize];
            now = tokens[((cursor + 1)) as usize];
            command_id = tokens[((cursor + 2)) as usize];
            identity = tokens[((cursor + 3)) as usize];
            priority = tokens[((cursor + 4)) as usize];
            expiry = tokens[((cursor + 5)) as usize];
            cursor += 6;
            for reservation_index in (0)..(reservation_count) {
                if (((states[(reservation_index) as usize] == 1) || (states[(reservation_index) as usize] == 2)) && (expiries[(reservation_index) as usize] <= now)) {
                    if (states[(reservation_index) as usize] == 2) {
                        for asset_index in (0)..(asset_count) {
                            stock[(asset_index) as usize] += requested[(((reservation_index * 3) + asset_index)) as usize];
                        }
                    }
                    states[(reservation_index) as usize] = 3;
                }
            }
            if !(seen_commands[(command_id) as usize] != 0) {
                seen_commands[(command_id) as usize] = 1;
                if (kind == 0) {
                    for asset_index in (0)..(asset_count) {
                        stock[(asset_index) as usize] += tokens[((cursor + asset_index)) as usize];
                    }
                }
                if ((kind == 1) && (states[(identity) as usize] == 0)) {
                    states[(identity) as usize] = 1;
                    priorities[(identity) as usize] = priority;
                    submitted[(identity) as usize] = operation_index;
                    expiries[(identity) as usize] = expiry;
                    for asset_index in (0)..(asset_count) {
                        requested[(((identity * 3) + asset_index)) as usize] = tokens[((cursor + asset_index)) as usize];
                    }
                }
                if ((kind == 2) && ((states[(identity) as usize] == 1) || (states[(identity) as usize] == 2))) {
                    if (states[(identity) as usize] == 2) {
                        for asset_index in (0)..(asset_count) {
                            stock[(asset_index) as usize] += requested[(((identity * 3) + asset_index)) as usize];
                        }
                    }
                    states[(identity) as usize] = 4;
                }
                if ((kind == 3) && (states[(identity) as usize] == 2)) {
                    states[(identity) as usize] = 5;
                }
            }
            cursor += asset_count;
            for reservation_index in (0)..(reservation_count) {
                visited[(reservation_index) as usize] = 0;
            }
            for scheduling_step in (0)..(reservation_count) {
                selected = (-1);
                for candidate in (0)..(reservation_count) {
                    if ((states[(candidate) as usize] == 1) && !(visited[(candidate) as usize] != 0)) {
                        if ((selected < 0) || (priorities[(candidate) as usize] < priorities[(selected) as usize]) || ((priorities[(candidate) as usize] == priorities[(selected) as usize]) && (submitted[(candidate) as usize] < submitted[(selected) as usize]))) {
                            selected = candidate;
                        }
                    }
                }
                if (selected >= 0) {
                    visited[(selected) as usize] = 1;
                    fits = 1;
                    for asset_index in (0)..(asset_count) {
                        if (requested[(((selected * 3) + asset_index)) as usize] > stock[(asset_index) as usize]) {
                            fits = 0;
                        }
                    }
                    if (fits != 0) {
                        for asset_index in (0)..(asset_count) {
                            stock[(asset_index) as usize] -= requested[(((selected * 3) + asset_index)) as usize];
                        }
                        states[(selected) as usize] = 2;
                    }
                }
            }
        }
        for asset_index in (0)..(asset_count) {
            answers.push(stock[(asset_index) as usize]);
        }
        for reservation_index in (0)..(reservation_count) {
            answers.push(states[(reservation_index) as usize]);
        }
    }
    answers.iter().map(|value| value.to_string()).collect::<Vec<_>>().join(" ")
}
