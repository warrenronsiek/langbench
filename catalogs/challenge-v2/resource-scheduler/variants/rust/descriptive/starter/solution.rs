pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut cursor: i64 = 0;
    let mut edge: i64 = 0;
    let mut edge_count: i64 = 0;
    let mut entry: i64 = 0;
    let mut job: i64 = 0;
    let mut job_count: i64 = 0;
    let mut log_count: i64 = 0;
    let mut predecessor: i64 = 0;
    let mut propagation: i64 = 0;
    let mut ready: i64 = 0;
    let mut selected: i64 = 0;
    let mut step: i64 = 0;
    let mut time: i64 = 0;
    let mut durations: Vec<i64> = vec![0; 8];
    let mut failures: Vec<i64> = vec![0; 8];
    let mut dependencies: Vec<i64> = vec![0; 64];
    let mut states: Vec<i64> = vec![0; 8];
    let mut log_jobs: Vec<i64> = vec![0; 8];
    let mut log_starts: Vec<i64> = vec![0; 8];
    let mut log_ends: Vec<i64> = vec![0; 8];
    job_count = tokens[(0) as usize];
    edge_count = tokens[(4) as usize];
    cursor = 5;
    for job in 0..job_count {
        durations[(job) as usize] = tokens[(cursor) as usize];
        failures[(job) as usize] = tokens[((cursor + 3)) as usize];
        cursor += 4;
    }
    for edge in 0..edge_count {
        dependencies[(((tokens[(cursor) as usize] * 8) + tokens[((cursor + 1)) as usize])) as usize] = 1;
        cursor += 2;
    }
    time = 0;
    log_count = 0;
    for step in 0..job_count {
        for propagation in 0..job_count {
            for job in 0..job_count {
                if (states[(job) as usize] == 0) {
                    for predecessor in 0..job_count {
                        if ((dependencies[(((predecessor * 8) + job)) as usize] == 1) && (states[(predecessor) as usize] >= 3)) {
                            states[(job) as usize] = 4;
                        }
                    }
                }
            }
        }
        selected = (-1);
        for job in 0..job_count {
            if (states[(job) as usize] == 0) {
                ready = 1;
                for predecessor in 0..job_count {
                    if ((dependencies[(((predecessor * 8) + job)) as usize] == 1) && (states[(predecessor) as usize] != 2)) {
                        ready = 0;
                    }
                }
                if ((ready == 1) && (selected == (-1))) {
                    selected = job;
                }
            }
        }
        if (selected == (-1)) {
            break;
        }
        log_jobs[(log_count) as usize] = selected;
        log_starts[(log_count) as usize] = time;
        time += durations[(selected) as usize];
        log_ends[(log_count) as usize] = time;
        log_count += 1;
        if (failures[(selected) as usize] > 0) {
            states[(selected) as usize] = 3;
        }
        else {
            states[(selected) as usize] = 2;
        }
    }
    output.push(("L").to_string());
    output.push((log_count).to_string());
    for entry in 0..log_count {
        job = log_jobs[(entry) as usize];
        output.push((job).to_string());
        output.push((log_starts[(entry) as usize]).to_string());
        output.push((log_ends[(entry) as usize]).to_string());
        if (states[(job) as usize] == 2) {
            output.push(("S").to_string());
        }
        else {
            output.push(("F").to_string());
        }
    }
    output.push(("|").to_string());
    output.push((time).to_string());
    output.push(("|").to_string());
    for job in 0..job_count {
        if (states[(job) as usize] == 2) {
            output.push(("S").to_string());
            output.push((1).to_string());
        }
        else {
            if (states[(job) as usize] == 3) {
                output.push(("F").to_string());
                output.push((1).to_string());
            }
            else {
                output.push(("B").to_string());
                output.push((0).to_string());
            }
        }
    }
    output.join(" ")
}
