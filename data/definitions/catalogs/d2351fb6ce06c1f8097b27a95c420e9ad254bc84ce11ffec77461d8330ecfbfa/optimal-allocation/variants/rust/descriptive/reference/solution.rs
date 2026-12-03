pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut best_cost: i64 = 0;
    let mut best_reward: i64 = 0;
    let mut budget: i64 = 0;
    let mut candidate_count: i64 = 0;
    let mut code: i64 = 0;
    let mut cost: i64 = 0;
    let mut cursor: i64 = 0;
    let mut job: i64 = 0;
    let mut job_count: i64 = 0;
    let mut remainder: i64 = 0;
    let mut reverse_index: i64 = 0;
    let mut reward: i64 = 0;
    let mut valid: i64 = 0;
    let mut worker: i64 = 0;
    let mut worker_count: i64 = 0;
    let mut capacities: Vec<i64> = vec![0; 3];
    let mut rewards: Vec<i64> = vec![0; 8];
    let mut demands: Vec<i64> = vec![0; 8];
    let mut allowed: Vec<i64> = vec![0; 8];
    let mut costs: Vec<i64> = vec![0; 24];
    let mut used: Vec<i64> = vec![0; 3];
    let mut assignment: Vec<i64> = vec![0; 8];
    let mut best_assignment: Vec<i64> = vec![0; 8];
    job_count = tokens[(0) as usize];
    worker_count = tokens[(1) as usize];
    budget = tokens[(2) as usize];
    for worker in 0..worker_count {
        capacities[(worker) as usize] = tokens[((3 + worker)) as usize];
    }
    cursor = (3 + worker_count);
    for job in 0..job_count {
        rewards[(job) as usize] = tokens[(cursor) as usize];
        demands[(job) as usize] = tokens[((cursor + 1)) as usize];
        allowed[(job) as usize] = tokens[((cursor + 2)) as usize];
        cursor += 3;
        for worker in 0..worker_count {
            costs[(((job * 3) + worker)) as usize] = tokens[(cursor) as usize];
            cursor += 1;
        }
    }
    candidate_count = 1;
    for job in 0..job_count {
        candidate_count *= (worker_count + 1);
    }
    best_reward = (-1);
    best_cost = 0;
    for code in 0..candidate_count {
        remainder = code;
        for reverse_index in 0..job_count {
            job = ((job_count - reverse_index) - 1);
            assignment[(job) as usize] = (remainder % (worker_count + 1));
            remainder = (remainder / (worker_count + 1));
        }
        for worker in 0..worker_count {
            used[(worker) as usize] = 0;
        }
        valid = 1;
        reward = 0;
        cost = 0;
        for job in 0..job_count {
            worker = assignment[(job) as usize];
            if (worker < worker_count) {
                if ((allowed[(job) as usize] & (1 << worker)) == 0) {
                    valid = 0;
                }
                used[(worker) as usize] += demands[(job) as usize];
                if (used[(worker) as usize] > capacities[(worker) as usize]) {
                    valid = 0;
                }
                reward += rewards[(job) as usize];
                cost += costs[(((job * 3) + worker)) as usize];
            }
        }
        if (cost > budget) {
            valid = 0;
        }
        if (valid == 1) {
            if ((reward > best_reward) || ((reward == best_reward) && (cost < best_cost))) {
                best_reward = reward;
                best_cost = cost;
                for job in 0..job_count {
                    best_assignment[(job) as usize] = assignment[(job) as usize];
                }
            }
        }
    }
    output.push((best_reward).to_string());
    output.push((best_cost).to_string());
    output.push(("|").to_string());
    for job in 0..job_count {
        if (best_assignment[(job) as usize] == worker_count) {
            output.push(("-").to_string());
        }
        else {
            output.push((best_assignment[(job) as usize]).to_string());
        }
    }
    output.join(" ")
}
