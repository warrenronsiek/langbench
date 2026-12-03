pub fn solve(line: &str) -> String {
    let mut output: Vec<String> = Vec::new();
    let tokens: Vec<i64> = line.split_whitespace().map(|part| part.parse().unwrap()).collect();
    let mut budget: i64 = 0;
    let mut charge: i64 = 0;
    let mut cost: i64 = 0;
    let mut cursor: i64 = 0;
    let mut job: i64 = 0;
    let mut job_count: i64 = 0;
    let mut reward: i64 = 0;
    let mut selected: i64 = 0;
    let mut selected_cost: i64 = 0;
    let mut worker: i64 = 0;
    let mut worker_count: i64 = 0;
    let mut capacities: Vec<i64> = vec![0; 3];
    let mut rewards: Vec<i64> = vec![0; 8];
    let mut demands: Vec<i64> = vec![0; 8];
    let mut allowed: Vec<i64> = vec![0; 8];
    let mut costs: Vec<i64> = vec![0; 24];
    let mut used: Vec<i64> = vec![0; 3];
    let mut assignment: Vec<i64> = vec![0; 8];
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
    reward = 0;
    cost = 0;
    for job in 0..job_count {
        selected = worker_count;
        selected_cost = 10000;
        for worker in 0..worker_count {
            if (((allowed[(job) as usize] & (1 << worker)) != 0) && ((used[(worker) as usize] + demands[(job) as usize]) <= capacities[(worker) as usize])) {
                charge = costs[(((job * 3) + worker)) as usize];
                if (((cost + charge) <= budget) && (charge < selected_cost)) {
                    selected = worker;
                    selected_cost = charge;
                }
            }
        }
        assignment[(job) as usize] = selected;
        if (selected < worker_count) {
            used[(selected) as usize] += demands[(job) as usize];
            reward += rewards[(job) as usize];
            cost += selected_cost;
        }
    }
    output.push((reward).to_string());
    output.push((cost).to_string());
    output.push(("|").to_string());
    for job in 0..job_count {
        if (assignment[(job) as usize] == worker_count) {
            output.push(("-").to_string());
        }
        else {
            output.push((assignment[(job) as usize]).to_string());
        }
    }
    output.join(" ")
}
