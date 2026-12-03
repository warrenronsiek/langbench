export function solve(line) {
    const output = [];
    const tokens = line.trim().split(/\s+/).map(Number);
    let budget = 0;
    let charge = 0;
    let cost = 0;
    let cursor = 0;
    let job = 0;
    let job_count = 0;
    let reward = 0;
    let selected = 0;
    let selected_cost = 0;
    let worker = 0;
    let worker_count = 0;
    const capacities = Array(3).fill(0);
    const rewards = Array(8).fill(0);
    const demands = Array(8).fill(0);
    const allowed = Array(8).fill(0);
    const costs = Array(24).fill(0);
    const used = Array(3).fill(0);
    const assignment = Array(8).fill(0);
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
    reward = 0;
    cost = 0;
    for (job = 0; job < job_count; job++) {
        selected = worker_count;
        selected_cost = 10000;
        for (worker = 0; worker < worker_count; worker++) {
            if (((allowed[job] & (1 << worker)) != 0) && ((used[worker] + demands[job]) <= capacities[worker])) {
                charge = costs[((job * 3) + worker)];
                if (((cost + charge) <= budget) && (charge < selected_cost)) {
                    selected = worker;
                    selected_cost = charge;
                }
            }
        }
        assignment[job] = selected;
        if (selected < worker_count) {
            used[selected] += demands[job];
            reward += rewards[job];
            cost += selected_cost;
        }
    }
    output.push(String(reward));
    output.push(String(cost));
    output.push(String("|"));
    for (job = 0; job < job_count; job++) {
        if (assignment[job] == worker_count) {
            output.push(String("-"));
        }
        else {
            output.push(String(assignment[job]));
        }
    }
    return output.join(" ");
}
