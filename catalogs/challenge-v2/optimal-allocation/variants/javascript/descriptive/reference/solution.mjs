export function solve(line) {
    const output = [];
    const tokens = line.trim().split(/\s+/).map(Number);
    let best_cost = 0;
    let best_reward = 0;
    let budget = 0;
    let candidate_count = 0;
    let code = 0;
    let cost = 0;
    let cursor = 0;
    let job = 0;
    let job_count = 0;
    let remainder = 0;
    let reverse_index = 0;
    let reward = 0;
    let valid = 0;
    let worker = 0;
    let worker_count = 0;
    const capacities = Array(3).fill(0);
    const rewards = Array(8).fill(0);
    const demands = Array(8).fill(0);
    const allowed = Array(8).fill(0);
    const costs = Array(24).fill(0);
    const used = Array(3).fill(0);
    const assignment = Array(8).fill(0);
    const best_assignment = Array(8).fill(0);
    job_count = tokens[0];
    worker_count = tokens[1];
    budget = tokens[2];
    for (worker = 0; worker < worker_count; worker++) {
        capacities[worker] = tokens[(3 + worker)];
    }
    cursor = (3 + worker_count);
    for (job = 0; job < job_count; job++) {
        rewards[job] = tokens[cursor];
        demands[job] = tokens[(cursor + 1)];
        allowed[job] = tokens[(cursor + 2)];
        cursor += 3;
        for (worker = 0; worker < worker_count; worker++) {
            costs[((job * 3) + worker)] = tokens[cursor];
            cursor += 1;
        }
    }
    candidate_count = 1;
    for (job = 0; job < job_count; job++) {
        candidate_count *= (worker_count + 1);
    }
    best_reward = (-1);
    best_cost = 0;
    for (code = 0; code < candidate_count; code++) {
        remainder = code;
        for (reverse_index = 0; reverse_index < job_count; reverse_index++) {
            job = ((job_count - reverse_index) - 1);
            assignment[job] = (remainder % (worker_count + 1));
            remainder = Math.trunc(remainder / (worker_count + 1));
        }
        for (worker = 0; worker < worker_count; worker++) {
            used[worker] = 0;
        }
        valid = 1;
        reward = 0;
        cost = 0;
        for (job = 0; job < job_count; job++) {
            worker = assignment[job];
            if (worker < worker_count) {
                if ((allowed[job] & (1 << worker)) == 0) {
                    valid = 0;
                }
                used[worker] += demands[job];
                if (used[worker] > capacities[worker]) {
                    valid = 0;
                }
                reward += rewards[job];
                cost += costs[((job * 3) + worker)];
            }
        }
        if (cost > budget) {
            valid = 0;
        }
        if (valid == 1) {
            if ((reward > best_reward) || ((reward == best_reward) && (cost < best_cost))) {
                best_reward = reward;
                best_cost = cost;
                for (job = 0; job < job_count; job++) {
                    best_assignment[job] = assignment[job];
                }
            }
        }
    }
    output.push(String(best_reward));
    output.push(String(best_cost));
    output.push(String("|"));
    for (job = 0; job < job_count; job++) {
        if (best_assignment[job] == worker_count) {
            output.push(String("-"));
        }
        else {
            output.push(String(best_assignment[job]));
        }
    }
    return output.join(" ");
}
