pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut after: i64 = 0;
    let mut attempt_limit: i64 = 0;
    let mut before: i64 = 0;
    let mut blocked: i64 = 0;
    let mut capacity_first: i64 = 0;
    let mut capacity_second: i64 = 0;
    let mut cursor: i64 = 0;
    let mut edge: i64 = 0;
    let mut edge_count: i64 = 0;
    let mut entry: i64 = 0;
    let mut job: i64 = 0;
    let mut job_count: i64 = 0;
    let mut log_count: i64 = 0;
    let mut next_time: i64 = 0;
    let mut predecessor: i64 = 0;
    let mut propagation: i64 = 0;
    let mut ready: i64 = 0;
    let mut remaining: i64 = 0;
    let mut time: i64 = 0;
    let mut used_first: i64 = 0;
    let mut used_second: i64 = 0;
    let mut durations: Vec<i64> = vec![0; 8];
    let mut first_demand: Vec<i64> = vec![0; 8];
    let mut second_demand: Vec<i64> = vec![0; 8];
    let mut failures: Vec<i64> = vec![0; 8];
    let mut dependencies: Vec<i64> = vec![0; 64];
    let mut states: Vec<i64> = vec![0; 8];
    let mut attempts: Vec<i64> = vec![0; 8];
    let mut finishes: Vec<i64> = vec![0; 8];
    let mut log_jobs: Vec<i64> = vec![0; 24];
    let mut log_starts: Vec<i64> = vec![0; 24];
    let mut log_ends: Vec<i64> = vec![0; 24];
    let mut log_results: Vec<i64> = vec![0; 24];
    job_count = tokens[(0) as usize];
    capacity_first = tokens[(1) as usize];
    capacity_second = tokens[(2) as usize];
    attempt_limit = tokens[(3) as usize];
    edge_count = tokens[(4) as usize];
    cursor = 5;
    for job in 0..job_count {
        durations[(job) as usize] = tokens[(cursor) as usize];
        first_demand[(job) as usize] = tokens[((cursor + 1)) as usize];
        second_demand[(job) as usize] = tokens[((cursor + 2)) as usize];
        failures[(job) as usize] = tokens[((cursor + 3)) as usize];
        cursor += 4;
    }
    for edge in 0..edge_count {
        before = tokens[(cursor) as usize];
        after = tokens[((cursor + 1)) as usize];
        dependencies[(((before * 8) + after)) as usize] = 1;
        cursor += 2;
    }
    remaining = job_count;
    time = 0;
    used_first = 0;
    used_second = 0;
    log_count = 0;
    while (remaining > 0) {
        for job in 0..job_count {
            if ((states[(job) as usize] == 1) && (finishes[(job) as usize] == time)) {
                used_first -= first_demand[(job) as usize];
                used_second -= second_demand[(job) as usize];
                if (attempts[(job) as usize] <= failures[(job) as usize]) {
                    if (attempts[(job) as usize] < attempt_limit) {
                        states[(job) as usize] = 0;
                    }
                    else {
                        states[(job) as usize] = 3;
                        remaining -= 1;
                    }
                }
                else {
                    states[(job) as usize] = 2;
                    remaining -= 1;
                }
            }
        }
        for propagation in 0..job_count {
            for job in 0..job_count {
                if (states[(job) as usize] == 0) {
                    blocked = 0;
                    for predecessor in 0..job_count {
                        if (dependencies[(((predecessor * 8) + job)) as usize] == 1) {
                            if ((states[(predecessor) as usize] == 3) || (states[(predecessor) as usize] == 4)) {
                                blocked = 1;
                            }
                        }
                    }
                    if (blocked == 1) {
                        states[(job) as usize] = 4;
                        remaining -= 1;
                    }
                }
            }
        }
        for job in 0..job_count {
            if (states[(job) as usize] == 0) {
                ready = 1;
                for predecessor in 0..job_count {
                    if ((dependencies[(((predecessor * 8) + job)) as usize] == 1) && (states[(predecessor) as usize] != 2)) {
                        ready = 0;
                    }
                }
                if ((ready == 1) && ((used_first + first_demand[(job) as usize]) <= capacity_first) && ((used_second + second_demand[(job) as usize]) <= capacity_second)) {
                    states[(job) as usize] = 1;
                    attempts[(job) as usize] += 1;
                    finishes[(job) as usize] = (time + durations[(job) as usize]);
                    used_first += first_demand[(job) as usize];
                    used_second += second_demand[(job) as usize];
                    log_jobs[(log_count) as usize] = job;
                    log_starts[(log_count) as usize] = time;
                    log_ends[(log_count) as usize] = finishes[(job) as usize];
                    if (attempts[(job) as usize] <= failures[(job) as usize]) {
                        log_results[(log_count) as usize] = 0;
                    }
                    else {
                        log_results[(log_count) as usize] = 1;
                    }
                    log_count += 1;
                }
            }
        }
        if (remaining == 0) {
            break;
        }
        next_time = 10000;
        for job in 0..job_count {
            if (states[(job) as usize] == 1) {
                next_time = (next_time).min(finishes[(job) as usize]);
            }
        }
        time = next_time;
    }
    output.push(("L").to_string());
    output.push((log_count).to_string());
    for entry in 0..log_count {
        output.push((log_jobs[(entry) as usize]).to_string());
        output.push((log_starts[(entry) as usize]).to_string());
        output.push((log_ends[(entry) as usize]).to_string());
        if (log_results[(entry) as usize] == 1) {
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
        }
        else {
            if (states[(job) as usize] == 3) {
                output.push(("F").to_string());
            }
            else {
                output.push(("B").to_string());
            }
        }
        output.push((attempts[(job) as usize]).to_string());
    }
    output.join(" ")
}
